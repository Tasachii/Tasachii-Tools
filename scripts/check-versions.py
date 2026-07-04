#!/usr/bin/env python3
"""Guard against version drift across the marketplace, each plugin, the README, and the CHANGELOG.

Static invariants (all decidable from a single working tree):
- Every plugin's `plugin.json` version matches its row in the README "## Plugins" table.
- The marketplace `metadata.version` is valid semver.
- The README "Versioning" prose mention (``currently `X.Y.Z` ``) matches the marketplace version.
- The plugin-name set in `marketplace.json` equals the set of rows in the README table.
- The CHANGELOG's newest entry equals the marketplace version — so a marketplace bump without a
  matching CHANGELOG entry, or a CHANGELOG entry ahead of the manifest, is caught in both directions.
- Every CHANGELOG header is `## X.Y.Z — YYYY-MM-DD`, semver, a real date, strictly descending.
- Each plugin's current version string appears somewhere in the CHANGELOG — a plugin bump that was
  never recorded is caught.

Plugin versions and the marketplace (repo release) version are independent — this does NOT require
them to match each other, only that each is internally consistent with where it is written down.
"""
import datetime
import json
import os
import re
import sys

SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
CHANGELOG_HEADER = re.compile(r"^##\s+(\d+\.\d+\.\d+)\s+—\s+(\d{4}-\d{2}-\d{2})\s*$")


def _load_json(path):
    with open(path) as f:
        return json.load(f)


def _read(path):
    with open(path) as f:
        return f.read()


def _readme_table_versions(text):
    """Parse the '## Plugins' markdown table into {plugin_name: version}."""
    out, in_plugins = {}, False
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("## "):
            in_plugins = s.lower().startswith("## plugins")
            continue
        if in_plugins and s.startswith("|"):
            cells = [c.strip().strip("`") for c in s.strip("|").split("|")]
            if len(cells) >= 2 and SEMVER.match(cells[1]):  # skips header + separator rows
                out[cells[0]] = cells[1]
    return out


def _changelog_headers(text):
    """Every '## X.Y.Z — DATE' header, top-to-bottom, as (version, date_str, line_no)."""
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        m = CHANGELOG_HEADER.match(line.strip())
        if m:
            out.append((m.group(1), m.group(2), i))
    return out


def check(root="."):
    errors = []
    mkt = _load_json(os.path.join(root, ".claude-plugin/marketplace.json"))
    mv = mkt["metadata"]["version"]
    if not SEMVER.match(mv):
        errors.append(f"marketplace metadata.version is not semver: {mv!r}")

    readme = _read(os.path.join(root, "README.md"))
    table = _readme_table_versions(readme)

    # Plugin versions: plugin.json == README table row.
    for p in mkt["plugins"]:
        name, src = p["name"], p["source"]
        pv = _load_json(os.path.join(root, src, ".claude-plugin/plugin.json"))["version"]
        if table.get(name) != pv:
            errors.append(
                f"README Plugins table lists {name}={table.get(name)} but plugin.json says {pv}"
            )

    # Plugin-name set: marketplace == README table.
    mkt_names = {p["name"] for p in mkt["plugins"]}
    if mkt_names != set(table):
        only_mkt = sorted(mkt_names - set(table))
        only_readme = sorted(set(table) - mkt_names)
        errors.append(
            "plugin-name mismatch between marketplace.json and the README table "
            f"(only in marketplace: {only_mkt}; only in README: {only_readme})"
        )

    # README prose mention of the marketplace version.
    mention = re.search(r"currently `(\d+\.\d+\.\d+)`", readme)
    if not mention:
        errors.append("README Versioning section has no ``currently `X.Y.Z` `` marketplace mention")
    elif mention.group(1) != mv:
        errors.append(
            f"README says marketplace is currently {mention.group(1)} but manifest says {mv}"
        )

    # CHANGELOG: newest entry == marketplace version; headers valid, dated, descending.
    changelog = _read(os.path.join(root, "CHANGELOG.md"))
    headers = _changelog_headers(changelog)
    if not headers:
        errors.append("CHANGELOG.md has no '## X.Y.Z — YYYY-MM-DD' entries")
    else:
        top_ver = headers[0][0]
        if top_ver != mv:
            errors.append(
                f"CHANGELOG newest entry is {top_ver} but marketplace metadata.version is {mv} "
                "(bump the manifest and CHANGELOG together)"
            )
        prev = None
        for ver, date_str, ln in headers:
            try:
                datetime.date.fromisoformat(date_str)
            except ValueError:
                errors.append(f"CHANGELOG line {ln}: {date_str!r} is not a real ISO date")
            tup = tuple(int(x) for x in ver.split("."))
            if prev is not None and not tup < prev:
                errors.append(f"CHANGELOG line {ln}: {ver} is not strictly below the entry above it")
            prev = tup

    # Each plugin's current version must be recorded somewhere in the CHANGELOG.
    for name, ver in table.items():
        if not re.search(rf"(?<!\d){re.escape(ver)}(?!\d)", changelog):
            errors.append(f"CHANGELOG never mentions {name}'s current version {ver}")

    return errors


def main():
    errors = check(".")
    if errors:
        for e in errors:
            print(f"::error::{e}")
        sys.exit(1)
    print("Versions consistent: plugins ↔ README ↔ marketplace ↔ CHANGELOG all agree.")


if __name__ == "__main__":
    main()
