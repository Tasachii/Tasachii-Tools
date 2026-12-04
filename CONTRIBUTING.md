# Contributing

A small, personal marketplace — changes land as focused commits, each with a matching
`CHANGELOG.md` entry and green CI. There is no heavy process; the guard scripts do the enforcing.

## Release checklist

When a plugin's content changes, bump its version and keep these places in step — CI fails
otherwise:

| Step | Where |
| --- | --- |
| Bump the plugin version | `plugins/<name>/.claude-plugin/plugin.json` (`version`, semver) |
| Match the README table | the plugin's row in the `## Plugins` table of `README.md` |
| Regenerate host manifests | `python3 scripts/sync-manifests.py` (writes `plugin.json`, `.codex-plugin/plugin.json`, the Codex catalog) |
| Bump the repo release | `metadata.version` in `.claude-plugin/marketplace.json` (once per published release) |
| Record it | a new dated section in `CHANGELOG.md` (Keep a Changelog + SemVer) |

Plugin versions and the marketplace version move independently — a plugin patch does not force a
marketplace minor. The marketplace version bumps once per published release (a new plugin, or a
notable change).

## Tests

Every guard lives in `scripts/` as a stdlib-Python `check(root)`; the [Testing](README.md#testing)
section of the README lists what each one catches. Two commands run everything:

```bash
python3 scripts/check-all.py           # every guard, one PASS/FAIL summary
python3 -m unittest discover -s tests  # inject each fault class, assert the guard catches it
```

`tests/test_guards.py` is the self-test — for each fault class (version drift, a missing SKILL
reference, a cwd-relative script path, a broken link or anchor, a trigger collision, a schema
violation, a `${CLAUDE_PLUGIN_ROOT}` reference with no fallback, an edited host block, a body or
description past a host's limit) it injects that fault into a throwaway copy and asserts the guard
fails. `tests/test_portable.py` does the same for the manifest generator and `tests/test_install.py`
for the installer. Add a guard? Add its fault-injection case, or it doesn't count.

## Cross-tool portability

Every skill must run on Claude Code, Antigravity, Codex, and Grok from the same `SKILL.md`. A skill
breaks on another host only when it assumes something one host provides. Four rules keep them
portable; [Platform compatibility](docs/compatibility.md) records where each limit comes from.

| Rule | Guard | Severity |
| --- | --- | --- |
| A command that uses `${CLAUDE_PLUGIN_ROOT}` also says what to do when the variable is unset — resolve the script relative to the skill's own directory. Only Claude Code exports it. | `check-codex-compat.py` | error |
| Every skill carries the shared `## Host compatibility` block, unedited. Change the text in `check-hosts.py`, then run `python3 scripts/check-hosts.py --write`. | `check-hosts.py` | error |
| A `SKILL.md` body stays within 24,000 bytes (Antigravity loads no more) and a description within 700 bytes (hosts drop the longest descriptions from the skill list first). Move long material to `references/`. | `check-hosts.py` | error |
| No hard dependence on one host's tool. Naming a Claude-only tool (for example the `claude-in-chrome` MCP) is fine only as an optional path that degrades cleanly. | `check-codex-compat.py` | advisory |

## Before you push

Run the guards and the self-test locally; every one must exit `0`:

```bash
python3 scripts/check-all.py           # every guard
python3 -m unittest discover -s tests  # the guards' own fault-injection self-test
ruff check scripts/ tests/             # lint the Python
```

For a plugin or marketplace manifest change, also validate with each host CLI you have installed:

```bash
claude plugin validate .
claude plugin validate plugins/<name>
agy plugin validate --strict plugins/<name>
```

## House style

Calm, precise, fact-only prose; tables over walls of text; English with native UI strings kept
verbatim. The `## Versioning` section of the [README](README.md) and the `craft-readme` skill
carry the full voice.
