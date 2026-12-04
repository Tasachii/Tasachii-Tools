#!/usr/bin/env bash
# Install Tasachii-Tools into Claude Code, Codex, and/or Antigravity in one command. Installs the
# `tasachii-tools` bundle — one plugin holding every skill — when the catalog has one.
#
# Usage:
#   scripts/install.sh                       # auto-detect installed tools
#   scripts/install.sh --tool antigravity    # auto|claude|codex|antigravity|both|all
#   scripts/install.sh --local               # use this checkout as the source
#   scripts/install.sh --source owner/repo   # use another marketplace source
#
# `both` is Claude Code + Codex; `all` adds Antigravity. Antigravity is driven through its `agy` CLI
# and takes a local checkout (a path) or a GitHub owner/repo, installed from its main branch.
set -euo pipefail

MARKETPLACE="tasachii-tools"
SOURCE="Tasachii/Tasachii-Tools"
TOOL="auto"

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MANIFEST="$REPO_ROOT/.claude-plugin/marketplace.json"

usage() {
  sed -n '2,12p' "${BASH_SOURCE[0]}"
}

die() {
  echo "error: $*" >&2
  exit 2
}

require_value() {
  local option="$1" count="$2" value="${3:-}"
  if [ "$count" -lt 2 ]; then
    die "$option requires a value"
  fi
  case "$value" in
    ""|--*) die "$option requires a value" ;;
  esac
}

while [ $# -gt 0 ]; do
  case "$1" in
    --tool)
      require_value "$1" "$#" "${2:-}"
      TOOL="$2"
      shift 2
      ;;
    --source)
      require_value "$1" "$#" "${2:-}"
      SOURCE="$2"
      shift 2
      ;;
    --local)
      SOURCE="$REPO_ROOT"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      die "unknown option: $1"
      ;;
  esac
done

case "$TOOL" in
  auto|claude|codex|antigravity|both|all) ;;
  *) die "unknown --tool: $TOOL (use auto|claude|codex|antigravity|both|all)" ;;
esac

command -v python3 >/dev/null 2>&1 || {
  echo "error: python3 is required to read the marketplace manifest and CLI status" >&2
  exit 1
}

# Read the catalog rather than scanning plugins/*, where unrelated development directories may
# exist. The parser also rejects malformed entries before any host's configuration is changed.
plugin_names="$(python3 -c '
import json
import sys

with open(sys.argv[1], encoding="utf-8") as stream:
    data = json.load(stream)
plugins = data.get("plugins")
if not isinstance(plugins, list) or not plugins:
    raise SystemExit("marketplace manifest has no plugins")
names, bundle = [], []
for plugin in plugins:
    name = plugin.get("name") if isinstance(plugin, dict) else None
    if not isinstance(name, str) or not name or "\n" in name:
        raise SystemExit("marketplace manifest contains an invalid plugin name")
    names.append(name)
    if plugin.get("source") == "./":
        bundle.append(name)
# The bundle already holds every skill; installing the single plugins beside it would load each
# skill twice, so the bundle alone is installed when the catalog has one.
print("\n".join(bundle or names))
' "$MANIFEST")"

# The bundle plugin lives at the repository root, not under plugins/<name>. Empty when there is none.
bundle_name="$(python3 -c '
import json
import sys

with open(sys.argv[1], encoding="utf-8") as stream:
    plugins = json.load(stream).get("plugins") or []
names = [p.get("name") for p in plugins if isinstance(p, dict) and p.get("source") == "./"]
print(names[0] if names and isinstance(names[0], str) else "")
' "$MANIFEST")"

# The single plugins the bundle already contains. Installing the bundle beside any of them would
# load the same skill twice, so a host that has one keeps what it has and is told why.
single_names="$(python3 -c '
import json
import sys

with open(sys.argv[1], encoding="utf-8") as stream:
    plugins = json.load(stream).get("plugins") or []
if any(isinstance(p, dict) and p.get("source") == "./" for p in plugins):
    for plugin in plugins:
        if isinstance(plugin, dict) and plugin.get("source") != "./" and isinstance(plugin.get("name"), str):
            print(plugin["name"])
' "$MANIFEST")"

# Print the single plugins found in a newline list of installed names; succeed when there are any.
installed_singles() {
  local installed="$1" suffix="$2" name found=""
  while IFS= read -r name; do
    [ -n "$name" ] || continue
    if contains_line "$name$suffix" "$installed"; then
      found="$found $name"
    fi
  done <<EOF
$single_names
EOF
  [ -n "$found" ] || return 1
  echo "${found# }"
}

require_binary() {
  local bin="$1"
  if ! command -v "$bin" >/dev/null 2>&1; then
    echo "error: '$bin' was selected but was not found on PATH" >&2
    return 1
  fi
}

