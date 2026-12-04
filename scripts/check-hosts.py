#!/usr/bin/env python3
"""Host limits — every skill must load whole on every supported host.

Checks, each tied to a limit a host actually enforces:

1. Host block. Every SKILL.md carries the same `## Host compatibility` section, once, directly
   under its title. Skills load one at a time, so the shared rules (use only the tools the host
   exposes, resolve bundled files from the skill directory, report unexecuted checks) must travel
   inside each skill. `--write` rewrites the block everywhere from HOST_BLOCK below.

2. Body size. Antigravity loads only the first 24,000 bytes of a SKILL.md body
   (`agy plugin validate`: "the body is N bytes; only the first 24000 are loaded"). A longer body
   silently loses its tail there, so longer material belongs in `references/`.

3. Description size. Every host lists skill descriptions inside a shared context budget, and a long
   one is the first to go. Observed on Antigravity (`agy` 1.5.24, 126 skills enabled): the skills
   dropped from the model's list had descriptions of 784–1,059 bytes, among the longest installed,
   while shorter ones stayed. Grok cuts a description at 1,024 characters. The 700-byte ceiling
   here is this project's margin under both, not a constant any host publishes. Bytes, not
   characters, because Thai text costs three bytes a character.

4. Line endings. A SKILL.md uses LF. CRLF would make every size above differ from what a host
   reads, and `--write` would have to guess which ending to keep.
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
BULLETS = HOST_BLOCK.count("\n- ")
# A fence opener or closer: up to three spaces, then at least three backticks or tildes.
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
# A hand-wrapped bullet continues on a line indented by one to three spaces.
CONTINUATION = re.compile(r"^ {1,3}\S")


def _read(path):
    """Raw text with line endings untouched, so sizes match what a host reads."""
    with open(path, "rb") as f:
        return f.read().decode("utf-8")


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


def _outline(body):
    """(offset just past the first H1, [(start, end) of each host block]) outside code fences.

    A block is the heading plus at most BULLETS bullets, each with its wrapped continuation lines.
    Stopping at that count means a list the author wrote right under a complete block is never
    taken for part of it, and text inside a fenced example is never touched. One limit remains: a
    block cut short by hand and followed, with no blank line, by the author's own list cannot be
    told apart from a full block — keep a blank line after the block.
    """
    lines = body.splitlines(keepends=True)
    title_end, blocks, offset, fence, i = None, [], 0, None, 0
    while i < len(lines):
        line = lines[i]
        mark = FENCE.match(line)
        if fence:
            # Only a marker of the same character, at least as long, alone on its line, closes it.
            if mark and mark.group(1)[0] == fence[0] and len(mark.group(1)) >= len(fence) \
                    and line.strip() == mark.group(1):
                fence = None
        elif mark:
            fence = mark.group(1)
        elif title_end is None and line.startswith("# "):
            title_end = offset + len(line)
        elif line.rstrip() == HOST_HEADING:
            end, j, bullets = offset + len(line), i + 1, 0
            while j < len(lines) and bullets < BULLETS and lines[j].startswith("- "):
                bullets += 1
                end += len(lines[j])
                j += 1
                while j < len(lines) and CONTINUATION.match(lines[j]):
                    end += len(lines[j])
                    j += 1
            blocks.append((offset, end))
            offset, i = end, j
            continue
        offset += len(line)
        i += 1
    return title_end, blocks


def _closing_quote(text, quote):
    """Index of the quote that ends a YAML quoted scalar, or -1 while it is still open."""
    i = 0
    while i < len(text):
        if quote == '"' and text[i] == "\\":
            i += 2
            continue
        if text[i] == quote:
            if quote == "'" and text[i + 1:i + 2] == "'":
                i += 2
                continue
            return i
        i += 1
    return -1


def _description(frontmatter):
    """The description as a host reads it: one line, whitespace folded. None when absent.

    Handles the three YAML shapes a description takes — plain, quoted (which may continue on
    unindented lines until the closing quote), and block (`>` / `|`) — without counting a
    following key or a `#` comment line as part of it.
    """
    lines = frontmatter.split("\n")
    for index, line in enumerate(lines):
        if line.startswith("description:"):
            value = line[len("description:"):].strip()
            rest = lines[index + 1:]
            break
    else:
        return None

    if value[:1] in ('"', "'"):
        quote, text = value[0], value[1:]
        end = _closing_quote(text, quote)
        for extra in rest:
            if end != -1:
                break
            text += " " + extra.strip()
            end = _closing_quote(text, quote)
        parts = [text if end == -1 else text[:end]]
    else:
        # Plain and block scalars continue only on indented (or blank) lines.
        parts = [] if value[:1] in (">", "|") else [value]
        for extra in rest:
            if extra.strip() and not extra[:1].isspace():
                break
            parts.append(extra)
    return " ".join(" ".join(parts).split())


def check(root="."):
    errors = []
    for sp in _skill_files(root):
        rel = os.path.relpath(sp, root)
        text = _read(sp)
        if "\r" in text:
            errors.append(f"{rel}: uses CRLF line endings — convert the file to LF")
            continue
        frontmatter, body = _split(text)
        if frontmatter is None:
            continue  # check-schema reports missing frontmatter

        blocks = [body[start:end] for start, end in _outline(body)[1]]
        fix = "run python3 scripts/check-hosts.py --write"
        if not blocks:
            errors.append(f"{rel}: no '{HOST_HEADING}' section — {fix}")
        elif len(blocks) > 1:
            errors.append(f"{rel}: more than one '{HOST_HEADING}' section — {fix}")
        elif blocks[0] != HOST_BLOCK:
            errors.append(f"{rel}: host block differs from the shared text — {fix}")
        elif _with_block(body) != body:
            errors.append(f"{rel}: host block is misplaced or mis-spaced (it belongs directly under the title) — {fix}")

        size = len(body.encode("utf-8"))
        if size > BODY_MAX_BYTES:
            errors.append(
                f"{rel}: body is {size} bytes; Antigravity loads only the first {BODY_MAX_BYTES} — "
                "move reference material into references/ and link to it"
            )

        description = _description(frontmatter)
        if description is not None:
            length = len(description.encode("utf-8"))
            if length > DESCRIPTION_MAX_BYTES:
                errors.append(
                    f"{rel}: description is {length} bytes; keep it within {DESCRIPTION_MAX_BYTES} — "
                    "hosts drop the longest descriptions from the skill list first"
                )
    return errors


def _with_block(body):
    """The body with exactly one host block, directly under the title; nothing else changes."""
    stripped = body
    for start, end in reversed(_outline(body)[1]):
        # Take the one blank line a rebuilt block is followed by, so a second run changes nothing.
        if stripped[end:end + 1] == "\n":
            end += 1
        stripped = stripped[:start] + stripped[end:]
    at = _outline(stripped)[0]
    if at is None:
        # No title outside a code fence: the block leads the body.
        lead = "\n" if stripped.startswith("\n") else ""
        return lead + HOST_BLOCK + "\n" + stripped.lstrip("\n")
    return stripped[:at].rstrip("\n") + "\n\n" + HOST_BLOCK + "\n" + stripped[at:].lstrip("\n")


def write(root="."):
    """Insert or repair the host block in every SKILL.md. Returns the paths that changed."""
    changed = []
    for sp in _skill_files(root):
        text = _read(sp)
        if "\r" in text:
            continue  # check() reports it; rewriting would silently change the line endings
        frontmatter, body = _split(text)
        if frontmatter is None:
            continue
        new_body = _with_block(body)
        if new_body != body:
            with open(sp, "wb") as f:
                f.write((text[: len(text) - len(body)] + new_body).encode("utf-8"))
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
    print("Host limits respected: shared host block, body size, description size, line endings.")


if __name__ == "__main__":
    main()
