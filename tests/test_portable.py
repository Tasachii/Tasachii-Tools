"""Behavioral checks for generated host manifests and standalone ChatGPT exports."""
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), ROOT / 'scripts' / f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


EXPORT = load('export-chatgpt')
MANIFESTS = load('sync-manifests')


class ExportTests(unittest.TestCase):
    def test_all_skills_include_workflow_and_every_companion(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = EXPORT.export(tmp)
            catalog = EXPORT.catalog()
            self.assertEqual({p.stem for p in paths}, set(catalog))
            for path in paths:
                text = path.read_text()
                self.assertIn('ChatGPT capability boundary', text)
                self.assertIn('not a ChatGPT plugin', text)
                self.assertIn('not run', text)
                skill_dir = catalog[path.stem][0]
                body = (skill_dir / 'SKILL.md').read_text().split('\n---\n', 1)[1].strip()
                self.assertIn(body, text)
                for directory in ('references', 'scripts', 'assets'):
                    for companion in (skill_dir / directory).rglob('*'):
                        if companion.is_file():
                            self.assertIn(companion.read_text().rstrip(), text)
                            self.assertIn(f'File: {companion.relative_to(skill_dir).as_posix()}', text)

    def test_selected_export_is_deterministic_and_preserves_other_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / 'notes.txt'
            marker.write_text('keep')
            paths = EXPORT.export(tmp, ['craft-readme'])
            before = paths[0].read_bytes()
            self.assertEqual(len(paths), 1)
            EXPORT.export(tmp, ['craft-readme'])
            self.assertEqual(before, paths[0].read_bytes())
            self.assertEqual(marker.read_text(), 'keep')

    def test_unknown_selection_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, 'Unknown skill'):
                EXPORT.export(tmp, ['craft-readme', '../secret'])
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_nested_code_fences_are_preserved(self):
        self.assertEqual(EXPORT.fence('```python\nprint(1)\n```'), '````')
        self.assertEqual(EXPORT.fence('`````'), '``````')

    def test_symlink_output_does_not_overwrite_its_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / 'notes.txt'
            target.write_text('keep')
            (Path(tmp) / 'craft-readme.md').symlink_to(target)
            with self.assertRaisesRegex(ValueError, 'symlink'):
                EXPORT.export(tmp, ['craft-readme'])
            self.assertEqual(target.read_text(), 'keep')

    def test_companion_symlink_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / 'skill'
            skill.mkdir()
            (skill / 'SKILL.md').write_text('---\nname: sample\n---\n# Sample\n')
            refs = skill / 'references'
            refs.mkdir()
            (refs / 'outside.txt').symlink_to(ROOT / 'README.md')
            with self.assertRaisesRegex(ValueError, 'Symlink'):
                EXPORT.render('sample', skill, 'sample', '1.0.0', root=Path(tmp))


