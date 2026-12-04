#!/usr/bin/env python3
"""Trigger hygiene across skills — no two skills may claim the same phrase; flag over-broad ones.

Claude Code activates a skill from the trigger phrases quoted in its frontmatter `description`. Two
skills that quote the *same* phrase race each other, so a shared phrase is a hard error. Separately,
a bare one-word trigger (`readme`, `qa`, `tsc`, `slides`) is easy to fire by accident; those are
reported as non-fatal advisories, not failures.
"""
import os
import re
import sys
from collections import defaultdict

# Matching-quote spans at word boundaries — so an apostrophe inside prose ("project's") is not read
# as an opening quote and paired across the next real trigger.
SINGLE = re.compile(r"(?<![A-Za-z0-9])'([^'\n]+?)'(?![A-Za-z0-9])")
DOUBLE = re.compile(r'"([^"\n]+?)"')
BROAD_MAX = 6  # a bare ASCII word this short is easy to trip over


def _read(path):
    with open(path) as f:
        return f.read()


def _frontmatter_description(text):
    if not text.startswith("---"):
        return ""
    end = text.find("\n---", 3)
    if end == -1:
        return ""
    m = re.search(r"^description:\s*(.*)$", text[3:end], re.MULTILINE)
    return m.group(1).strip() if m else ""


def _triggers(root):
    """Map each normalized trigger phrase to the set of skills that claim it."""
    out = defaultdict(set)
    base = os.path.join(root, "plugins")
    if not os.path.isdir(base):
        return out
    for name in sorted(os.listdir(base)):
        skills = os.path.join(base, name, "skills")
        if not os.path.isdir(skills):
            continue
        for sk in sorted(os.listdir(skills)):
            sp = os.path.join(skills, sk, "SKILL.md")
            if not os.path.exists(sp):
                continue
            desc = _frontmatter_description(_read(sp))
            for phrase in SINGLE.findall(desc) + DOUBLE.findall(desc):
                norm = " ".join(phrase.lower().split())
                if norm:
                    out[norm].add(sk)
    return out


def check(root="."):
    errors = []
    for trigger, skills in sorted(_triggers(root).items()):
        if len(skills) > 1:
            errors.append(f"trigger {trigger!r} is claimed by multiple skills: {sorted(skills)}")
    return errors


def advisories(root="."):
    """Non-fatal: bare short single-word triggers that may over-fire."""
    out = []
    for trigger, skills in sorted(_triggers(root).items()):
        if re.fullmatch(r"[a-z]+", trigger) and len(trigger) <= BROAD_MAX:
            out.append((trigger, sorted(skills)))
    return out


def main():
    errors = check(".")
    for trigger, skills in advisories("."):
        print(f"::warning::broad bare-word trigger {trigger!r} ({', '.join(skills)}) — easy to over-fire")
    if errors:
        for e in errors:
            print(f"::error::{e}")
        sys.exit(1)
    print("Triggers clean: no phrase is claimed by two skills.")


if __name__ == "__main__":
    main()
