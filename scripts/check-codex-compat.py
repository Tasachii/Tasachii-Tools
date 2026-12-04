#!/usr/bin/env python3
"""Cross-tool portability — every skill must run on Codex as well as Claude Code.

The marketplace installs unchanged into Codex (`codex plugin marketplace add` copies the same
`SKILL.md` files verbatim), so a skill breaks on Codex only when its body assumes something the
Claude Code host provides and Codex does not. Two such assumptions are checked here:

1. `${CLAUDE_PLUGIN_ROOT}` fallback (hard error). Claude Code exports `CLAUDE_PLUGIN_ROOT` when it
   runs a plugin skill; Codex does not. A SKILL.md that invokes a shipped script through
   `${CLAUDE_PLUGIN_ROOT}/…` must therefore also spell out a fallback for when the variable is
   unset — resolve the script relative to the skill's own directory — or the command dies on
   Codex. This is the one provable portability bug class, so it fails the build.

2. Claude-only harness tokens (advisory). A reference to a tool that exists only inside Claude
   Code (e.g. the `claude-in-chrome` MCP) is fine when it is an optional, gracefully-degrading
   path, but a hard dependency on it would not work under Codex. These are surfaced as non-fatal
   advisories for human review rather than failing the build, mirroring `check-triggers`. Generic
   tools available to both hosts (e.g. `chrome-devtools`) are intentionally not flagged.
"""
import os
import re
import sys

ROOT_TOKEN = re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}")
# A fallback counts only when it says the variable itself is unset — "`${CLAUDE_PLUGIN_ROOT}` is
# unset", "`CLAUDE_PLUGIN_ROOT` is not defined", "hosts that do not export `CLAUDE_PLUGIN_ROOT`".
# Generic "resolve files relative to this skill" guidance is not enough (every skill carries that
# sentence in its host block), and neither is an unrelated "missing" or "unavailable" that merely
# sits near the variable. The check is per file: one such sentence covers every use in that file,
# so keep it beside the command.
_UNSET = r"(?:unset|unavailable|undefined|empty|missing|not\s+(?:set|defined|available|exported))"
FALLBACK = re.compile(
    r"CLAUDE_PLUGIN_ROOT\W{0,4}\s+(?:variable\s+)?"
    r"(?:is\s+" + _UNSET + r"|isn['’]t\s+(?:set|defined|available|exported))"
    r"|(?:does\s+not|doesn['’]t|do\s+not|don['’]t)\s+(?:set|export|define|provide)\s+\W{0,4}CLAUDE_PLUGIN_ROOT",
    re.IGNORECASE,
)
# Tools that exist only inside the Claude Code host. `chrome-devtools` is deliberately absent — it
# is a generic MCP available to Codex too.
CLAUDE_ONLY_TOKENS = ("claude-in-chrome", "mcp__claude-in-chrome")


def _read(path):
    with open(path) as f:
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
                yield sk, sp
            # Reference files are loaded on demand and run the same commands.
            refs = os.path.join(skills, sk, "references")
            if os.path.isdir(refs):
                for ref in sorted(os.listdir(refs)):
                    if ref.endswith(".md"):
                        yield sk, os.path.join(refs, ref)


def check(root="."):
    errors = []
    for sk, sp in _skill_files(root):
        text = _read(sp)
        rel = os.path.relpath(sp, root)
        if ROOT_TOKEN.search(text) and not FALLBACK.search(text):
            errors.append(
                f"{rel}: uses ${{CLAUDE_PLUGIN_ROOT}} without a fallback for when it is unset — "
                "only Claude Code exports it. Add a sentence such as 'If `${CLAUDE_PLUGIN_ROOT}` is unset, "
                "resolve the script relative to this skill's own directory'"
            )
    return errors


def advisories(root="."):
    """Non-fatal: SKILL.md bodies that name a Claude-only host tool (review for graceful fallback)."""
    out = []
    for sk, sp in _skill_files(root):
        low = _read(sp).lower()
        hits = sorted({t for t in CLAUDE_ONLY_TOKENS if t in low})
        if hits:
            out.append((sk, hits))
    return out


def main():
    errors = check(".")
    for sk, hits in advisories("."):
        print(f"::warning::{sk} references Claude-only tool(s) {hits} — ensure it degrades on Codex")
    if errors:
        for e in errors:
            print(f"::error::{e}")
        sys.exit(1)
    print("Codex-compatible: no skill hard-depends on ${CLAUDE_PLUGIN_ROOT} without a fallback.")


if __name__ == "__main__":
    main()
