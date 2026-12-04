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


def documents(root=ROOT):
    root = Path(root)
    source = json.loads((root / '.claude-plugin/marketplace.json').read_text(encoding='utf-8'))
    entries = []
    result = {}
    for plugin in source['plugins']:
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
    return errors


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
        for path, value in documents().items():
            target = ROOT / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            print(path)


if __name__ == '__main__':
    main()
