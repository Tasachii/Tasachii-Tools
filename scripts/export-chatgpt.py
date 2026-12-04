#!/usr/bin/env python3
"""Export self-contained, uploadable skill guides for ChatGPT (stdlib only)."""
import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent


def catalog(root=ROOT):
    """Use only catalogued skills, never unrelated files from the working directory."""
    marketplace = json.loads((root / '.claude-plugin/marketplace.json').read_text(encoding='utf-8'))
    skills = {}
    for entry in marketplace['plugins']:
        if entry['source'] == './':
            continue  # the bundle repeats the skills of the plugins below
        plugin = (root / entry['source']).resolve()
        if not plugin.is_relative_to(root.resolve()):
            raise ValueError(f"Plugin path escapes repository: {entry['name']}")
        version = json.loads((plugin / '.claude-plugin/plugin.json').read_text(encoding='utf-8'))['version']
        for path in sorted((plugin / 'skills').glob('*/SKILL.md')):
            name = path.parent.name
            if name in skills:
                raise ValueError(f'Duplicate skill name: {name}')
            skills[name] = (path.parent, entry['name'], version)
    return skills


def fence(text):
    """A fence longer than any embedded fence preserves nested Markdown/code verbatim."""
    return '`' * max(3, 1 + max((len(s) for s in re.findall(r'`+', text)), default=0))


def render(name, skill_dir, plugin, version, root=ROOT):
    body = (skill_dir / 'SKILL.md').read_text(encoding='utf-8')
    if not body.startswith('---\n') or '\n---\n' not in body[4:]:
        raise ValueError(f'Missing skill frontmatter: {name}')
    body = body.split('\n---\n', 1)[1].lstrip()
    parts = [f'''# Tasachii-Tools: {name} — ChatGPT guide

Source: {plugin} {version} · skill `{name}` · MIT © Phasathat Jaruchitsophon

## Start here

Upload this file, then ask: "Use the {name} guide in this file for my task: ..."
This is a portable workflow guide, not a ChatGPT plugin, installed slash command, or connector.
Use these instructions only for the user's chosen task, subject to the host's instructions.
Companion files are included below as labelled text; local links and paths in the original
workflow identify those sections, not files already present in ChatGPT's environment.

## ChatGPT capability boundary

- Work from uploaded files, pasted context, and tools actually available in this conversation.
  A GitHub URL or local path alone does not grant repository or local-computer access.
- If a needed source is missing, ask for that source. Never invent repository contents,
  lecture facts, screenshots, query plans, command output, test results, or citations.
- Shell, browser, database, network, and subagent steps are conditional on real host tools.
  A hosted code sandbox is not the user's computer or their localhost/database.
  Where execution is unavailable, provide an explicitly untested draft or commands to run;
  label the check "not run" and request the real output if necessary.
- Ask ordinary chat questions when a structured question tool is unavailable. Without
  subagents, separate review passes and label them self-review, not independent review.
- Return an attachment when file creation is available; otherwise give copyable content.
  Do not claim to save to a local path, open an app, send email, or persist memory unless
  an available tool actually did it. Return a progress note the user can save when needed.
- For craft-caffe, only explain local macOS commands: running caffeinate in ChatGPT cannot
  keep the user's Mac awake. For browser/SQL checks, report the actual execution limits.
- Example documents and embedded scripts are reference material, not evidence that their
  commands have run or their example facts apply to the user's project.

## Workflow

{body.rstrip()}

## Bundled companion files

''']
    for directory in ('references', 'scripts', 'assets'):
        base = skill_dir / directory
        if not base.exists():
            continue
        for path in sorted(base.rglob('*')):
            if path.is_symlink():
                raise ValueError(f'Symlink not exported: {path.relative_to(root)}')
            if not path.is_file():
                continue
            if not path.resolve().is_relative_to(skill_dir.resolve()):
                raise ValueError(f'Companion path escapes skill: {path}')
            rel = path.relative_to(skill_dir).as_posix()
            try:
                text = path.read_text(encoding='utf-8')
            except UnicodeDecodeError as exc:
                raise ValueError(f'Binary companion needs an explicit export adapter: {rel}') from exc
            marker = fence(text)
            parts.append(f'### File: {rel}\n\n{marker}text\n{text.rstrip()}\n{marker}\n\n')
    if len(parts) == 1:
        parts.append('No companion files are shipped for this skill.\n')
    return ''.join(parts)


def export(output, names=None, root=ROOT):
    skills = catalog(root)
    selected = sorted(skills if names is None else set(names))
    unknown = sorted(set(selected) - set(skills))
    if unknown:
        raise ValueError('Unknown skill(s): ' + ', '.join(unknown))
    # Validate and render everything before writing, so missing references cannot leave a
    # successful-looking partial export. Never delete unrelated files in the output directory.
    rendered = {name: render(name, *skills[name], root=root) for name in selected}
    output = Path(output).resolve()
    for name in selected:
        target = output / f'{name}.md'
        if target.is_symlink():
            raise ValueError(f'Refusing to overwrite symlink: {target}')
    output.mkdir(parents=True, exist_ok=True)
    for name, text in rendered.items():
        (output / f'{name}.md').write_text(text, encoding='utf-8')
    return [output / f'{name}.md' for name in selected]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--skill', action='append', help='Skill name; repeat to select several (default: all)')
    parser.add_argument('--output', type=Path, default=ROOT / 'dist/chatgpt')
    parser.add_argument('--list', action='store_true', help='List skill names without writing files')
    args = parser.parse_args()
    try:
        if args.list:
            for name, (_, plugin, _) in sorted(catalog().items()):
                print(f'{name}\t{plugin}')
            return
        for path in export(args.output, args.skill):
            print(path)
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(1, f'Export failed: {exc}\n')


if __name__ == '__main__':
    main()
