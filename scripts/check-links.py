#!/usr/bin/env python3
"""Offline Markdown link integrity — a local companion to the lychee CI job.

Over every Markdown file (minus the two illustrative `references/` trees that lychee also excludes,
and minus code blocks), it checks that:
- relative file links resolve on disk;
- intra- and cross-document `#anchor` fragments resolve to a real heading (GitHub-style slugs).
External `http(s)`/`mailto:` links are left to lychee. Being offline and dependency-free, this runs
in the fault-injection self-test and on machines without lychee installed.
"""
import glob
import os
import re
import sys

EXCLUDE_DIRS = (
    "plugins/craft-readme/skills/craft-readme/references",
    "plugins/craft-slides/skills/craft-slides/references",
    "plugins/craft-html/skills/craft-html/references",
    ".git",
    ".omc",
    ".ruff_cache",
    "node_modules",
    "dist",
)
LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$")


def _read(path):
    with open(path) as f:
        return f.read()


def _strip_code(text):
    return re.sub(r"```.*?```", "", text, flags=re.DOTALL)


def _slug(text):
    """Approximate GitHub's heading-anchor slug: lowercase, drop punctuation but keep hyphens."""
    h = text.strip().lower().replace("`", "")
    h = re.sub(r"[^\w\s-]", "", h, flags=re.UNICODE)
    return re.sub(r"\s+", "-", h)


def _anchors(text):
    seen, out = {}, set()
    for line in _strip_code(text).splitlines():
        m = HEADING.match(line)
        if not m:
            continue
        base = _slug(m.group(1))
        n = seen.get(base, 0)
        out.add(base if n == 0 else f"{base}-{n}")
        seen[base] = n + 1
    return out


def _md_files(root):
    for path in sorted(glob.glob(os.path.join(root, "**", "*.md"), recursive=True)):
        rel = os.path.relpath(path, root)
        if any(rel == d or rel.startswith(d + os.sep) for d in EXCLUDE_DIRS):
            continue
        yield rel, path


def check(root="."):
    errors = []
    anchor_cache = {}

    def anchors_of(path):
        if path not in anchor_cache:
            anchor_cache[path] = _anchors(_read(path)) if os.path.exists(path) else None
        return anchor_cache[path]

    for rel, path in _md_files(root):
        text = _strip_code(_read(path))
        for m in LINK.finditer(text):
            target = m.group(1).strip()
            if target.startswith(("http://", "https://", "mailto:", "tel:")):
                continue
            filepart, _, frag = target.partition("#")
            if filepart:
                dest = os.path.normpath(os.path.join(os.path.dirname(path), filepart))
                if not os.path.exists(dest):
                    errors.append(f"{rel}: link '{target}' -> missing file {filepart}")
                    continue
            else:
                dest = path
            if frag:
                anch = anchors_of(dest)
                if anch is not None and _slug(frag) not in anch:
                    errors.append(f"{rel}: link '{target}' -> no heading anchor #{frag}")
    return errors


def main():
    errors = check(".")
    if errors:
        for e in errors:
            print(f"::error::{e}")
        sys.exit(1)
    print("Links resolve: every relative Markdown link and anchor points at something real.")


if __name__ == "__main__":
    main()
