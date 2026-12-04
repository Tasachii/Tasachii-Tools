# Changelog

All notable changes to Tasachii-Tools are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
[Semantic Versioning](https://semver.org/spec/v2.0.0.html). Dates are UTC.

## 0.15.1 — 2026-12-04

### Fixed
- `scripts/install.sh` installed the `tasachii-tools` bundle beside single plugins that were
  already there, loading every skill twice. A host that has any single plugin is now left as it
  is and told to uninstall them first. **Upgrading from 0.14:** uninstall the `craft-*` plugins,
  then install `tasachii-tools`.
- `sync-manifests.py --check` missed two states: root bundle manifests left behind after the
  bundle entry was removed, and a catalog with repeated plugin names or a second bundle. Both
  fail now, and a sync no longer overwrites a second bundle entry.
- `check-hosts.py --write` was not stable on a body with no title that starts with text or a code
  fence: the check failed straight after a write. The 0.15.0 note claimed that case was covered.
- A local Antigravity install removes its staged copy when copying fails, and says so when the
  source is not a Git checkout.
- A catalog entry with an unreadable source is reported as a guard failure, not a traceback.

### Changed
- `docs/compatibility.md` no longer suggests installing a checkout into Antigravity by path.
- Marketplace `metadata.version` → 0.15.1 (the bundle follows it). No single plugin changed.

## 0.15.0 — 2026-12-04

### Added
- **`tasachii-tools`, one plugin for everything.** A bundle entry in the catalog lists all 17
  skill folders, so each host installs the whole collection in one step:
  `/plugin install tasachii-tools@tasachii-tools` on Claude Code,
  `agy plugin install https://github.com/Tasachii/Tasachii-Tools` on Antigravity,
  `codex plugin add tasachii-tools@tasachii-tools` on Codex. No skill is copied; the nine single
  plugins still install on their own. Version 0.15.0, carried with the marketplace.
- `sync-manifests.py` writes the bundle's root `plugin.json` and `.codex-plugin/plugin.json` and
  keeps its skill list and version in the catalog; `--check` fails when a skill is missing from
  the bundle, when the bundle lags the marketplace version, or when two plugins ship a skill of
  the same name.
- `scripts/install.sh` installs the bundle alone when the catalog has one, instead of nine
  plugins. Antigravity gets the repository root; from a checkout that is a clean copy without
  `.git` or anything Git ignores.

### Fixed
- `check-hosts.py --write` could delete a list or indented code the author wrote directly under
  the host block, and could empty a fenced example that quoted the block. The block is now found
  by a scanner that ignores code fences (including nested and indented ones) and stops after the
  block's own bullets. `--write` is idempotent on a title with no newline, a fenced-only heading,
  and a block that ends the file.
- `check-codex-compat` rejected ordinary fallback wording ("is not defined", "is undefined",
  "hosts that do not export `CLAUDE_PLUGIN_ROOT`"). These are accepted, and the error message
  shows a sentence that passes.
- `scripts/install.sh`: a listing row without the expected key is now an error instead of being
  skipped; `owner/.`, `owner/..` and an owner ending in a hyphen are rejected as sources.
- README: "among the longest descriptions" matches the measurement; the `--source` flag no longer
  claims a branch for hosts where the CLI chooses it.

### Changed
- README install section is built around the bundle: one or two commands per host, with the
  single plugins and the checkout installer after it.
- Marketplace `metadata.version` → 0.15.0. No single plugin's version changed.

## 0.14.1 — 2026-12-04

### Fixed
- `check-hosts.py --write` could leave a file wrong: a hand-wrapped bullet kept its second line, a
  heading with trailing spaces gained a second block, duplicates were never collapsed, and a body
  with no title could receive the block inside a code fence. It now rebuilds exactly one block
  under the title and changes nothing else. The guard also reads a description the way YAML does
  (quoted, block, and plain forms), measures raw bytes, and rejects CRLF files.
- `scripts/install.sh` accepted Antigravity sources that built broken URLs (`owner/repo.git`,
  `owner/repo#dev`, `owner/*`) and treated any existing folder as a checkout. A source is now a
  path holding every catalogued plugin folder, or exactly `owner/repo`; `--tool all` checks it
  before any host changes.
- `check-codex-compat` took an unrelated "missing" or "unavailable" near `${CLAUDE_PLUGIN_ROOT}`
  for a fallback. It now requires a sentence saying the variable is unset, and scans
  `references/*.md` as well.
- `craft-readme` 0.4.2: "start at once, without asking" again applies only to the three
  fix-readme phrases, not to a bare `readme` or `README.md` mention.
- `craft-teach` 0.1.2: three instructions dropped in the 0.14.0 split are back — convert relative
  dates to absolute, have a background worker send its full report as a message, and the note
  that the self-test proves the runtime.
- Dead OpenAI documentation links in `docs/`, and ML wording left over from the removed plugin.
- Generated Codex short descriptions no longer end mid-word.

### Changed
- README: one install section per host — Claude Code, Antigravity, Codex, Grok, ChatGPT — in place
  of the quick start and the hosts table. Codex is re-checked on CLI 0.172.0.
- `sync-manifests.py` rejects plugin names with dots, non-string fields, and reports a bad source
  manifest as a guard failure instead of a traceback. Each rule has a test.
- The `check-hosts` tests now fail when a size is measured in characters, when `--write` drops
  content, and when the block is duplicated or misplaced.
- Plugin patch versions: `craft-readme` 0.4.2, `craft-teach` 0.1.2. Marketplace `metadata.version`
  → 0.14.1.

## 0.14.0 — 2026-12-04

### Added
- **Antigravity support.** Each plugin ships a root `plugin.json`, a complete Agent Plugins 1.0.0
  manifest (author, homepage, repository, license, keywords) that Antigravity loads as a native
  plugin. `scripts/install.sh` gains `--tool antigravity` and `--tool all`, driving the `agy` CLI
  one plugin folder at a time — from a checkout or from the GitHub folder URL.
- **Grok notes.** `docs/compatibility.md` records how xAI documents Grok reading Claude Code
  marketplaces and skills, marked as not run here.
- `check-hosts.py` guard: every skill carries the same `## Host compatibility` block (`--write`
  restores it), a `SKILL.md` body stays within the 24,000 bytes Antigravity loads, and a
  description within 700 bytes. Fault-injection tests cover each rule.
- Native Codex catalog and per-plugin Codex manifests, generated with the portable manifests by
  `scripts/sync-manifests.py` from the source Claude metadata. `--check` also rejects a source
  manifest with a missing field and a generated manifest left behind by a removed plugin.
- Self-contained ChatGPT guide exporter with bundled companion references/scripts and explicit
  capability limits; platform setup guides and export/installer regression tests.

### Removed
- **Plugins `craft-ml` and `craft-uni`.** The catalog is trimmed to nine plugins. Their last
  versions (both 0.1.0) remain in the Git history before this release. The installer does not
  uninstall them; remove an installed copy with the host's own plugin command.

### Fixed
- `craft-teach` lost two thirds of its instructions on Antigravity: the body was 60 KB against a
  24,000-byte load limit. The seven phases stay in `SKILL.md` (body now under 20 KB) and the
  appendices move to eight files under `references/`, each named in the phase that needs it. The
  bare `teach me` trigger is dropped so it no longer overlaps `sensei`.
- `check-codex-compat` accepted any `${CLAUDE_PLUGIN_ROOT}` command once the shared host block
  mentioned "relative to this skill". Generic wording no longer counts as a fallback.
- Version fault-injection tests hard-coded plugin versions and failed after every bump; they now
  read the current versions from the manifests.
- Manifest CI failure: executable bits for shebang Python scripts and explicit subprocess exit-code
  handling. Repository Ruff configuration keeps these checks consistent locally and in CI.
- Installer errors are no longer reported as successful repeats; validate arguments and requested
  hosts, and skip only entries confirmed by the CLI's JSON listings.
- Host-specific tool assumptions and unsupported local-only/privacy claims in skills and docs.

### Changed
- Shared host guidance in every skill now names all four agent hosts: available tools only, honest
  unexecuted checks, ordinary question fallback, and disclosed self-review when independent
  subagents are unavailable.
- README rewritten around nine plugins and five hosts: Claude Code and Antigravity quick starts, one
  request table for all 17 skills, and per-plugin essays removed.
- Plugin patch versions: `craft-readme` 0.4.1, `craft-caffe` 0.2.1, `craft-qa` 0.1.2, `craft-slides` 0.1.4, `craft-html` 0.1.1, `craft-mind` 0.1.1, `craft-data` 0.1.1, `craft-stack` 0.1.1, `craft-teach` 0.1.1.
- Marketplace `metadata.version` → 0.14.0. ChatGPT guide upload remains distinct from plugin installation.

## 0.13.0 — 2026-09-12

### Added
- **New plugin `craft-teach` 0.1.0.** Builds a deep, interactive, single-file HTML course that
  takes a total beginner from zero to job-ready in any skill — coding, SQL, chess, a craft. A
  locked contract comes first, then seven phases: skill-tree research ordered by true
  prerequisite, an offline HTML vessel with runnable sandboxes and a persistent chapter sidebar,
  chapters authored to a strict component template, count-asserted assembly behind a validation
  gate that executes every sandbox, an independent four-lens review (learner · teacher ·
  adversary · hiring lead), gap-closing, and ship-to-disk with the build scripts kept alongside.
  Fifteen appendices carry the hard-won build notes: the two house templates (Relational and
  Console-Steel), the escaping and multi-byte size traps, the seam defects that only appear once
  independent modules are concatenated, renumbering and label-sync, offline sandbox runtimes, and
  orchestrating a parallel multi-agent build.

### Changed
- Marketplace `metadata.version` → 0.13.0. New plugin: `craft-teach` 0.1.0. All existing plugin
  versions are unchanged (`craft-readme` 0.4.0, `craft-caffe` 0.2.0, `craft-qa` 0.1.1,
  `craft-slides` 0.1.3, `craft-html` 0.1.0, `craft-mind` 0.1.0, `craft-data` 0.1.0,
  `craft-ml` 0.1.0, `craft-stack` 0.1.0, `craft-uni` 0.1.0).

## 0.12.1 — 2026-07-18

### Added
- `check-shell.py` guard: shellchecks `scripts/*.sh` at full severity and every plugin
  SKILL.md ```bash fence at warning severity (documentation placeholders like `<name>`
  are neutralized first), wired into `check-all.py` with fault-injection self-tests.
- CI now validates the marketplace manifest with the Claude CLI
  (`claude plugin validate .`) on every run.

## 0.12.0 — 2026-07-13

### Added
- **New plugin `craft-html` 0.1.0.** Builds a single self-contained, responsive HTML page — a
  landing page, one-pager, personal site, or docs page — that designs itself around the topic and
  is grounded in the user's real content (never invented). Fluid from phone to desktop with a
  `prefers-color-scheme` dark theme, first-class Thai/English typography, and a semantic,
  accessible skeleton. The page sibling of `craft-slides`: one `.html`, no build step. Ships
  `references/` (base.css, design-system, page-architecture, thai-bilingual, verifying) and a
  Playwright `page-check.mjs` that loads the page at 390/768/1440 px and reports horizontal
  overflow, off-canvas elements, or console errors.
- **Cross-tool portability guard.** `check-codex-compat.py` keeps every skill runnable on Codex as
  well as Claude Code: it fails the build when a SKILL.md invokes a shipped script through
  `${CLAUDE_PLUGIN_ROOT}` (which Codex does not export) without a fallback that resolves the script
  relative to the skill's own directory, and raises an advisory for hard-coded Claude-only tool
  tokens. Added to `check-all.py`, the CI run, and the `tests/` fault-injection suite.
- **One-command installer.** `scripts/install.sh` registers the marketplace and installs every
  plugin into Claude Code, Codex, or both — enumerating plugins from the checkout so it never
  drifts from the catalog, and skipping anything already installed. A README "Using with Codex"
  section and CONTRIBUTING portability rule document the contract.
- **craft-html browser fixtures.** A clean responsive page and a horizontal-overflow page exercise
  the real checker in headless Chromium via `npm run test:page-check`; the generated page stays a
  single zero-dependency file.

### Changed
- Marketplace `metadata.version` → 0.12.0. New plugin: `craft-html` 0.1.0. All existing plugin
  versions are unchanged (`craft-readme` 0.4.0, `craft-caffe` 0.2.0, `craft-qa` 0.1.1,
  `craft-slides` 0.1.3, `craft-mind` 0.1.0, `craft-data` 0.1.0, `craft-ml` 0.1.0,
  `craft-stack` 0.1.0, `craft-uni` 0.1.0).

## 0.11.1 — 2026-07-11

### Added
- **Executable craft-slides browser fixtures.** Clean, horizontal-overflow, edge-clipped,
  meaningful-card-overlap, intentional-decorative-overlap, and zero-slide decks now exercise the
  real checker in headless Chromium. CI installs a pinned Playwright development dependency and
  runs the fixture suite; generated decks remain single-file and zero-dependency.

### Changed
- Marketplace `metadata.version` → 0.11.1. Plugin bump: `craft-slides` 0.1.2 → 0.1.3;
  `craft-readme` 0.4.0, `craft-caffe` 0.2.0, `craft-qa` 0.1.1, `craft-mind` 0.1.0,
  `craft-data` 0.1.0, `craft-ml` 0.1.0, `craft-stack` 0.1.0, and `craft-uni` 0.1.0 are unchanged.

### Fixed
- **craft-slides overlap verification.** The screenshot checker now compares visible, meaningful
  painted/layout boxes and semantic or positioned text boxes, reports intersection pairs, rejects
  missing/zero-slide decks, and provides explicit `data-overlap-allow` / `data-overlap-ignore`
  annotations for intentional composition.
  Structural containment and named decorative classes are excluded to reduce false positives.
- **craft-slides Playwright resolution.** The checker can load Playwright from the plugin, deck
  directory, current consumer checkout, or `CRAFT_SLIDES_PLAYWRIGHT_ROOT` in CI. The verification
  reference now uses the absolute plugin-root command and documents dependency setup without adding
  a runtime dependency to generated decks. (`craft-slides` 0.1.3)
- **Release guard false-negatives.** CHANGELOG validation now associates each plugin name with its
  own nearby version instead of accepting the same number anywhere in the file. Fault tests cover
  both cross-plugin collisions and multiple plugins on one line.
- **Marketplace install-guide drift.** The install guide now lists all nine plugins, and the version
  guard requires its install commands and plugin table to match the marketplace name set.
- **craft-readme template comment.** Replaced an invalid nested HTML comment token so template
  instructions remain hidden when rendered. (`craft-readme` 0.4.0)

## 0.11.0 — 2026-07-08

### Added
- **Four role-specific plugins, 14 skills** — the marketplace's first coverage of domain work
  beyond general tools. All Thai-first with bilingual triggers; artifacts persist under
  `~/Documents` or the target repo.
  - **`craft-data` 0.1.0** — `pipeline-review` (eight-lens DAG/model audit, silent-failure
    first), `sql-surgeon` (EXPLAIN-plan-driven query tuning with before/after proof),
    `data-contract` (four-layer contract + generated dbt/GE/pydantic tests), `de-interview`
    (scored mock interviews with weak-spot tracking in `~/Documents/interview-prep/`).
  - **`craft-ml` 0.1.0** — `ml-baseline` (metric → leak-free split → dumbest baseline → one
    eval harness, enforced in order), `leak-check` (seven-leak audit with a trust verdict on
    the reported metric), `experiment-log` (hypothesis-first `EXPERIMENTS.md` ledger in-repo).
  - **`craft-stack` 0.1.0** — `feature-spec` (one-page spec before code, read from the real
    codebase), `api-design` (endpoint design/review against the repo's own conventions),
    `db-schema` (schema from query patterns + expand-contract migrations).
  - **`craft-uni` 0.1.0** — `cram` (cheat-sheet + active-recall bank + backward schedule),
    `assignment-plan` (rubric-anchored task breakdown, flags what to ask the instructor),
    `term-map` (whole-term collision-aware timeline), `prof-email` (register-correct Thai/EN
    email; never invents the reason). Coaches and checks — does not do graded work.

## 0.10.0 — 2026-07-07

### Added
- **`craft-mind` 0.1.0** — four thinking-partner skills, the marketplace's first non-build
  plugin. Skill bodies are Thai-first with bilingual triggers; artifacts persist under
  `~/Documents` (decision journals, roadmaps, tutoring progress) so they outlive the session:
  - `grill-me` — stress-tests a plan: steelman first, six attack lenses (assumptions, numbers,
    premortem, second-order effects, opportunity cost, bias), then severity-ranked weaknesses,
    kill criteria, and the cheapest test of the riskiest assumption.
  - `decide` — weighted decision matrix with a forced third option, per-cell reasoning, a
    sensitivity check, one-way/two-way-door framing, and a decision journal under
    `~/Documents/decisions/` for later calibration.
  - `roadmap` — breaks a big goal into a week-by-week plan designed backwards from a
    demo-able end state: hands-on missions, a Definition of Done per week, riskiest-first
    ordering, a 20% buffer, saved with checkboxes to `~/Documents/roadmaps/`.
  - `sensei` — example-first tutoring in chat (real problem → runnable example → theory →
    mission), closed by a Feynman check and a quiz; progress persists to `~/Documents/sensei/`
    for spaced repetition.

## 0.9.0 — 2026-07-05

### Added
- **A real fault-injection test suite** (`tests/test_guards.py`, stdlib `unittest`). It proves every
  guard fails when it should: for each class of drift it copies the repo, injects that one fault, and
  asserts the guard catches it — plus a green-baseline check on the untouched repo. Replaces the
  two-fault `scripts/test_checks.py`.
- **Four new guards**, each a `check(root)` in the existing `scripts/` idiom:
  - `check-schema.py` — explicit schema for `marketplace.json`, every `plugin.json`, and each
    SKILL frontmatter (field types, name-matches-directory, description length, trigger presence).
  - `check-references.py` — every `references/…`, `scripts/…`, `assets/…`, and `${CLAUDE_PLUGIN_ROOT}/…`
    path a SKILL.md points at must exist, and a runnable script in a `bash` block must use an absolute
    `${CLAUDE_PLUGIN_ROOT}` path — the check that would have caught the 0.8.1 self-check-path bug.
  - `check-links.py` — offline relative-link and heading-anchor checker over all Markdown, a local
    companion to the lychee CI job.
  - `check-triggers.py` — cross-skill trigger-collision errors plus broad bare-word advisories.
- `check-versions.py` grew CHANGELOG/README-consistency invariants: newest CHANGELOG entry equals the
  marketplace version (catches a bump with no entry, or an entry with no bump), headers are semver and
  strictly descending with real dates, the README ``currently `X` `` mention matches, the plugin-name
  sets agree, and every plugin's current version is recorded in the CHANGELOG.
- `scripts/check-all.py` — one-command local runner for all guards.
- CONTRIBUTING gained a test-matrix table and the one-command way to run everything.

### Changed
- Marketplace `metadata.version` → 0.9.0 — a notable infra release (new test subsystem + guards + CI
  hardening). Plugin bump: `craft-slides` 0.1.1 → 0.1.2; `craft-qa` (0.1.1), `craft-readme` (0.4.0),
  and `craft-caffe` (0.2.0) are unchanged.
- CI: `manifest-check` now runs `check-all.py` and the fault-injection suite; both workflows gained a
  `timeout-minutes` cap and a `concurrency` group with `cancel-in-progress` so a stale run is
  superseded instead of piling up.

### Fixed
- `craft-slides` self-check (`screenshot-check.mjs`) validates its argument and lazily imports
  Playwright, so `node screenshot-check.mjs` prints usage (exit 2) even when Playwright is absent
  (exit 3 with an install hint) instead of crashing on the import. (`craft-slides` 0.1.2)

## 0.8.1 — 2026-07-05

### Changed
- Marketplace `metadata.version` → 0.8.1 — a maintenance release: two plugin fixes plus repo
  hygiene. Plugin bumps: `craft-slides` 0.1.0 → 0.1.1, `craft-qa` 0.1.0 → 0.1.1; the others are
  unchanged (`craft-readme` 0.4.0, `craft-caffe` 0.2.0).

### Added
- **craft-qa now declares its optional dependency.** The SKILL's web-app step and the README's
  craft-qa section state that browser QA needs the **chrome-devtools MCP** configured (the plugin's
  only external dependency) and that it degrades gracefully without it — the codebase checks still
  run and it scores the rest. (`craft-qa` 0.1.1)
- `CONTRIBUTING.md` — a short release checklist encoding the version-bump discipline the guard
  scripts already enforce.
- `.gitignore`: ignore `.ruff_cache/` (ruff's lint cache) explicitly, alongside `__pycache__/`.

### Fixed
- **craft-slides visual self-check path.** Phase 4 instructed `node scripts/screenshot-check.mjs`,
  a path that resolves only from the skill's own directory — not the deck's working folder where the
  command runs — so verification could fail with "Cannot find module". It now calls the checker by an
  absolute path (`${CLAUDE_PLUGIN_ROOT}/skills/craft-slides/scripts/screenshot-check.mjs`) with a
  skill-relative fallback, and the reference table notes its paths are skill-relative. (`craft-slides` 0.1.1)

## 0.8.0 — 2026-06-30

### Changed
- **Prefixed every plugin with `craft-`** for one consistent, easy-to-type namespace —
  `readme-craft` → `craft-readme`, `caffe` → `craft-caffe`, `qa` → `craft-qa`, `slide-craft` →
  `craft-slides`. Each rename moves the plugin dir, `plugin.json` name, marketplace entry, skill
  (dir + `SKILL.md` name), README sections, and internal reference strings. Install commands are now
  `/plugin install craft-readme@tasachii-tools` (and `craft-caffe` / `craft-qa` / `craft-slides`);
  the skills are invoked as `/craft-readme`, `/craft-caffe`, `/craft-qa`, `/craft-slides`. Every
  friendly trigger is kept — `tsc` / `/fix readme` / `FRM`, `/caffe` / "keep awake", `/qa` / "rate
  this", `/slides` / "make a deck", and all Thai phrases — so existing phrasing still works.
- Marketplace `metadata.version` → 0.8.0 (a notable catalog change: all four plugins renamed).
  Plugin versions are unaffected — `craft-readme` 0.4.0, `craft-caffe` 0.2.0, `craft-qa` 0.1.0,
  `craft-slides` 0.1.0.
- `scripts/`: all file reads/writes now use `with open(...)` context managers (no dangling handles).

### Added
- CI: a `ruff check scripts/` step in `manifest-check`, so the guard scripts are linted on every
  push/PR instead of relying on a local run.

### Fixed
- The install guide (`.claude-plugin/README.md`) was missing the slides plugin entirely — it listed
  only three plugins. It now lists all four (`craft-readme` / `craft-caffe` / `craft-qa` /
  `craft-slides`) in the install block, trigger line, and table.

## 0.7.0 — 2026-06-30

### Added
- `slide-craft`: a new plugin that builds a single self-contained HTML slide deck which
  designs itself around the topic. It grounds every slide in the user's real content (a repo,
  URL, or file) and never invents a number, feature, or name — it asks or leaves a visible
  `[[TODO]]`; treats Thai/English as first-class (font pairing, mixed-script spacing, TH/EN
  layouts); verifies its own output by screenshotting every slide at 1920×1080 and fixing
  overflow before delivery; writes present-ready slides (an explanatory line plus a hidden
  speaker note, not bare headlines); and runs auto by default (no interview unless asked). A
  presenter/brand name is treated as content — asked for, never defaulted — so the deck ships
  nameless. Includes a fixed-stage `viewport-base.css`, curated anti-slop style presets, a
  Thai/bilingual typography guide, an HTML/JS architecture reference, and a Playwright
  `screenshot-check.mjs`. An independent rewrite of the approach in zarazhangrui's MIT
  `frontend-slides`; no files copied.

### Changed
- Marketplace `metadata.version` → 0.7.0 (the catalog grew: `slide-craft` added). Plugin
  versions are unaffected — `readme-craft` stays at 0.4.0, `caffe` at 0.2.0, `qa` at 0.1.0.

## 0.6.1 — 2026-06-30

### Added
- `scripts/check-plugins.py` + a CI step: structurally validates every `plugin.json` and each
  `SKILL.md`'s frontmatter, so a malformed plugin is caught in CI without needing the Claude CLI.
- `scripts/test_checks.py` + a CI step: self-tests both guards — they must pass on the real repo
  and must catch an injected version drift and a malformed plugin.
- `caffe`: an early macOS guard — on a non-Darwin host it bails with a clear message and points at
  the platform equivalent, instead of running a `caffeinate` that isn't there.
- README: a Contents table of contents.

### Changed
- `scripts/check-versions.py` now parses the README "## Plugins" table structurally (tolerant of
  layout / backtick changes) instead of substring-matching.
- Versioning doc clarified: `metadata.version` is the marketplace's **repo release** version
  (it bumps each release); plugins stay independently versioned. `caffe` → 0.2.0; marketplace → 0.6.1.

## 0.6.0 — 2026-06-30

### Added
- `qa`: a new plugin that smoke-tests and QAs a whole project, then scores it from four angles
  — CTO, tech lead, UX/UI designer, and QA tester, **each against an explicit five-point
  checklist** shown with ✓ / ⚠ / ✗ so the score is traceable — and returns a detailed, fixable
  weakness list (severity, `file:line`, why it matters, how to fix). It runs the project's own
  build / lint / test / validate, and for a web app drives a local browser via the
  chrome-devtools MCP (free, local). It never auto-fixes — it scores, then asks.

### Changed
- Marketplace `metadata.version` → 0.6.0 (the catalog grew: `qa` added). Plugin versions are
  unaffected — `readme-craft` stays at 0.4.0, `caffe` at 0.1.0.

## 0.5.0 — 2026-06-30

### Added
- `caffe`: a new plugin that keeps the Mac awake for long-running jobs — a thin wrapper over
  macOS `caffeinate -dimsu` with plain-language on / off / status. The keep-awake process is
  detached (`nohup`), so it survives closing the terminal or the Claude Code session, but not
  a reboot. macOS only.

### Changed
- Marketplace `metadata.version` → 0.5.0 (the catalog grew: `caffe` added). Plugin versions
  are unaffected — `readme-craft` stays at 0.4.0.

## 0.4.0 — 2026-06-30

### Added
- `readme-craft`: `/fix readme` (and `/fix-readme`, `fix readme`) as an explicit, immediate
  trigger. Typing it is treated as an unambiguous instruction to fix the current project's
  README — the skill begins the workflow right away instead of asking what the user means.
  Complements the existing `tsc` / `FRM` short aliases.
- CI: a `manifest-check` workflow (via `scripts/check-versions.py`) keeps every plugin's
  `plugin.json` version in lockstep with its row in the README Plugins table, and checks the
  marketplace version is valid semver — guarding the version drift this release would
  otherwise have shipped.

### Changed
- Versioning is now independent and documented: each plugin owns its version in `plugin.json`;
  the marketplace `metadata.version` tracks the catalog (the plugin set and repo structure),
  not a single plugin's release. CI no longer forces the two to match.

### Fixed
- README and the install guide were behind the manifests — the Plugins table showed `0.3.0`
  and both omitted the `/fix readme` / `tsc` / `FRM` shortcuts. They now match the shipped
  `0.4.0` and list every trigger.

## 0.3.0 — 2026-06-14

### Added
- `readme-craft`: a proactive screenshot-demo workflow. For a visual app (web/PWA/mobile/
  desktop) with no images on disk, the skill no longer drops the screenshots section — it
  names the specific views to capture, gives a `docs/images/` path and naming convention,
  offers a capture method, and scaffolds the two-column table behind a visible
  `<!-- TODO -->` until the files land. No broken image links; the never-invent rule still
  holds. This brings new READMEs in line with the TodoDesu / Pocketo screenshot demos.

## 0.2.0 — 2026-06-14

### Added
- `readme-craft`: `tsc` short trigger alias (Tasachii-Tools shorthand for "fix the
  readme"), alongside the existing `FRM`. Guarded so it triggers a README fix only as a
  bare request — never when `tsc` means the TypeScript compiler (`run tsc`, `tsc
  --noEmit`, `tsc -b`, `npx tsc`, a tsc error/flag/path).
- Marketplace README: a "See it in action" section — a Claude Code session transcript and
  a lead-paragraph before/after, the honest analog of a live demo for a skill.

### Changed
- CI link-check excludes the illustrative exemplar READMEs under
  `plugins/readme-craft/skills/readme-craft/references/`, whose relative links are part of
  the sample and intentionally do not resolve here.
- CI link-check now also runs when the workflow file itself changes, not only on `*.md`.

### Fixed
- Link-check no longer fails on the exemplars' sample links (broken on the first `*.md`
  push after CI was introduced).

## 0.1.0 — 2026-06-12

### Added
- Initial marketplace with the `readme-craft` plugin.
- `readme-craft` skill: an archetype-aware README writer (app · library · service · public
  OSS) that reads the real project, asks when a fact cannot be read, and leaves a visible
  `<!-- TODO -->` rather than guessing.
- Reference set: a full house-style guide, a fill-in template, four worked exemplars, and a
  copy-ready link-check GitHub Action.
- `FRM` short trigger alias.
- CI link-check workflow (lychee, on push/PR and weekly).
