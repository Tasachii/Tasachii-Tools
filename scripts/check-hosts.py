#!/usr/bin/env python3
"""Host limits — every skill must load whole on every supported host.

Three checks, each tied to a limit a host actually enforces:

1. Host block. Every SKILL.md carries the same `## Host compatibility` section directly under its
   title. Skills load one at a time, so the shared rules (use only the tools the host exposes,
   resolve bundled files from the skill directory, report unexecuted checks) must travel inside
   each skill. `--write` rewrites the block everywhere from HOST_BLOCK below.

2. Body size. Antigravity loads only the first 24,000 bytes of a SKILL.md body
   (`agy plugin validate`: "the body is N bytes; only the first 24000 are loaded"). A longer body
   silently loses its tail there, so longer material belongs in `references/`.

3. Description size. Every host lists skill descriptions inside a shared context budget, and a long
   one is the first to go. Observed on Antigravity (`agy` 1.5.24, 126 skills enabled): the skills
   dropped from the model's list had descriptions of 784–1,059 bytes, among the longest installed,
   while shorter ones stayed. Grok cuts a description at 1,024 characters. The 700-byte ceiling
   here is this project's margin under both, not a constant any host publishes. Bytes, not
   characters, because Thai text costs three bytes a character.
"""
import os
import re
import sys

BODY_MAX_BYTES = 24000
DESCRIPTION_MAX_BYTES = 700

HOST_HEADING = "## Host compatibility"
HOST_BLOCK = """## Host compatibility
- Runs on any agent host that loads `SKILL.md` — Claude Code, Antigravity, Codex, Grok. Use only the tools the host exposes, and resolve bundled files relative to this skill's own directory.
- If structured questions are unavailable, ask the same questions in normal chat.
- ChatGPT or any upload-only host: use only uploaded or pasted files and enabled tools; return exportable artifacts when local writes are unavailable.
- Do not assume a local filesystem, shell, browser, database, persistent memory, or subagents.
- If a required capability is unavailable, adapt or skip it and state the limitation; mark checks not actually run as unexecuted.
- Do not claim independent or subagent review unless the host actually ran it.
"""
# The heading plus the bullet lines that follow it, up to the first non-bullet line.
BLOCK = re.compile(r"^## Host compatibility\n(?:- .*\n)*", re.MULTILINE)
DESCRIPTION = re.compile(r"^description:[ \t]*(.*?)(?=^[A-Za-z][\w-]*:|\Z)", re.MULTILINE | re.DOTALL)


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def _skill_files(root):
    base = os.path.join(root, "plugins")
    if not os.path.isdir(base):
        return
    for name in sorted(os.listdir(base)):
        skills = os.path.join(base, name, "skills")
        if not os.path.isdir(skills):
            continue
        for sk in sorted(os.listdir(skills)):
            sp = os.path.join(skills, sk, "SKILL.md")
            if os.path.exists(sp):
                yield sp


def _split(text):
    """(frontmatter, body) of a SKILL.md, or (None, text) when it has no frontmatter."""
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return None, text
    return text[4:end + 1], text[end + 5:]


def check(root="."):
    errors = []
    for sp in _skill_files(root):
        rel = os.path.relpath(sp, root)
        frontmatter, body = _split(_read(sp))
        if frontmatter is None:
            continue  # check-schema reports missing frontmatter

        blocks = BLOCK.findall(body)
        if not blocks:
            errors.append(f"{rel}: no '{HOST_HEADING}' section — run python3 scripts/check-hosts.py --write")
        elif len(blocks) > 1 or blocks[0] != HOST_BLOCK:
            errors.append(f"{rel}: host block differs from the shared text — run python3 scripts/check-hosts.py --write")

        size = len(body.encode("utf-8"))
        if size > BODY_MAX_BYTES:
            errors.append(
                f"{rel}: body is {size} bytes; Antigravity loads only the first {BODY_MAX_BYTES} — "
                "move reference material into references/ and link to it"
            )

        match = DESCRIPTION.search(frontmatter)
        if match:
            length = len(" ".join(match.group(1).split()).encode("utf-8"))
            if length > DESCRIPTION_MAX_BYTES:
                errors.append(
                    f"{rel}: description is {length} bytes; keep it within {DESCRIPTION_MAX_BYTES} — "
                    "hosts drop the longest descriptions from the skill list first"
                )
    return errors


def write(root="."):
    """Insert or replace the host block in every SKILL.md. Returns the paths that changed."""
    changed = []
    for sp in _skill_files(root):
        text = _read(sp)
        frontmatter, body = _split(text)
        if frontmatter is None:
            continue
        if BLOCK.search(body):
            new_body = BLOCK.sub(lambda _m: HOST_BLOCK, body, count=1)
        else:
            # Directly under the title: after the first H1 and the blank line that follows it.
            title = re.search(r"^# .*\n\n?", body, re.MULTILINE)
            at = title.end() if title else 0
            new_body = body[:at] + HOST_BLOCK + "\n" + body[at:]
        if new_body != body:
            with open(sp, "w", encoding="utf-8") as f:
                f.write(text[: len(text) - len(body)] + new_body)
            changed.append(os.path.relpath(sp, root))
    return changed


def main():
    if "--write" in sys.argv[1:]:
        for path in write("."):
            print(path)
        return
    errors = check(".")
    if errors:
        for e in errors:
            print(f"::error::{e}")
        sys.exit(1)
    print("Host limits respected: shared host block, body size, and description size.")


if __name__ == "__main__":
    main()
