#!/usr/bin/env bash
# Install every Tasachii-Tools plugin into Claude Code and/or Codex in one command.
#
# Both hosts read the same marketplace format, so the same plugins install into either:
#   Claude Code:  claude plugin marketplace add … ; claude plugin install <name>@tasachii-tools
#   Codex:        codex  plugin marketplace add … ; codex  plugin add     <name>@tasachii-tools
#
# Usage:
#   scripts/install.sh                 # auto-detect installed tools, install from GitHub
#   scripts/install.sh --tool codex    # only Codex   (or --tool claude, --tool both)
#   scripts/install.sh --local         # use this checkout as the marketplace source (dev)
#   scripts/install.sh --source owner/repo   # override the marketplace source
#
# Re-running is safe: a marketplace or plugin that is already present is skipped, not re-added.
set -euo pipefail

MARKETPLACE="tasachii-tools"
SOURCE="Tasachii/Tasachii-Tools"
TOOL="auto"

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

while [ $# -gt 0 ]; do
  case "$1" in
    --tool)   TOOL="${2:-}"; shift 2 ;;
    --source) SOURCE="${2:-}"; shift 2 ;;
    --local)  SOURCE="$REPO_ROOT"; shift ;;
    -h|--help) sed -n '2,20p' "${BASH_SOURCE[0]}"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done

# Plugin names come from the checkout, so this script never drifts from the catalog.
plugins() {
  local d
  for d in "$REPO_ROOT"/plugins/*/; do
    [ -d "$d" ] && basename "$d"
  done
}

# One host: `$1` = binary (claude|codex), `$2` = install subcommand (install|add).
install_into() {
  local bin="$1" verb="$2" name
  if ! command -v "$bin" >/dev/null 2>&1; then
    echo "· $bin not found on PATH — skipping"
    return 0
  fi
  echo "→ $bin: adding marketplace ($SOURCE)"
  "$bin" plugin marketplace add "$SOURCE" 2>/dev/null || echo "  (marketplace already added)"
  for name in $(plugins); do
    echo "→ $bin: installing $name@$MARKETPLACE"
    "$bin" plugin "$verb" "$name@$MARKETPLACE" 2>/dev/null || echo "  ($name already installed)"
  done
}

did_any=0
case "$TOOL" in
  claude) install_into claude install; did_any=1 ;;
  codex)  install_into codex  add;     did_any=1 ;;
  both)   install_into claude install; install_into codex add; did_any=1 ;;
  auto)
    if command -v claude >/dev/null 2>&1; then install_into claude install; did_any=1; fi
    if command -v codex  >/dev/null 2>&1; then install_into codex  add;     did_any=1; fi
    ;;
  *) echo "unknown --tool: $TOOL (use claude|codex|both)" >&2; exit 2 ;;
esac

if [ "$did_any" -eq 0 ]; then
  echo "Neither 'claude' nor 'codex' was found on PATH. Install one, or pass --tool explicitly." >&2
  exit 1
fi

echo "Done. Restart the tool once so the skills load."
