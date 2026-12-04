#!/usr/bin/env python3
"""Explicit schema validation for the marketplace manifest, plugin manifests, and skill frontmatter.

Goes beyond the structural presence checks in `check-plugins.py`: it asserts field *types*, that a
plugin's declared name matches its directory (not only its marketplace entry), that each skill's
frontmatter name matches its own directory, that descriptions are non-empty and within a sane
length, and that every skill actually declares triggers. Unknown/extra keys are allowed — the
official Claude Code schema carries many optional fields — so this only enforces what must hold.
"""
import json
import os
import re
import sys

SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
DESC_MAX = 2048  # generous ceiling; the real skills top out near 1.1k chars
TRIGGER_HINTS = ("trigger", "use when", "should be used when")


def _load_json(path):
    with open(path) as f:
        return json.load(f)


def _read(path):
    with open(path) as f:
        return f.read()


def _frontmatter(text):
    """Top-level `key: value` pairs from a leading `--- ... ---` YAML block, or None."""
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end == -1:
        return None
    fm = {}
    for line in text[3:end].splitlines():
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if m:
            fm[m.group(1)] = m.group(2).strip()
    return fm


def _require_str(errors, where, obj, key, *, non_empty=True):
    v = obj.get(key)
    if not isinstance(v, str):
        errors.append(f"{where}: '{key}' must be a string, got {type(v).__name__}")
        return None
    if non_empty and not v.strip():
        errors.append(f"{where}: '{key}' must be non-empty")
    return v


def check(root="."):
    errors = []
    mkt_path = os.path.join(root, ".claude-plugin/marketplace.json")
    mkt = _load_json(mkt_path)

    # --- marketplace.json ---
    _require_str(errors, "marketplace", mkt, "name")
    owner = mkt.get("owner")
    if not isinstance(owner, dict):
        errors.append("marketplace: 'owner' must be an object")
    else:
        _require_str(errors, "marketplace.owner", owner, "name")
    meta = mkt.get("metadata")
    if not isinstance(meta, dict):
        errors.append("marketplace: 'metadata' must be an object")
    else:
        _require_str(errors, "marketplace.metadata", meta, "description")
        mv = _require_str(errors, "marketplace.metadata", meta, "version")
        if mv and not SEMVER.match(mv):
            errors.append(f"marketplace.metadata.version is not semver: {mv!r}")
    plugins = mkt.get("plugins")
    if not isinstance(plugins, list) or not plugins:
        errors.append("marketplace: 'plugins' must be a non-empty array")
        plugins = []

    # --- each plugin entry + plugin.json + skills ---
    for i, p in enumerate(plugins):
        where = f"marketplace.plugins[{i}]"
        if not isinstance(p, dict):
            errors.append(f"{where}: must be an object")
            continue
        name = _require_str(errors, where, p, "name")
        _require_str(errors, where, p, "description")
        src = _require_str(errors, where, p, "source")
        if isinstance(src, str) and not src.startswith("./"):
            errors.append(f"{where}: 'source' should be a repo-relative path starting with './' ({src!r})")
        if not (isinstance(name, str) and isinstance(src, str)):
            continue
        if src == "./":
            continue  # the bundle is the repository root; sync-manifests.py checks it

        pdir = os.path.join(root, src)
        expected_dir = os.path.basename(src.rstrip("/"))
        if name != expected_dir:
            errors.append(f"{name}: plugin name does not match its directory {expected_dir!r} ({src})")

        pj_path = os.path.join(pdir, ".claude-plugin/plugin.json")
        if not os.path.exists(pj_path):
            errors.append(f"{name}: missing {pj_path}")
            continue
        pj = _load_json(pj_path)
        pn = _require_str(errors, f"{name}/plugin.json", pj, "name")
        pd = _require_str(errors, f"{name}/plugin.json", pj, "description")
        pv = _require_str(errors, f"{name}/plugin.json", pj, "version")
        if pv and not SEMVER.match(pv):
            errors.append(f"{name}/plugin.json: version not semver: {pv!r}")
        if pn is not None and pn != name:
            errors.append(f"{name}/plugin.json: name {pn!r} != marketplace/dir name {name!r}")
        if pd and len(pd) > DESC_MAX:
            errors.append(f"{name}/plugin.json: description is {len(pd)} chars (> {DESC_MAX})")
        author = pj.get("author")
        if author is not None and (not isinstance(author, dict) or not isinstance(author.get("name"), str)):
            errors.append(f"{name}/plugin.json: 'author', when present, must be an object with a string 'name'")

        # --- skills under this plugin ---
        skills_dir = os.path.join(pdir, "skills")
        if not os.path.isdir(skills_dir):
            continue
        for sk in sorted(os.listdir(skills_dir)):
            skill_path = os.path.join(skills_dir, sk)
            if not os.path.isdir(skill_path):
                continue
            sp = os.path.join(skill_path, "SKILL.md")
            if not os.path.exists(sp):
                errors.append(f"{name}/{sk}: missing SKILL.md")
                continue
            body = _read(sp)
            fm = _frontmatter(body)
            if fm is None:
                errors.append(f"{name}/{sk}: SKILL.md has no YAML frontmatter")
                continue
            fn = fm.get("name")
            if not fn:
                errors.append(f"{name}/{sk}: SKILL.md frontmatter missing 'name'")
            elif fn != sk:
                errors.append(f"{name}/{sk}: SKILL.md name {fn!r} does not match its directory {sk!r}")
            desc = fm.get("description", "")
            if not desc.strip():
                errors.append(f"{name}/{sk}: SKILL.md frontmatter missing 'description'")
            elif len(desc) > DESC_MAX:
                errors.append(f"{name}/{sk}: SKILL.md description is {len(desc)} chars (> {DESC_MAX})")
            hay = (desc + "\n" + body).lower()
            if not any(h in hay for h in TRIGGER_HINTS):
                errors.append(f"{name}/{sk}: SKILL.md declares no triggers (expected one of {TRIGGER_HINTS})")

    return errors


def main():
    errors = check(".")
    if errors:
        for e in errors:
            print(f"::error::{e}")
        sys.exit(1)
    print("Schema valid: marketplace, plugin manifests, and skill frontmatter all well-formed.")


if __name__ == "__main__":
    main()
