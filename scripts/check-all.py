#!/usr/bin/env python3
"""Run every marketplace guard in one shot: `python3 scripts/check-all.py`.

Loads each guard (the `check-*.py` scripts and `sync-manifests.py`), runs its `check(root)`, and reports a per-guard PASS/FAIL summary.
Exits non-zero if any guard reports an error. Trigger advisories (over-broad bare words) are printed
but never fail the run. This is the single local gate mirrored by CI.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

GUARDS = [
    ("versions", "check-versions.py"),
    ("plugins", "check-plugins.py"),
    ("schema", "check-schema.py"),
    ("references", "check-references.py"),
    ("links", "check-links.py"),
    ("triggers", "check-triggers.py"),
    ("codex-compat", "check-codex-compat.py"),
    ("hosts", "check-hosts.py"),
    ("manifests", "sync-manifests.py"),
    ("shell", "check-shell.py"),
]


def _load(fname):
    spec = importlib.util.spec_from_file_location(fname.replace("-", "_")[:-3], os.path.join(HERE, fname))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else ROOT
    total = 0
    for label, fname in GUARDS:
        mod = _load(fname)
        errors = mod.check(root)
        if label == "triggers":
            for trigger, skills in mod.advisories(root):
                print(f"  · advisory: broad trigger {trigger!r} ({', '.join(skills)})")
        if label == "codex-compat":
            for skill, tokens in mod.advisories(root):
                print(f"  · advisory: {skill} names Claude-only tool(s) {tokens} — check it degrades on Codex")
        if errors:
            print(f"FAIL {label}: {len(errors)} problem(s)")
            for e in errors:
                print(f"     - {e}")
            total += len(errors)
        else:
            print(f"PASS {label}")
    if total:
        print(f"\n{total} problem(s) across guards.")
        sys.exit(1)
    print("\nAll guards pass.")


if __name__ == "__main__":
    main()