# Normalize the two hosts' documented JSON formats into one newline-delimited value list.
# A CLI failure, invalid JSON, or unexpected schema remains a real failure because pipefail is set.
list_values() {
  local bin="$1" host="$2" kind="$3" raw status
  if [ "$kind" = "marketplaces" ]; then
    if raw="$("$bin" plugin marketplace list --json)"; then
      :
    else
      status=$?
      return "$status"
    fi
  else
    if raw="$("$bin" plugin list --json)"; then
      :
    else
      status=$?
      return "$status"
    fi
  fi
  printf '%s' "$raw" | python3 -c '
import json
import sys

host, kind = sys.argv[1:]
data = json.load(sys.stdin)
if host == "claude":
    rows = data
    key = "name" if kind == "marketplaces" else "id"
else:
    container = "marketplaces" if kind == "marketplaces" else "installed"
    rows = data.get(container) if isinstance(data, dict) else None
    key = "name" if kind == "marketplaces" else "pluginId"
if not isinstance(rows, list):
    raise SystemExit(f"unexpected {host} {kind} JSON schema")
for row in rows:
    value = row.get(key) if isinstance(row, dict) else None
    if not isinstance(value, str):
        raise SystemExit(f"unexpected {host} {kind} JSON row without {key!r}")
    print(value)
' "$host" "$kind"
}

contains_line() {
  local wanted="$1" values="$2" value
  while IFS= read -r value; do
    [ "$value" = "$wanted" ] && return 0
  done <<EOF
$values
EOF
  return 1
}

install_into() {
  local bin="$1" verb="$2" marketplace_names installed_ids name plugin_id singles

  marketplace_names="$(list_values "$bin" "$bin" marketplaces)"
  if contains_line "$MARKETPLACE" "$marketplace_names"; then
    echo "= $bin: marketplace $MARKETPLACE is already configured"
  else
    echo "→ $bin: adding marketplace ($SOURCE)"
    "$bin" plugin marketplace add "$SOURCE"
  fi

  installed_ids="$(list_values "$bin" "$bin" plugins)"
  if singles="$(installed_singles "$installed_ids" "@$MARKETPLACE")"; then
    echo "· $bin: skipped — single plugins are already installed ($singles)."
    echo "  Uninstall them and run this again to switch to $bundle_name; both together load each skill twice."
    return 0
  fi
  while IFS= read -r name; do
    [ -n "$name" ] || continue
    plugin_id="$name@$MARKETPLACE"
    if contains_line "$plugin_id" "$installed_ids"; then
      echo "= $bin: $plugin_id is already installed"
      continue
    fi
    echo "→ $bin: installing $plugin_id"
    "$bin" plugin "$verb" "$plugin_id"
  done <<EOF
$plugin_names
EOF
}

# Antigravity has no command for adding a third-party marketplace, so each plugin is installed
# directly: from a local checkout, or from the plugin's folder in a GitHub repository.
# A source that starts like a path is a checkout; anything else must be exactly owner/repo.
antigravity_source_is_local() {
  case "$SOURCE" in
    /*|./*|../*|.|..) return 0 ;;
  esac
  return 1
}

# Where a plugin sits inside a source: the bundle is the root, the others are plugins/<name>.
plugin_is_bundle() {
  [ -n "$bundle_name" ] && [ "$1" = "$bundle_name" ]
}

antigravity_source_ok() {
  local name
  if antigravity_source_is_local; then
    # Every plugin to install must be there, so a missing folder cannot stop the run halfway.
    while IFS= read -r name; do
      [ -n "$name" ] || continue
      if plugin_is_bundle "$name"; then
        [ -f "$SOURCE/plugin.json" ] || return 1
      else
        [ -d "$SOURCE/plugins/$name" ] || return 1
      fi
    done <<EOF
$plugin_names
EOF
    return 0
  fi
  case "$SOURCE" in
    *.git|*/.|*/..) return 1 ;;
  esac
  [[ "$SOURCE" =~ ^[A-Za-z0-9]([A-Za-z0-9-]*[A-Za-z0-9])?/[A-Za-z0-9._-]+$ ]]
}

# Reject an unusable source before any host is changed, so a bad value cannot leave a half-install.
check_antigravity_source() {
  antigravity_source_ok ||
    die "Antigravity needs --source owner/repo (GitHub) or a checkout holding the plugin folders (--local); got: $SOURCE"
}

# Antigravity copies the folder it is given. For the bundle that folder is the whole checkout, so
# hand it a clean copy instead: tracked and untracked files, nothing Git ignores (.git itself,
# node_modules, caches). Prints the copy's path, or nothing when the source is not a Git checkout.
STAGED=""
cleanup_staged() {
  if [ -n "$STAGED" ]; then
    rm -rf "$STAGED"
  fi
}
trap cleanup_staged EXIT

