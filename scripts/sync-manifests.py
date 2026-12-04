#!/usr/bin/env python3
"""Generate every host's manifests from the Claude source metadata; --check detects drift.

Source of truth (hand-edited):
  .claude-plugin/marketplace.json            the catalog: which plugins exist
  plugins/<name>/.claude-plugin/plugin.json  identity, version, description, author, links

Generated (never hand-edited):
  plugins/<name>/plugin.json                 portable Agent Plugins manifest — the file
                                             Antigravity loads as a native plugin
  plugins/<name>/.codex-plugin/plugin.json   Codex plugin manifest
  .agents/plugins/marketplace.json           Codex catalog
  plugin.json, .codex-plugin/plugin.json     the bundle's manifests at the repository root

The bundle is the catalog entry whose source is "./": one plugin that lists every skill of every
other plugin, so a host installs the whole collection in one step. Its `skills` list and `version`
inside the source catalog are derived too; writing refreshes them, `--check` rejects a stale one.

Skills are never duplicated: every host reads the same `skills/` tree beside these manifests.
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SCHEMA = 'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json'
# The Agent Plugins 1.0.0 schema forbids unknown top-level fields, and Antigravity ignores them
# with a warning, so the portable manifest carries exactly these and nothing host-specific.
PORTABLE_FIELDS = ('name', 'version', 'description', 'author', 'homepage', 'repository', 'license', 'keywords')
REQUIRED_SOURCE_FIELDS = PORTABLE_FIELDS
AUTHOR_FIELDS = {'name', 'email', 'url'}
# Stricter than the Agent Plugins pattern (which also allows dots): Grok accepts only these.
NAME = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
BUNDLE_SOURCE = './'
REPOSITORY = 'https://github.com/Tasachii/Tasachii-Tools'


def _validate_source(name, original):
    missing = [field for field in REQUIRED_SOURCE_FIELDS if field not in original]
    if missing:
        raise ValueError(f'{name}: source plugin.json is missing {missing}')
    if original['name'] != name:
        raise ValueError(f'Plugin name mismatch: {name}')
    if not NAME.match(name) or len(name) > 64:
        raise ValueError(f'{name}: not a valid plugin name (lowercase letters, digits, single hyphens; max 64)')
    for field in ('version', 'description', 'license'):
        if not isinstance(original[field], str) or not original[field].strip():
            raise ValueError(f'{name}: {field} must be a non-empty string')
    author = original['author']
    if not isinstance(author, dict) or not author.get('name') or set(author) - AUTHOR_FIELDS:
        raise ValueError(f'{name}: author must be an object with name and optional email/url')
    keywords = original['keywords']
    if not isinstance(keywords, list) or not keywords or not all(isinstance(k, str) and k for k in keywords):
        raise ValueError(f'{name}: keywords must be a non-empty list of strings')
    for field in ('homepage', 'repository'):
        if not str(original[field]).startswith('https://'):
            raise ValueError(f'{name}: {field} must be an https URL')


def _short(description, limit=100):
    """The description's first clause, cut at a word boundary when it runs past the limit."""
    head = description.split(' — ')[0].split(': ')[0].strip()
    if len(head) <= limit:
        return head
    return head[:limit].rsplit(' ', 1)[0].rstrip(' ,;:(—-')


BUNDLE_MANIFESTS = (Path('plugin.json'), Path('.codex-plugin/plugin.json'))


def _load_catalog(root):
    """The source catalog, rejected when two entries share a name or more than one is a bundle."""
    source = json.loads((root / '.claude-plugin/marketplace.json').read_text(encoding='utf-8'))
    names = [plugin.get('name') for plugin in source['plugins']]
    repeated = sorted({name for name in names if names.count(name) > 1})
    if repeated:
        raise ValueError(f'plugin names must be unique in the catalog; repeated: {repeated}')
    if sum(plugin.get('source') == BUNDLE_SOURCE for plugin in source['plugins']) > 1:
        raise ValueError(f'the catalog may hold only one bundle entry (source "{BUNDLE_SOURCE}")')
    return source


def bundle_entry(root, source):
    """The bundle entry as it must read, or None when the catalog has no bundle."""
    entry = next((p for p in source['plugins'] if p.get('source') == BUNDLE_SOURCE), None)
    if entry is None:
        return None
    skills = []
    for plugin in source['plugins']:
        if plugin.get('source') == BUNDLE_SOURCE:
            continue
        base = root / 'plugins' / plugin['name'] / 'skills'
        skills += ['./' + path.parent.relative_to(root).as_posix() for path in sorted(base.glob('*/SKILL.md'))]
    names = [Path(skill).name for skill in skills]
    if len(set(names)) != len(names):
        raise ValueError('two plugins ship a skill with the same name; the bundle cannot hold both')
    if not NAME.match(entry['name']) or not str(entry.get('description', '')).strip():
        raise ValueError('the bundle entry needs a valid name and a description')
    return {**entry, 'strict': False, 'version': source['metadata']['version'], 'skills': skills}


