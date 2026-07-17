# Contributing

A small, personal marketplace — changes land as focused commits, each with a matching
`CHANGELOG.md` entry and green CI. There is no heavy process; the guard scripts do the enforcing.

## Release checklist

When a plugin's content changes, bump its version and keep the four places in step — CI fails
otherwise:

| Step | Where |
| --- | --- |
| Bump the plugin version | `plugins/<name>/.claude-plugin/plugin.json` (`version`, semver) |
| Match the README table | the plugin's row in the `## Plugins` table of `README.md` |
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
violation, a Codex-incompatible `${CLAUDE_PLUGIN_ROOT}` reference) it injects that fault into a
throwaway copy and asserts the guard fails. Add a guard? Add its fault-injection case in the same
file, or it doesn't count.

## Cross-tool portability (Claude Code **and** Codex)

Every skill must run on both hosts. The marketplace installs unchanged into Codex
(`codex plugin marketplace add …` copies the same `SKILL.md` files verbatim), so a skill only
breaks on Codex when its body assumes something Claude Code provides and Codex does not. Two rules
keep them portable, enforced by `check-codex-compat.py`:

- **`${CLAUDE_PLUGIN_ROOT}` needs a fallback.** Claude Code exports it when running a plugin skill;
  Codex does not. Any SKILL.md that runs a shipped script through `${CLAUDE_PLUGIN_ROOT}/…` must
  also say what to do when it is unset — resolve the script relative to the skill's own directory.
  This is a hard error.
- **No hard dependence on a Claude-only tool.** Naming a Claude-only host tool (e.g. the
  `claude-in-chrome` MCP) is fine only as an optional, gracefully-degrading path; the guard raises
  a non-fatal advisory so it gets a human check. Generic tools available to both hosts (e.g.
  `chrome-devtools`) are fine.

## Before you push

Run the guards and the self-test locally; every one must exit `0`:

```bash
python3 scripts/check-all.py           # every guard
python3 -m unittest discover -s tests  # the guards' own fault-injection self-test
ruff check scripts/ tests/             # lint the Python
```

For a plugin or marketplace manifest change, also validate with the CLI when it is available:

```bash
claude plugin validate .
claude plugin validate plugins/<name>
```

## House style

Calm, precise, fact-only prose; tables over walls of text; English with native UI strings kept
verbatim. The `## Versioning` section of the [README](README.md) and the `craft-readme` skill
carry the full voice.