stage_checkout() {
  python3 -c '
import os
import shutil
import subprocess
import sys
import tempfile

source = sys.argv[1]
try:
    listed = subprocess.run(
        ["git", "-C", source, "ls-files", "-co", "--exclude-standard", "-z"],
        capture_output=True, check=True,
    ).stdout
except (OSError, subprocess.CalledProcessError):
    raise SystemExit(0)
holder = tempfile.mkdtemp(prefix="tasachii-tools-")
dest = os.path.join(holder, "plugin")
try:
    for raw in listed.split(b"\0"):
        rel = raw.decode("utf-8", "surrogateescape")
        src = os.path.join(source, rel)
        if not rel or os.path.islink(src) or not os.path.isfile(src):
            continue
        out = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        shutil.copy2(src, out)
except BaseException:
    shutil.rmtree(holder, ignore_errors=True)
    raise
print(dest)
' "$SOURCE"
}

# The version this checkout declares in a manifest file, or nothing when the file is not there.
manifest_version() {
  python3 -c '
import json
import sys

try:
    with open(sys.argv[1], encoding="utf-8") as stream:
        version = json.load(stream).get("version")
except (OSError, ValueError):
    version = None
print(version if isinstance(version, str) else "")
' "$2"
}

install_into_antigravity() {
  local raw status installed installed_names singles name version target subpath manifest url staged

  if raw="$(agy plugin list --json)"; then
    :
  else
    status=$?
    return "$status"
  fi
  # One "name version" line per installed plugin.
  installed="$(printf '%s' "$raw" | python3 -c '
import json
import sys

rows = json.load(sys.stdin)
if not isinstance(rows, list):
    raise SystemExit("unexpected agy plugin list JSON schema")
for row in rows:
    name = row.get("name") if isinstance(row, dict) else None
    if isinstance(name, str):
        print(name, row.get("version") or "")
')"
  installed_names="$(printf '%s\n' "$installed" | sed 's/ .*//')"
  if singles="$(installed_singles "$installed_names" "")"; then
    echo "· agy: skipped — single plugins are already installed ($singles)."
    echo "  Uninstall them and run this again to switch to $bundle_name; both together load each skill twice."
    return 0
  fi

  while IFS= read -r name; do
    [ -n "$name" ] || continue
    if plugin_is_bundle "$name"; then
      subpath="" manifest="$REPO_ROOT/plugin.json" url="https://github.com/$SOURCE"
    else
      subpath="/plugins/$name" manifest="$REPO_ROOT/plugins/$name/.claude-plugin/plugin.json"
      url="https://github.com/$SOURCE/tree/main/plugins/$name"
    fi
    if antigravity_source_is_local; then
      # A checkout may hold unreleased edits under an unchanged version, so always reinstall;
      # Antigravity swaps the new copy in whole.
      target="$SOURCE$subpath"
      if plugin_is_bundle "$name"; then
        staged="$(stage_checkout)"
        if [ -n "$staged" ]; then
          STAGED="$(dirname "$staged")"
          target="$staged"
        else
          echo "· agy: $SOURCE is not a Git checkout — installing the folder as it is"
        fi
      fi
    else
      version="$(manifest_version "$name" "$manifest")"
      if [ -n "$version" ] && contains_line "$name $version" "$installed"; then
        echo "= agy: $name $version is already installed"
        continue
      fi
      target="$url"
    fi
    echo "→ agy: installing $name"
    agy plugin install "$target"
  done <<EOF
$plugin_names
EOF
}

case "$TOOL" in
  claude)
    require_binary claude
    install_into claude install
    ;;
  codex)
    require_binary codex
    install_into codex add
    ;;
  antigravity)
    require_binary agy
    check_antigravity_source
    install_into_antigravity
    ;;
  both)
    # Preflight both before changing either host, so a missing binary cannot leave a half-install.
    require_binary claude
    require_binary codex
    install_into claude install
    install_into codex add
    ;;
  all)
    # Every binary and the Antigravity source are checked before the first host changes.
    require_binary claude
    require_binary codex
    require_binary agy
    check_antigravity_source
    install_into claude install
    install_into codex add
    install_into_antigravity
    ;;
  auto)
    found=0
    if command -v claude >/dev/null 2>&1; then
      install_into claude install
      found=1
    fi
    if command -v codex >/dev/null 2>&1; then
      install_into codex add
      found=1
    fi
    if command -v agy >/dev/null 2>&1; then
      if antigravity_source_ok; then
        install_into_antigravity
      else
        echo "· agy: skipped — Antigravity needs --source owner/repo or a complete checkout (got: $SOURCE)"
      fi
      found=1
    fi
    if [ "$found" -eq 0 ]; then
      echo "error: none of 'claude', 'codex', or 'agy' was found on PATH" >&2
      exit 1
    fi
    ;;
esac

echo "Done. Restart Claude Code or Codex once so the skills load; Antigravity picks them up on its next turn."
