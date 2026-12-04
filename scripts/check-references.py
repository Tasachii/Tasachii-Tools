#!/usr/bin/env python3
"""Every path a SKILL.md points at must resolve, and runnable script paths must not depend on cwd.

Two rules, both aimed at the class of bug where a skill references a file that isn't where the
running agent will look for it:

1. Existence — any skill-shipped path (`references/…`, `scripts/…`, `assets/…`, resolved against the
   skill's own directory, and `${CLAUDE_PLUGIN_ROOT}/…`, resolved against the plugin root) must exist
   on disk. Paths about the *user's* project (`package.json`, `docs/…`, `.github/…`) are ignored —
   only the skill-owned prefixes are followed.

2. Runnable-path hygiene — inside a ```bash``` block, a skill-shipped script (`scripts/foo.mjs` …)
   must be invoked by an absolute `${CLAUDE_PLUGIN_ROOT}/…` path, never a bare cwd-relative one. A
   bare `node scripts/foo.mjs` resolves against wherever the agent happens to be, not the skill —
   exactly the craft-slides self-check bug this guard exists to prevent.
"""
import os
import re
import sys

OWNED = r"(?:references|scripts|assets)"
# Placeholder glyphs that mark an illustrative path, not a real one (`scripts/…`, `assets/<name>`).
STOP = r"\s\"'`)\]…<>*"
# A skill-owned relative path token, not preceded by a path char (so it is a real start, not the
# tail of e.g. `${CLAUDE_PLUGIN_ROOT}/skills/x/scripts/...`).
OWNED_TOKEN = re.compile(r"(?<![\w/${}])(" + OWNED + r"/[^" + STOP + r"]+)")
ROOT_TOKEN = re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^" + STOP + r"]+)")
BASH_BLOCK = re.compile(r"```(?:bash|sh)\n(.*?)```", re.DOTALL)
BARE_SCRIPT = re.compile(
    r"(?:^|[\s;&|(])(" + OWNED + r"/[^\s\"'`)]+\.(?:mjs|js|ts|py|sh))", re.MULTILINE
)


def _read(path):
    with open(path) as f:
        return f.read()


def _strip(tok):
    return tok.rstrip(".,:;")


def _skill_files(root):
    base = os.path.join(root, "plugins")
    if not os.path.isdir(base):
        return
    for name in sorted(os.listdir(base)):
        plugin_root = os.path.join(base, name)
        skills = os.path.join(plugin_root, "skills")
        if not os.path.isdir(skills):
            continue
        for sk in sorted(os.listdir(skills)):
            sp = os.path.join(skills, sk, "SKILL.md")
            if os.path.exists(sp):
                yield name, plugin_root, os.path.dirname(sp), sp


def check(root="."):
    errors = []
    for name, plugin_root, skill_dir, sp in _skill_files(root):
        text = _read(sp)
        rel = os.path.relpath(sp, root)

        # Rule 1a — skill-relative owned paths.
        for m in OWNED_TOKEN.finditer(text):
            tok = _strip(m.group(1))
            if tok.endswith("/"):
                continue
            if not os.path.exists(os.path.join(skill_dir, tok)):
                errors.append(f"{rel}: references '{tok}' but {os.path.join(skill_dir, tok)} is missing")

        # Rule 1b — ${CLAUDE_PLUGIN_ROOT}-anchored paths, resolved against the plugin root.
        for m in ROOT_TOKEN.finditer(text):
            rest = _strip(m.group(1))
            if not os.path.exists(os.path.join(plugin_root, rest)):
                errors.append(
                    f"{rel}: references ${{CLAUDE_PLUGIN_ROOT}}/{rest} but "
                    f"{os.path.join(plugin_root, rest)} is missing"
                )

        # Rule 2 — no bare cwd-relative script invocations inside bash blocks.
        for block in BASH_BLOCK.findall(text):
            for m in BARE_SCRIPT.finditer(block):
                errors.append(
                    f"{rel}: runnable command uses bare '{m.group(1)}' — it resolves against the "
                    "caller's cwd, not the skill; use ${CLAUDE_PLUGIN_ROOT}/…"
                )
    return errors


def main():
    errors = check(".")
    if errors:
        for e in errors:
            print(f"::error::{e}")
        sys.exit(1)
    print("References resolve: every skill-shipped path exists and runnable scripts are cwd-safe.")


if __name__ == "__main__":
    main()