def documents(root=ROOT):
    root = Path(root)
    source = _load_catalog(root)
    entries = []
    result = {}
    bundle = bundle_entry(root, source)
    if bundle is not None:
        author = {'name': source['owner']['name']}
        # No Agent Plugins `$schema` here: in that mode Antigravity ignores the `skills` list.
        result[Path('plugin.json')] = {
            'name': bundle['name'],
            'version': bundle['version'],
            'description': bundle['description'],
            'author': author,
            'homepage': REPOSITORY,
            'repository': REPOSITORY,
            'license': 'MIT',
            'skills': bundle['skills'],
        }
        result[Path('.codex-plugin/plugin.json')] = {
            'name': bundle['name'],
            'version': bundle['version'],
            'description': bundle['description'],
            'author': author,
            'skills': bundle['skills'],
            'repository': REPOSITORY,
            'license': 'MIT',
            'interface': {
                'displayName': bundle['name'],
                'shortDescription': _short(bundle['description']),
                'longDescription': bundle['description'],
                'developerName': author['name'],
                'category': 'Productivity',
                'capabilities': [],
                'defaultPrompt': [f"Use {bundle['name']} to help with my task."],
            },
        }
        entries.append({
            'name': bundle['name'],
            'source': {'source': 'local', 'path': './'},
            'policy': {'installation': 'AVAILABLE', 'authentication': 'ON_INSTALL'},
            'category': 'Productivity',
        })
    for plugin in source['plugins']:
        if plugin.get('source') == BUNDLE_SOURCE:
            continue
        name = plugin['name']
        path = Path(plugin['source'])
        if path != Path('plugins') / name:
            raise ValueError(f'Unexpected plugin path: {path}')
        original = json.loads((root / path / '.claude-plugin/plugin.json').read_text(encoding='utf-8'))
        _validate_source(name, original)

        result[path / 'plugin.json'] = {'$schema': SCHEMA, **{field: original[field] for field in PORTABLE_FIELDS}}

        result[path / '.codex-plugin/plugin.json'] = {
            'name': name,
            'version': original['version'],
            'description': original['description'],
            'author': original['author'],
            'skills': './skills/',
            'repository': original['repository'],
            'license': original['license'],
            'interface': {
                'displayName': name,
                'shortDescription': _short(original['description']),
                'longDescription': original['description'],
                'developerName': original['author']['name'],
                'category': 'Productivity',
                'capabilities': [],
                'defaultPrompt': [f'Use {name} to help with my task.'],
            },
        }
        entries.append({
            'name': name,
            'source': {'source': 'local', 'path': './' + path.as_posix()},
            'policy': {'installation': 'AVAILABLE', 'authentication': 'ON_INSTALL'},
            'category': 'Productivity',
        })
    result[Path('.agents/plugins/marketplace.json')] = {
        'name': source['name'],
        'interface': {'displayName': 'Tasachii Tools'},
        'plugins': entries,
    }
    return result


def _orphans(root, expected):
    """Generated manifests left behind by a plugin that is no longer in the catalog."""
    found = []
    for pattern in ('plugins/*/plugin.json', 'plugins/*/.codex-plugin/plugin.json'):
        for path in sorted(root.glob(pattern)):
            relative = path.relative_to(root)
            if relative not in expected:
                found.append(relative)
    # The bundle's manifests sit at the root; without a bundle entry they would still install.
    for relative in BUNDLE_MANIFESTS:
        if relative not in expected and (root / relative).exists():
            found.append(relative)
    return found


def check(root=ROOT):
    root = Path(root)
    errors = []
    try:
        expected = documents(root)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        return [f'Cannot generate host manifests: {exc}']
    for path, value in expected.items():
        try:
            actual = json.loads((root / path).read_text(encoding='utf-8'))
        except (OSError, ValueError) as exc:
            errors.append(f'{path}: missing or invalid JSON ({exc})')
            continue
        if actual != value:
            errors.append(f'{path}: out of sync; run python3 scripts/sync-manifests.py')
    for path in _orphans(root, expected):
        errors.append(f'{path}: generated manifest for a plugin that is not in the catalog; delete it')
    source = _load_catalog(root)
    for plugin in source['plugins']:
        if plugin.get('source') == BUNDLE_SOURCE and plugin != bundle_entry(root, source):
            errors.append(
                f'.claude-plugin/marketplace.json: bundle entry {plugin.get("name")!r} is out of sync '
                '(skills list or version); run python3 scripts/sync-manifests.py'
            )
    return errors


def refresh_bundle(root=ROOT):
    """Rewrite the bundle entry inside the source catalog. Returns True when the file changed."""
    root = Path(root)
    path = root / '.claude-plugin/marketplace.json'
    source = _load_catalog(root)
    expected = bundle_entry(root, source)
    changed = False
    for index, plugin in enumerate(source['plugins']):
        if plugin.get('source') == BUNDLE_SOURCE and plugin != expected:
            source['plugins'][index] = expected
            changed = True
    if changed:
        path.write_text(json.dumps(source, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return changed


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--check', action='store_true', help='fail if any generated manifest is stale')
    args = parser.parse_args()
    if args.check:
        errors = check()
        if errors:
            parser.exit(1, '\n'.join(errors) + '\n')
        print('Host manifests match the shared source.')
    else:
        if refresh_bundle():
            print('.claude-plugin/marketplace.json')
        for path, value in documents().items():
            target = ROOT / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            print(path)


if __name__ == '__main__':
    main()
