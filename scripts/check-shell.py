#!/usr/bin/env python3
"""Shellcheck gate for the marketplace's shell surface.

Two inputs, one contract:
- `scripts/*.sh` are real programs — full shellcheck at default severity.
- ```bash fences inside each plugin's SKILL.md are snippets Claude pastes into a shell — checked
  as `-s bash` at `-S warning`, because style/info notes (e.g. SC2015's A && B || C) are the
  point of a deliberately terse one-liner, while real bugs (quoting, cd-without-exit) are not.

Skips with a note when shellcheck is not installed — the guard must not fail a contributor's
machine over an optional binary; CI's ubuntu image always ships it, so the gate is enforced there.
"""
import glob
import os
import re
import shutil
import subprocess
import sys

BASH_FENCE = re.compile(r"```bash\n(.*?)```", re.DOTALL)
# `<page.html>` / `<name>`-style documentation placeholders read as redirections to a parser;
# neutralize them before checking. Real redirections (`> file`, `2>&1`, `<<EOF`) don't match.
PLACEHOLDER = re.compile(r"<[A-Za-z][\w.\-]*>")


def _run(args, text):
    proc = subprocess.run(args, input=text, capture_output=True, text=True, check=False)
    return proc.returncode, proc.stdout.strip()


def _findings(output):
    """Compress shellcheck output to its `SC____` note lines for one-line error reporting."""
    notes = [line.strip() for line in output.splitlines() if re.search(r"SC\d{4}", line)]
    return "; ".join(notes[:3]) or "see `shellcheck` output"


def check(root):
    if shutil.which("shellcheck") is None:
        print("  · shellcheck not installed — shell guard skipped locally (CI enforces it)")
        return []
    errors = []
    for path in sorted(glob.glob(os.path.join(root, "scripts", "*.sh"))):
        rel = os.path.relpath(path, root)
        with open(path) as f:
            rc, out = _run(["shellcheck", "-"], f.read())
        if rc:
            errors.append(f"{rel}: {_findings(out)}")
    for path in sorted(glob.glob(os.path.join(root, "plugins", "*", "skills", "*", "SKILL.md"))):
        rel = os.path.relpath(path, root)
        with open(path) as f:
            text = f.read()
        for i, snippet in enumerate(BASH_FENCE.findall(text), 1):
            rc, out = _run(["shellcheck", "-s", "bash", "-S", "warning", "-"], PLACEHOLDER.sub("PLACEHOLDER", snippet))
            if rc:
                errors.append(f"{rel} bash fence #{i}: {_findings(out)}")
    return errors


if __name__ == "__main__":
    problems = check(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    for p in problems:
        print(f"FAIL {p}")
    if problems:
        sys.exit(1)
    print("shell: clean")