class ManifestTests(unittest.TestCase):
    def test_current_catalog_passes_and_shares_skill_trees(self):
        self.assertEqual(MANIFESTS.check(), [])
        for path, value in MANIFESTS.documents().items():
            if path == Path('.codex-plugin/plugin.json'):
                continue  # the bundle lists skill folders; see BundleTests
            if path.parent.name == '.codex-plugin':
                self.assertEqual(value['skills'], './skills/')
                self.assertTrue((ROOT / path.parent.parent / 'skills').is_dir())
            elif path.name == 'marketplace.json':
                for plugin in value['plugins']:
                    self.assertTrue((ROOT / plugin['source']['path'] / '.codex-plugin/plugin.json').is_file())

    def test_missing_and_stale_manifests_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            shutil.copytree(ROOT / '.claude-plugin', tmp / '.claude-plugin')
            shutil.copytree(ROOT / 'plugins', tmp / 'plugins')
            shutil.copytree(ROOT / '.agents', tmp / '.agents')
            path = tmp / 'plugins/craft-readme/.codex-plugin/plugin.json'
            original = json.loads(path.read_text())
            changed = dict(original, version='99.0.0')
            path.write_text(json.dumps(changed))
            self.assertTrue(any('out of sync' in e for e in MANIFESTS.check(tmp)))
            path.unlink()
            self.assertTrue(any('missing or invalid' in e for e in MANIFESTS.check(tmp)))

    def test_portable_manifest_carries_only_agent_plugins_fields(self):
        allowed = {'$schema', *MANIFESTS.PORTABLE_FIELDS}
        seen = 0
        for path, value in MANIFESTS.documents().items():
            if path.name == 'plugin.json' and path.parent.name not in ('.codex-plugin', ''):
                seen += 1
                self.assertEqual(set(value), allowed, path)
                self.assertEqual(value['$schema'], MANIFESTS.SCHEMA)
                self.assertEqual(value['name'], path.parent.name)
                source = json.loads((ROOT / path.parent / '.claude-plugin/plugin.json').read_text())
                self.assertEqual(value['version'], source['version'])
        self.assertGreater(seen, 0)

    def test_source_manifest_missing_a_link_field_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = self._copy(tmp)
            path = tmp / 'plugins/craft-readme/.claude-plugin/plugin.json'
            source = json.loads(path.read_text())
            del source['keywords']
            path.write_text(json.dumps(source))
            self.assertTrue(any('missing' in e and 'keywords' in e for e in MANIFESTS.check(tmp)))

    def test_every_source_manifest_rule_is_enforced(self):
        def broken(mutate):
            with tempfile.TemporaryDirectory() as tmp:
                tmp = self._copy(tmp)
                path = tmp / 'plugins/craft-readme/.claude-plugin/plugin.json'
                source = json.loads(path.read_text())
                mutate(source)
                path.write_text(json.dumps(source))
                return MANIFESTS.check(tmp)

        cases = {
            'name mismatch': lambda s: s.__setitem__('name', 'craft-other'),
            'author without a name': lambda s: s.__setitem__('author', {'email': 'a@example.com'}),
            'author with an unknown key': lambda s: s['author'].__setitem__('handle', 'x'),
            'empty keywords': lambda s: s.__setitem__('keywords', []),
            'non-string keyword': lambda s: s.__setitem__('keywords', ['ok', 3]),
            'http homepage': lambda s: s.__setitem__('homepage', 'http://example.com'),
            'non-https repository': lambda s: s.__setitem__('repository', 'git@github.com:x/y.git'),
            'non-string description': lambda s: s.__setitem__('description', 7),
            'empty version': lambda s: s.__setitem__('version', ''),
        }
        for label, mutate in cases.items():
            with self.subTest(case=label):
                errors = broken(mutate)
                self.assertTrue(errors and all('Cannot generate' in e for e in errors), errors)

    def test_plugin_names_allow_only_lowercase_digits_and_single_hyphens(self):
        for good in ('craft-readme', 'a1', 'x-2-y'):
            self.assertTrue(MANIFESTS.NAME.match(good), good)
        for bad in ('craft.x', 'Craft', 'a--b', '-a', 'a-', 'a_b', ''):
            self.assertFalse(MANIFESTS.NAME.match(bad), bad)

    def test_short_description_ends_on_a_whole_word(self):
        text = 'word ' * 40
        short = MANIFESTS._short(text)
        self.assertLessEqual(len(short), 100)
        self.assertTrue(short.endswith('word'))
        self.assertEqual(MANIFESTS._short('Brief — and the rest'), 'Brief')

    def test_generated_manifest_of_a_removed_plugin_is_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = self._copy(tmp)
            ghost = tmp / 'plugins/craft-ghost'
            ghost.mkdir()
            (ghost / 'plugin.json').write_text('{"name": "craft-ghost"}')
            self.assertTrue(any('craft-ghost' in e and 'not in the catalog' in e for e in MANIFESTS.check(tmp)))

    @staticmethod
    def _copy(tmp):
        tmp = Path(tmp)
        for directory in ('.claude-plugin', 'plugins', '.agents', '.codex-plugin'):
            shutil.copytree(ROOT / directory, tmp / directory)
        shutil.copy(ROOT / 'plugin.json', tmp / 'plugin.json')
        return tmp


