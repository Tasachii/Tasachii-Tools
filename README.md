# Tasachii-Tools（タサチー・ツールズ）

Nine plugins of reusable agent skills — READMEs, QA, HTML decks and pages, thinking partners,
data engineering, full-stack design, and course building. Each plugin keeps one `skills/` tree
that **Claude Code** and **Antigravity** load as it is; the same tree installs into Codex, is
readable by Grok according to xAI's documentation, and exports to ChatGPT as an attachable guide.
The repository adds no hosted service or telemetry. Model processing and connected tools follow
the host provider's permissions and data policies.

**Repo** — https://github.com/Tasachii/Tasachii-Tools · **Owner** — Phasathat Jaruchitsophon

## Contents

- [Install](#install)
- [Plugins](#plugins)
- [What to ask](#what-to-ask)
- [Repository layout](#repository-layout) · [Design decisions](#design-decisions)
- [Testing](#testing) · [Versioning](#versioning)
- [Contributing](#contributing) · [License](#license)

## Install

One short section per host. Every host reads the same skills.

### Claude Code

```text
/plugin marketplace add Tasachii/Tasachii-Tools
```

Then choose plugins in the `/plugin` menu, or run `/plugin install craft-readme@tasachii-tools`.
Call a skill as `/craft-readme:craft-readme` or `/craft-mind:decide`.

### Antigravity

```bash
agy plugin install https://github.com/Tasachii/Tasachii-Tools/tree/main/plugins/craft-readme
```

One command per plugin — change the folder name at the end. Start a new conversation, then ask
for the skill by name: **"Use craft-readme to update my README."**

### Codex

```bash
codex plugin marketplace add Tasachii/Tasachii-Tools
codex plugin add craft-readme@tasachii-tools
```

Start a new session and pick the skill with `$`.

### Grok

```bash
grok plugin marketplace add Tasachii/Tasachii-Tools
grok plugin install craft-readme
```

These two commands were not run here: the `grok` CLI was not installed. They follow xAI's
documentation, which says Grok reads Claude Code marketplaces and skills with no extra setup.
`grok inspect` lists what a session loaded.

### ChatGPT

```bash
git clone https://github.com/Tasachii/Tasachii-Tools.git
cd Tasachii-Tools
python3 scripts/export-chatgpt.py --skill craft-readme
```

Attach `dist/chatgpt/craft-readme.md` to a conversation and say **"Use the attached craft-readme
guide."** A guide holds the skill and its references as text; attaching it does not install tools
or register commands. See [ChatGPT setup](docs/chatgpt.md).

### Every plugin at once

```bash
git clone https://github.com/Tasachii/Tasachii-Tools.git
cd Tasachii-Tools
bash scripts/install.sh
```

`scripts/install.sh` installs every plugin in the catalog into each CLI it finds. It needs Bash
and `python3`, skips only entries a CLI's own JSON listing confirms, and exits non-zero on a real
error.

| Flag | Effect |
| --- | --- |
| `--tool auto` | Default. Every CLI found on `PATH`: `claude`, `codex`, `agy`. |
| `--tool claude` · `codex` · `antigravity` | One host. The CLI must be installed. |
| `--tool both` · `all` | Claude Code and Codex; `all` adds Antigravity. Every CLI is checked before any host changes. |
| `--local` | Install from this checkout — use it for unpublished changes. |
| `--source owner/repo` | Install from another GitHub repository, from its `main` branch. |

Antigravity has no command for adding a third-party marketplace, so the installer passes it one
plugin folder at a time. From a checkout it always reinstalls; from GitHub it skips a plugin
already installed at the checkout's version.

Checked on 2026-12-04: Claude Code 2.1.336, Antigravity (`agy` 1.5.24), and Codex CLI 0.172.0 each
installed plugins from this catalog. Grok was not run.
[Platform compatibility](docs/compatibility.md) records each host's manifest, limits, and sources;
the Claude Code [install guide](.claude-plugin/README.md) lists every install command.

## Plugins

| Plugin | Version | Skills | What it does |
| --- | --- | --- | --- |
| `craft-readme` | 0.4.2 | `craft-readme` | Writes and rewrites project READMEs in a fact-only house style. Reads the real code or asks — never invents facts. |
| `craft-caffe` | 0.2.1 | `craft-caffe` | Keeps the Mac awake for long jobs — a thin `caffeinate` wrapper with on / off / status. macOS only. |
| `craft-qa` | 0.1.2 | `craft-qa` | Smoke-tests a project, scores it from four angles (CTO · tech lead · UX/UI · QA), and lists every fixable flaw. Asks before fixing. |
| `craft-slides` | 0.1.4 | `craft-slides` | Builds a self-contained HTML slide deck from real content — Thai/English aware, with presenter notes and a 1920×1080 overflow and overlap self-check. |
| `craft-html` | 0.1.1 | `craft-html` | Builds a self-contained, responsive HTML page (landing page, one-pager, docs) — dark mode, Thai/English aware, self-checked for horizontal overflow at phone, tablet, and desktop widths. |
| `craft-mind` | 0.1.1 | `grill-me` · `decide` · `roadmap` · `sensei` | Thinking partners: stress-test a plan, run a weighted decision matrix, break a goal into a week-by-week plan, tutor a topic example-first. Thai-first skill bodies. |
| `craft-data` | 0.1.1 | `pipeline-review` · `sql-surgeon` · `data-contract` · `de-interview` | Data engineering: audit pipelines for silent failures, tune SQL from real `EXPLAIN` plans, draft enforceable data contracts, run scored mock interviews. Thai-first skill bodies. |
| `craft-stack` | 0.1.1 | `feature-spec` · `api-design` · `db-schema` | Full-stack design: a one-page feature spec before code, consistent endpoints, schemas with safe migrations. Thai-first skill bodies. |
| `craft-teach` | 0.1.2 | `craft-teach` | Builds a zero → job-ready interactive HTML course on any topic — runnable sandboxes, missions, quizzes, and a four-lens review, shipped as one offline file. |

## What to ask

The phrases below are intent hints that each skill's description matches; they are not registered
slash commands. For exact routing use the host's own selector — see [Install](#install).

| Skill | Example request | What happens |
| --- | --- | --- |
| `craft-readme` | `fix readme` · `write a readme` · `document this project` | Reads the code, then drafts or updates the README from verified facts |
| `craft-caffe` | `caffe` · `keep awake` · `อย่าให้เครื่องหลับ` | Holds off display, idle, disk, and system sleep |
| `craft-caffe` | `caffe off` · `caffe status` | Stops keep-awake, or reports which sleep assertions are held |
| `craft-qa` | `qa this` · `ตรวจโปรเจค` · `score this project` | Runs the project's own checks and returns a four-angle scorecard with a fix list |
| `craft-slides` | `make a deck` · `ทำสไลด์` · `convert pptx` | Grounds the content, picks a design, generates the deck, self-verifies, opens it |
| `craft-html` | `make a landing page` · `one-pager` · `ทำเว็บเพจ` | Builds one responsive `.html` file from real content and checks it at three widths |
| `grill-me` | `grill me` · `ค้านหน่อย` · `หาจุดอ่อน` | Steelmans the plan, attacks it through six lenses, ranks weaknesses, sets kill criteria |
| `decide` | `decide` · `เลือกอะไรดี` · `ลังเล` | Weighted decision matrix with a sensitivity check and one clear recommendation |
| `roadmap` | `roadmap` · `วางแผนเรียน` | Week-by-week plan designed backwards from a demo-able end state |
| `sensei` | `สอน X หน่อย` · `teach me X` · `quiz me` | Tutors in chat: real problem → runnable example → theory → mission, then a quiz |
| `pipeline-review` | `ตรวจ pipeline` · `pipeline review` · `ตรวจ dbt` | Audits a DAG or model for idempotency, backfill, late data, and schema drift |
| `sql-surgeon` | `query นี้ช้า` · `optimize query` · `explain plan` | Reads the real plan, finds the bottleneck, rewrites cheapest-fix-first with before/after numbers |
| `data-contract` | `data contract` · `กัน schema พัง` | Drafts a producer–consumer contract and the tests that enforce it |
| `de-interview` | `ซ้อมสัมภาษณ์ de` · `mock interview` | Scored mock interview with weak spots tracked across sessions |
| `feature-spec` | `จะทำฟีเจอร์` · `feature spec` | One-page spec with non-goals, edge cases, API contract, and a test list |
| `api-design` | `ออกแบบ api` · `รีวิว api` | Designs or reviews endpoints against the conventions already in the repo |
| `db-schema` | `ออกแบบ db` · `วางแผน migration` | Schema from real query patterns, plus an expand-contract migration plan |
| `craft-teach` | `teach me X from zero` · `สร้างคอร์ส` · `ทำคอร์ส` | Locks a contract, researches the skill tree, builds one offline `.html` course |

Each skill works only from sources the host can reach. `craft-caffe` needs a shell on the Mac
being kept awake; browser QA and query execution need the matching tools. Without them a skill
returns a draft or review and labels the checks **not run**.

## Repository layout

```text
Tasachii-Tools/
├── .claude-plugin/marketplace.json      # source catalog (Claude Code, Grok)
├── .agents/plugins/marketplace.json     # generated Codex catalog
├── plugins/<plugin>/
│   ├── .claude-plugin/plugin.json       # source: identity, version, links, keywords
│   ├── .codex-plugin/plugin.json        # generated Codex manifest
│   ├── plugin.json                      # generated Agent Plugins manifest (Antigravity)
│   └── skills/<skill>/                  # shared SKILL.md, references, scripts
├── docs/                                # platform compatibility, ChatGPT setup
├── scripts/                             # installer, manifest sync, exporter, guards
├── tests/                               # fault injection, installer, exports, browser fixtures
├── .github/workflows/                   # guard and link checks
├── CONTRIBUTING.md
├── CHANGELOG.md
└── README.md
```

Only the `.claude-plugin` files are edited by hand. `python3 scripts/sync-manifests.py` writes
the other manifests from them.

## Design decisions

| Topic | Decision |
| --- | --- |
| Skills | One `skills/` tree per plugin, never a copy per host — a fix lands everywhere at once, and the hosts cannot drift apart. |
| Manifests | Hand-edit the Claude Code manifests only; generate the rest. A guard fails the build when a generated file is stale. |
| Host block | Every skill carries the same `## Host compatibility` section, because a host loads one skill at a time and nothing else travels with it. |
| Descriptions | At most 700 bytes. On Antigravity, the skills dropped from an over-full skill list were the ones with the longest descriptions. |
| Long skills | A `SKILL.md` body stays within 24,000 bytes, the most Antigravity loads; `craft-teach` keeps its appendices in `references/`. |
| Antigravity catalog | None. Its catalogs need an archive URL and a `sha256` per plugin, and the CLI cannot add a third-party one, so plugins install by folder. |
| Grok | Documented, not claimed. The commands come from xAI's pages and stay marked untested until they are run. |

## Testing

Every guard is a small stdlib-Python `check(root)` under `scripts/`. Run them all, then prove
they bite:

```bash
python3 scripts/check-all.py           # all guards, one PASS/FAIL summary
python3 -m unittest discover -s tests  # inject each fault class, assert the guard catches it
```

| Guard | Catches |
| --- | --- |
| `check-versions` | plugin ↔ README ↔ marketplace ↔ CHANGELOG version drift, bad semver, unrecorded bumps |
| `check-plugins` | missing or malformed `plugin.json` or `SKILL.md` frontmatter |
| `check-schema` | field types, name ↔ directory, description length, trigger presence |
| `check-references` | a `SKILL.md` pointing at a missing bundled file, or a cwd-relative runnable script |
| `check-links` | broken relative Markdown links and heading anchors |
| `check-triggers` | one trigger phrase claimed by two skills (error); over-broad bare words (advisory) |
| `check-codex-compat` | a `${CLAUDE_PLUGIN_ROOT}` command with no unset-fallback (error); a Claude-only tool token (advisory) |
| `check-hosts` | an edited or missing host block, a body above the 24,000 bytes Antigravity loads, a description above 700 bytes |
| `sync-manifests --check` | stale generated manifests, a source manifest missing a field, a manifest left by a removed plugin |
| `check-shell` | shell syntax and quoting problems, through ShellCheck |

Installer and export tests use temporary directories and stub CLIs; they do not touch installed
plugins. The browser-checker fixtures need Node and Playwright Chromium:

```bash
ruff check scripts/ tests/
npm ci
npx playwright install chromium
npm run test:screenshot-check
npm run test:page-check
```

## Versioning

Each plugin is versioned independently in its own `plugin.json` — the number in the Plugins table.
The marketplace's `metadata.version` (currently `0.14.1`) is the **repo release** version: it
bumps on each published release, while plugin versions move on their own.

CI enforces this. `manifest-check` lints the scripts, runs `check-all.py`, and runs the `tests/`
suite; `link-check` re-checks every Markdown link on push, on pull request, and weekly. The
release checklist is in [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Contributing

The release checklist, the portability rules, and the pre-push commands are in
[`CONTRIBUTING.md`](CONTRIBUTING.md). A change to a skill needs a version bump, a `CHANGELOG.md`
entry, and green guards.

## License

MIT © Phasathat Jaruchitsophon