class BundleTests(unittest.TestCase):
    """The bundle entry (source "./") must always hold every skill of every other plugin."""

    _copy = staticmethod(ManifestTests._copy)

    def _catalog(self, root):
        return json.loads((root / '.claude-plugin/marketplace.json').read_text())

    def test_bundle_lists_every_shipped_skill_exactly_once(self):
        catalog = self._catalog(ROOT)
        bundle = [p for p in catalog['plugins'] if p['source'] == './']
        self.assertEqual(len(bundle), 1)
        shipped = sorted(p.parent.relative_to(ROOT).as_posix() for p in ROOT.glob('plugins/*/skills/*/SKILL.md'))
        self.assertEqual(sorted(s[2:] for s in bundle[0]['skills']), shipped)
        self.assertEqual(bundle[0]['version'], catalog['metadata']['version'])
        for path in (Path('plugin.json'), Path('.codex-plugin/plugin.json')):
            manifest = json.loads((ROOT / path).read_text())
            self.assertEqual(manifest['skills'], bundle[0]['skills'])
            self.assertEqual(manifest['name'], bundle[0]['name'])
            self.assertNotIn('$schema', manifest)  # Antigravity ignores `skills` in schema mode

    def test_a_new_skill_makes_the_bundle_stale_and_a_sync_repairs_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = self._copy(tmp)
            skill = tmp / 'plugins/craft-qa/skills/extra-skill'
            skill.mkdir()
            (skill / 'SKILL.md').write_text('---\nname: extra-skill\ndescription: Use when testing.\n---\n# Extra\n')
            self.assertTrue(any('bundle entry' in e and 'out of sync' in e for e in MANIFESTS.check(tmp)))
            self.assertTrue(MANIFESTS.refresh_bundle(tmp))
            self.assertIn('./plugins/craft-qa/skills/extra-skill', self._catalog(tmp)['plugins'][0]['skills'])
            self.assertFalse(any('bundle entry' in e for e in MANIFESTS.check(tmp)))

    def test_a_bundle_left_at_an_old_version_is_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = self._copy(tmp)
            path = tmp / '.claude-plugin/marketplace.json'
            catalog = json.loads(path.read_text())
            catalog['metadata']['version'] = '9.9.9'
            path.write_text(json.dumps(catalog))
            self.assertTrue(any('bundle entry' in e for e in MANIFESTS.check(tmp)))

    def test_two_plugins_cannot_ship_the_same_skill_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = self._copy(tmp)
            shutil.copytree(tmp / 'plugins/craft-qa/skills/craft-qa', tmp / 'plugins/craft-caffe/skills/craft-qa')
            self.assertTrue(any('same name' in e for e in MANIFESTS.check(tmp)))

    def _edit_catalog(self, root, mutate):
        path = root / '.claude-plugin/marketplace.json'
        catalog = json.loads(path.read_text())
        mutate(catalog)
        path.write_text(json.dumps(catalog))

    def test_root_manifests_without_a_bundle_entry_are_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = self._copy(tmp)
            self._edit_catalog(tmp, lambda c: c['plugins'].pop(0))
            errors = MANIFESTS.check(tmp)
            for name in ('plugin.json', '.codex-plugin/plugin.json'):
                self.assertTrue(any(e.startswith(f'{name}:') and 'not in the catalog' in e for e in errors), errors)

    def test_duplicate_names_and_second_bundles_are_rejected_and_never_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = self._copy(tmp)
            second = {'name': 'tasachii-all', 'source': './', 'description': 'Another bundle.', 'category': 'x'}
            self._edit_catalog(tmp, lambda c: c['plugins'].insert(1, second))
            self.assertTrue(any('only one bundle' in e for e in MANIFESTS.check(tmp)))
            with self.assertRaises(ValueError):
                MANIFESTS.refresh_bundle(tmp)
            self.assertEqual(self._catalog(tmp)['plugins'][1], second)  # left exactly as written

        with tempfile.TemporaryDirectory() as tmp:
            tmp = self._copy(tmp)
            self._edit_catalog(tmp, lambda c: c['plugins'][0].__setitem__('name', 'craft-qa'))
            self.assertTrue(any('must be unique' in e and 'craft-qa' in e for e in MANIFESTS.check(tmp)))

    def test_chatgpt_export_does_not_repeat_bundle_skills(self):
        self.assertEqual(len(EXPORT.catalog()), len(list(ROOT.glob('plugins/*/skills/*/SKILL.md'))))


if __name__ == '__main__':
    unittest.main()
