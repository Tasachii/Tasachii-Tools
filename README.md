# Tasachii-Tools（タサチー・ツールズ）

A personal Claude Code plugin marketplace — calm, precise tools for everyday development
work. Each plugin installs on demand and triggers by intent, not configuration. No server,
no telemetry; everything runs locally inside Claude Code.

**Repo** — https://github.com/Tasachii/Tasachii-Tools · **Owner** — Phasathat Jaruchitsophon

## Contents

- [Quick start](#quick-start)
- [Plugins](#plugins)
- [craft-readme](#craft-readme) · [craft-caffe](#craft-caffe) · [craft-qa](#craft-qa) · [craft-slides](#craft-slides) · [craft-html](#craft-html) · [craft-mind](#craft-mind)
- [craft-data](#craft-data) · [craft-ml](#craft-ml) · [craft-stack](#craft-stack) · [craft-uni](#craft-uni) · [craft-teach](#craft-teach)
- [Using with Codex](#using-with-codex)
- [Repository layout](#repository-layout)
- [Testing](#testing) · [Versioning](#versioning) · [License](#license)

## Quick start

Add the marketplace inside Claude Code, then install the plugins you want:

```text
/plugin marketplace add Tasachii/Tasachii-Tools
/plugin install craft-readme@tasachii-tools
/plugin install craft-caffe@tasachii-tools
/plugin install craft-qa@tasachii-tools
/plugin install craft-slides@tasachii-tools
/plugin install craft-html@tasachii-tools
```

Restart Claude Code once so the skills load, then trigger by intent — say `tsc` to fix a
README, `/caffe` to keep the Mac awake, `/qa` to score a project, `/slides` to build a deck, or
`/html` to build a landing page. The same plugins install into Codex too — see
[Using with Codex](#using-with-codex).

Developing the marketplace locally instead of from GitHub:

```text
/plugin marketplace add .                          # add this checkout as a marketplace
/plugin install <plugin>@tasachii-tools            # install a plugin from it
/plugin marketplace update tasachii-tools          # pull the latest after pushing a change
```

## Plugins

| Plugin | Version | What it does |
| --- | --- | --- |
| `craft-readme` | 0.4.0 | Writes and rewrites project READMEs in a fact-only house style. Reads the real code or asks — never invents facts. |
| `craft-caffe` | 0.2.0 | Keeps the Mac awake for long jobs — a thin `caffeinate` wrapper with on / off / status. macOS only (guards non-macOS). |
| `craft-qa` | 0.1.1 | Smoke-tests and QAs a project, scores it from four angles (CTO · tech lead · UX/UI · QA), and lists every fixable flaw. Asks before fixing. |
| `craft-slides` | 0.1.3 | Builds a self-contained HTML slide deck that designs itself around the topic — grounded in real content, Thai/English aware, with presenter notes and a 1920×1080 overflow/overlap self-check. |
| `craft-html` | 0.1.0 | Builds a self-contained, responsive HTML page (landing page, one-pager, docs) that designs itself around the topic — grounded in real content, dark-mode + Thai/English aware, with a phone/tablet/desktop horizontal-overflow self-check. |
| `craft-mind` | 0.1.0 | Thinking-partner set: stress-tests a plan (grill-me), runs a weighted decision matrix (decide), breaks a goal into a week-by-week plan (roadmap), and tutors example-first (sensei). Thai-first skill bodies. |
| `craft-data` | 0.1.0 | Data-engineering set: audits pipelines for silent-failure modes (pipeline-review), tunes slow SQL from real EXPLAIN plans (sql-surgeon), drafts enforceable data contracts (data-contract), and runs scored DE mock interviews (de-interview). |
| `craft-ml` | 0.1.0 | ML-discipline set: forces baseline-and-eval first (ml-baseline), audits training code for data leakage (leak-check), and keeps a hypothesis-first experiment ledger (experiment-log). |
| `craft-stack` | 0.1.0 | Full-stack design set: writes a one-page feature spec before code (feature-spec), designs/reviews consistent endpoints (api-design), and plans schemas + safe migrations (db-schema). |
| `craft-uni` | 0.1.0 | University set: builds exam cheat-sheets + recall banks (cram), plans assignments from the rubric (assignment-plan), maps a whole term's deadlines (term-map), and drafts email to instructors (prof-email). |
| `craft-teach` | 0.1.0 | Builds a zero → job-ready interactive HTML course on any topic — researched skill tree, runnable in-page sandboxes, missions and quizzes, then an independent four-lens review (learner · teacher · adversary · hiring lead), shipped as one offline file. |

Every plugin is a **skill**, not a flag-driven command: you talk to Claude Code normally and
the skill activates when it detects what you want. Each one reads the real project before it
acts, and none of them touch a network beyond what the task needs.

## craft-readme

Writes, rewrites, and updates a project's README in a calm, table-heavy, fact-only style. It
reads the actual project first — `package.json`, stack, scripts, license, live URL,
screenshots that really exist — asks when a fact cannot be read, and leaves a visible
`<!-- TODO -->` rather than guessing. English prose throughout, but the app's native UI
strings (e.g. Thai labels like `บันทึก`) are kept exactly as shown.

### How to use it

| You type in Claude Code | What happens |
| --- | --- |
| `/fix readme` · `fix readme` · `tsc` · `FRM` | Shortest triggers — reads your code and drafts or updates the README right away |
| `write a readme` · `make a readme` | The same, spelled out |
| `readme` · `README.md` · `document this project` | Short keyword still triggers; gathers facts, then writes |
| *(open a repo with no README)* | It offers to write one |

`tsc` is the Tasachii-Tools shorthand for *fix the readme* — it stays out of the way when you
actually mean the TypeScript compiler (`run tsc`, `tsc --noEmit`, `npx tsc`).

The before/after on a lead paragraph — the single most-rewritten line in any README:

| | Lead paragraph |
| --- | --- |
| **Before** | A blazingly fast, fully-featured, production-ready expense tracker built with cutting-edge web technologies for a seamless experience. |
| **After** | Pocketo is a kakeibo-style expense tracker that runs entirely in the browser — no server, no account, no tracking. Log income and spending in three taps; the month's balance updates as you type. Data lives in `localStorage` and stays on the device. |

The "after" keeps only what the code proves; every hype word in the "before" is gone because
none of it could be read from the repo.

## craft-caffe

A small macOS utility — keep the Mac awake so a long job (render, download, browser
automation, training) isn't interrupted by sleep. It manages a detached `caffeinate -dimsu`
process; nothing is installed and nothing persists past a reboot. On a non-Darwin host it
bails early with a clear message instead of running a `caffeinate` that isn't there.

| You type in Claude Code | What happens |
| --- | --- |
| `/caffe` · `caffe` · `keep awake` · `อย่าให้เครื่องหลับ` | Starts keep-awake — display, idle, disk, and system sleep are all held off |
| `caffe off` · `ปิด caffe` | Stops it; the Mac sleeps normally again |
| `caffe status` | Reports whether keep-awake is on and which sleep assertions are held |

> Runs `caffeinate` detached with `nohup`, so it survives closing the terminal or the Claude
> Code session — but not a reboot. Closing the lid with no external display or power still
> sleeps. It can set a permanent `sudo pmset` policy, but only if you ask.

## craft-qa

Smoke-test and QA a whole project, then score it the way four reviewers would — CTO, tech
lead, UX/UI designer, and QA tester. It runs the project's own checks (`build` / `lint` /
`test` / `validate`); for a web app it drives a local browser via the chrome-devtools MCP
(free, on your machine, nothing sent to a cloud).

| You type in Claude Code | What happens |
| --- | --- |
| `/qa` · `qa this` · `ตรวจโปรเจค` | Smoke-tests the current project and scores it from four angles |
| `/qa localhost:5173` · `qa <url>` | Drives the web app in a local browser, then scores the flow |
| `rate this` · `score this project` | The same — a quality verdict with evidence |

It leads with a four-angle scorecard (`N/10` each plus an overall), every angle scored against
an explicit five-point checklist shown with ✓ / ⚠ / ✗, then lists every weakness with a
severity tag, `file:line`, why it matters, and how to fix it. **It never fixes on its own — it
scores, then asks** whether to fix all, only the critical items, or none.

> Browser QA is optional: driving the web app needs the **chrome-devtools MCP** configured in
> Claude Code — the plugin's only external dependency. Without it, craft-qa still runs the
> codebase checks and scores the rest, saying so rather than blocking.

## craft-slides

Builds a presentation as a single self-contained HTML file — zero dependencies, authored at a
fixed 1920×1080 stage that scales to any screen, 16:9 everywhere. You talk to Claude Code
normally (`/slides`, "turn this repo into a deck", "ทำสไลด์") and it designs the deck around
the subject, grounded in your real content. It improves on a plain slide generator in five
ways:

- **Grounds content** in your real material (a repo, URL, or file) — never invents a number,
  feature, or name; it asks or leaves a visible `[[TODO]]`.
- **Thai/English is first-class** — correct font pairing, mixed-script (pangu) spacing, and
  TH/EN layouts; no synthetic italic or uppercase on Thai.
- **Verifies itself** — screenshots every slide at 1920×1080 and fixes overflow or overlap
  before handing the deck over.
- **Present-ready** — an explanatory line on the slide plus a hidden speaker note, not bare
  headlines.
- **Auto by default** — no interview unless asked; one strong design, shown.

The look is chosen *for the topic* — a distinctive display face, a committed palette, one
atmospheric device — never generic AI-slop. A presenter or brand name is treated as content,
so the deck ships nameless and asks rather than assuming.

### How to use it

| You type in Claude Code | What happens |
| --- | --- |
| `/slides` · `make a deck` · `ทำสไลด์` | Builds a deck — grounds content, picks a design, generates, self-verifies, opens it |
| `turn this repo into a deck` · `<path>` · `<url>` | Reads the real source first, then builds from it |
| `convert deck.pptx` | Extracts text, images, and notes, then redesigns to web |
| `interview me first` | Runs the fuller purpose / length / density questions before building |
| `improve this deck.html` | Reads the deck, keeps its design system, re-verifies after edits |

Navigate with arrow keys / space / swipe. Press **E** to edit text in place (⌘/Ctrl+S saves),
**N** to show speaker notes. After it builds, it offers to deploy to a live URL or export a PDF.

> The visual self-check needs Node + Playwright (it installs Chromium on first run); without
> them it falls back to a manual pass and says so. An independent rewrite of the approach in
> zarazhangrui's MIT `frontend-slides`; no files copied.

### Design decisions

| Topic | Decision |
| --- | --- |
| Content | Grounded, never invented — read the source, ask, or leave a visible `[[TODO]]`. A made-up stat on a pitch deck is the failure this prevents. |
| Names | A presenter / brand / author name is content — asked for, never defaulted. The skill ships nameless so anyone can use it. |
| Thai | First-class: every font stack carries a Thai face, mixed script gets pangu spacing, no synthetic italic or uppercase on Thai. |
| Verification | Screenshots every slide at 1920×1080 and fixes overflow / overlap before delivery — not a `scrollHeight` guess. |
| Density | Present-ready — an explanatory line on the slide plus a hidden speaker note, not telegraphic headlines. |
| Output | One self-contained `.html`, fixed 1920×1080 stage, inline edit + speaker notes, deploy / PDF on request. |

## craft-html

Builds a landing page, one-pager, personal site, or docs page as a single self-contained HTML
file — no npm, no build step, no framework. It is the page sibling of `craft-slides`: where a
deck is a fixed 16:9 stage, a page is fluid and reflows from a 360 px phone to a wide desktop,
ships a dark mode, and is authored around the subject. It improves on a plain page generator in
six ways:

- **Grounds content** in your real material (a repo, URL, or file) — never invents a metric,
  logo, testimonial, or name; it asks or leaves a visible `[[TODO]]`.
- **Responsive + dark mode are first-class** — one fluid layout, a `prefers-color-scheme` theme,
  and semantic, accessible HTML, not a desktop-only mock that breaks on a phone.
- **Thai/English is first-class** — correct font pairing, mixed-script (pangu) spacing, and TH/EN
  layouts; no synthetic italic or uppercase on Thai.
- **Verifies itself** — loads the page at phone/tablet/desktop widths and fixes horizontal
  overflow, off-canvas elements, or console errors before handing it over.
- **Offline on request** — web fonts by default; ask for an offline build and it drops to a
  system-font stack so the one file needs no network.
- **Auto by default** — no interview unless asked; one strong design, shown.

The look is chosen *for the topic* — a distinctive display face, a committed palette that survives
dark mode, one atmospheric device — never generic AI-slop. A brand or contact is treated as
content, so the page ships nameless and asks rather than assuming.

### How to use it

| You type in Claude Code | What happens |
| --- | --- |
| `/html` · `make a landing page` · `ทำเว็บเพจ` | Builds a page — grounds content, picks a design, generates, self-verifies, opens it |
| `turn this repo into a landing page` · `<path>` · `<url>` | Reads the real source first, then builds from it |
| `one-pager` · `single-page site` · `สร้างเว็บ` | The same — one self-contained, responsive `.html` |
| `improve this page.html` | Reads the page, keeps its design system, re-verifies after edits |

After it builds, it offers to deploy to a live URL or produce an offline (no-network) build.

> The responsive self-check needs Node + Playwright (it installs Chromium on first run); without
> them it falls back to a manual multi-viewport pass and says so. The generated page itself is a
> single file with zero runtime dependencies.

### Design decisions

| Topic | Decision |
| --- | --- |
| Content | Grounded, never invented — read the source, ask, or leave a visible `[[TODO]]`. A made-up testimonial on a landing page is the failure this prevents. |
| Names | A brand / author / contact is content — asked for, never defaulted. The skill ships nameless so anyone can use it. |
| Responsiveness | One fluid layout, mobile-first, no fixed page width; a horizontal scrollbar at any width is a defect the verify step catches — never hidden with `overflow-x: hidden`. |
| Dark mode | Colours are CSS variables with a `prefers-color-scheme` dark theme; an optional toggle can override the OS preference. |
| Thai | First-class: every font stack carries a Thai face, mixed script gets pangu spacing, no synthetic italic or uppercase on Thai. |
| Output | One self-contained `.html`; web fonts by default, an offline system-font build on request; deploy on request. |

## craft-mind

Four thinking-partner skills — the reasoning tools next to the build tools above. Skill
bodies are Thai-first with bilingual triggers; each grounds itself in the user's real numbers
(asks rather than invents) and writes its artifacts under `~/Documents`, so the record
outlives any one session.

| You type in Claude Code | What happens |
| --- | --- |
| `grill me` · `ค้านหน่อย` · `หาจุดอ่อน` | Stress-tests the plan: steelman first, six attack lenses, then severity-ranked weaknesses, kill criteria, and the cheapest test of the riskiest assumption |
| `decide` · `เลือกอะไรดี` · `ลังเล` | Weighted decision matrix with per-cell reasoning, a sensitivity check, one-way/two-way-door framing, and a clear recommendation |
| `roadmap` · `วางแผนเรียน` | Breaks a big goal into a week-by-week plan designed backwards from a demo-able end state — hands-on missions, a Definition of Done per week, checkpoints |
| `สอน X หน่อย` · `teach me X` · `quiz me` | Example-first tutoring in chat: real problem → runnable example → theory → mission, closed by a Feynman check and a quiz |

> Artifacts live outside the plugin — decision journals in `~/Documents/decisions/`, roadmaps
> in `~/Documents/roadmaps/`, tutoring progress in `~/Documents/sensei/`. Uninstall the plugin
> and the records stay.

## craft-data

Four data-engineering skills. Each reads the real pipeline or query before it judges, and each
targets the failures that a generic code review misses — the ones where the job stays green but
the data is wrong.

| You type in Claude Code | What happens |
| --- | --- |
| `ตรวจ pipeline` · `pipeline review` · `รีวิว dbt` | Audits a DAG/model across eight lenses (idempotency, backfill, late data, schema drift, incremental correctness, …), ranked silent-failure first |
| `query นี้ช้า` · `optimize query` · `explain plan` | Reads the real EXPLAIN plan, finds the bottleneck, rewrites cheapest-fix-first, and proves the before/after numbers |
| `data contract` · `กัน schema พัง` | Drafts a four-layer producer↔consumer contract and generates the tests that enforce it (dbt / Great Expectations / pydantic) |
| `ซ้อมสัมภาษณ์ de` · `mock interview` | Live SQL on a real scratch DB, layered system-design questioning, STAR behavioral — scored, with weak spots tracked across sessions |

## craft-ml

Three skills that enforce the discipline most ML mistakes come from skipping — a trustworthy
number before a fancy model.

| You type in Claude Code | What happens |
| --- | --- |
| `เริ่มโปรเจกต์ ml` · `ทำ baseline` | Locks the order: right metric → leak-free split → dumbest baseline → one shared eval harness, each as runnable code |
| `เช็ค leakage` · `ทำไม accuracy สูงผิดปกติ` | Audits training code for the seven classic leaks and rules on whether the reported metric can be trusted |
| `จดการทดลอง` · `experiment log` | Keeps a hypothesis-first `EXPERIMENTS.md` in the repo — one change per run, a verdict per run, a 3-line brief on reopen |

## craft-stack

Three skills for the decisions made before and around the code — where a full-stack feature is
usually won or lost.

| You type in Claude Code | What happens |
| --- | --- |
| `จะทำฟีเจอร์...` · `feature spec` | Turns a feature idea into a one-page spec (non-goals, edge-case table, API contract, test list) after reading the real codebase |
| `ออกแบบ api` · `รีวิว api` | Designs or reviews endpoints for status-code / error-shape / pagination consistency with the conventions already in the repo |
| `ออกแบบ db` · `วางแผน migration` | Designs a schema from real query patterns and plans an expand-contract migration that won't lock or break production |

## craft-uni

Four skills for the student side of the desk — grounded in the real syllabus and rubric, never
inventing a date or a grade, and never doing the graded work for you.

| You type in Claude Code | What happens |
| --- | --- |
| `จะสอบ...` · `เตรียมสอบ` · `cram` | Turns slides + past exams into a priority-ordered cheat-sheet, an active-recall question bank, and a backward-planned schedule |
| `ได้งานมา` · `assignment` | Breaks a brief into deadline-anchored tasks from the rubric and flags the ambiguities worth asking the instructor before starting |
| `วางแผนเทอม` · `term plan` | Merges every course's deadlines and exams into one timeline and warns of collision weeks ahead of time |
| `ร่างเมลหาอาจารย์` · `email professor` | Drafts a register-correct Thai or English email to an instructor or TA — never inventing the reason or excuse |

> The craft-uni skills coach and check; they don't write the graded work. Artifacts persist
> under `~/Documents` (`cram/`, `assignments/`, `term-map/`) so the plan outlives the session.

## craft-teach

Turns a topic into one interactive HTML course that carries someone with **zero background** to
job-ready — coding, SQL, chess, a craft. The deliverable is a single offline `.html` file the
learner keeps and works through, not a reading list. It is the long-form counterpart to
`craft-mind`'s `sensei`: sensei tutors inside the chat, `craft-teach` builds the artifact. Seven
phases run in order, and phases 1–5 spiral until the review honestly passes:

- **A contract before any content** — the learner's start state, the end state as a concrete
  capability ("can build and deploy a CRUD app and pass a junior interview", not "understands web
  dev"), and the 3–5 projects that form the spine.
- **The skill tree of the real job** — chapter order is a topological sort of a written dependency
  graph, so chapter N never assumes anything chapter N-1 has not taught; version-specific APIs are
  checked against current docs, not recalled.
- **Doing over reading** — runnable in-page sandboxes, missions that each end with one task that
  has no answer key, quizzes, a persistent chapter sidebar, and `localStorage` progress. A course a
  learner can passively read through has already failed them.
- **Mechanical assembly** — an abort-safe script asserts an exact count for every replacement, then
  a validation gate checks contiguous ids, tag balance, escaping inside `<pre><code>`, and that
  every sandbox actually executes headless.
- **Four independent lenses** — learner, teacher, adversary (code and fact correctness), and for
  job-outcome courses a hiring lead who asks whether the graduate is employable. Each is a separate
  fresh pass, scored on its own, and re-run after every fix batch.
- **Ships to disk and records itself** — the file is saved locally and opened, the assemble and
  validate scripts stay beside it, and the chapter map is recorded so the next round injects into
  the shipped file rather than rebuilding it.

The course is authored in the user's language, with technical terms kept in English (ทับศัพท์) so
they match the docs, errors, and interviews the learner will actually meet. It runs fully offline
under a strict CSP — no CDN, no fetch, assets inlined — and follows one of two house templates:
Relational (warm petrol + honey, system fonts) for backend, full-stack, and general topics, or
Console-Steel (steel + amber, embedded IBM Plex) for data and infrastructure.

### How to use it

| You type in Claude Code | What happens |
| --- | --- |
| `/craft-teach` · `teach me X from zero` · `สอนจาก 0` | Locks the contract, researches the skill tree, then runs the full seven-phase build |
| `make a course on X` · `สร้างคอร์ส` · `ทำคอร์ส` | The same — one self-contained, offline `.html` course |
| `high-schooler to junior` · `จนทำงานได้` | For a job-outcome course the review adds the hiring-lead lens, and the build adds a portfolio capstone and interview preparation |
| `extend the course at <path>` | Injects into the shipped file with count-asserted edits instead of rebuilding it |

> The house-template reference files named in Appendices F and G are the author's own finished
> courses under `~/Documents/Full Course by Tasachi`; they do not ship with the plugin. When a path
> is absent the skill builds the template from the tokens and component spec written in the
> appendix itself.

### Design decisions

| Topic | Decision |
| --- | --- |
| Deliverable | One self-contained offline `.html` file saved to the user's machine — a strict CSP blocks CDNs, and hosted artifact links can 404 for the author. |
| Practice | Roughly 70% doing to 30% theory; every mission closes with one hard task that has no answer key, because the struggle is where the skill forms. |
| Review | Author and reviewer are never the same pass — each lens is a fresh subagent, scored separately, and re-run after fixes, since fixes introduce their own regressions. |
| Large files | Never hand-edited: count-asserted, abort-safe scripts with a backup first, then the full validation gate again. |
| Language | The user's language for prose, technical terms left in English (ทับศัพท์); a Thai calque teaches a word the learner will never see again. |
| Sandboxes | Chosen to survive offline — a hand-written SQL engine, Skulpt rather than Pyodide for Python, an interactive board for a non-code craft — and each one is executed headless before it ships. |

## Using with Codex

Every plugin here runs unchanged in [Codex](https://github.com/openai/codex) as well as Claude
Code — Codex reads the same marketplace format, so `codex plugin marketplace add` copies the same
`SKILL.md` files verbatim. Install from a terminal:

```bash
codex plugin marketplace add Tasachii/Tasachii-Tools
codex plugin add craft-html@tasachii-tools     # …or any plugin by name
```

Or install every plugin into whichever tools are on your PATH — Claude Code, Codex, or both — in
one command:

```bash
scripts/install.sh                 # auto-detects claude and codex
scripts/install.sh --tool codex    # or claude / both
```

Portability is enforced, not hoped for. The `check-codex-compat` guard fails the build if any
skill hard-depends on something Claude Code provides and Codex does not — chiefly
`${CLAUDE_PLUGIN_ROOT}`, which Codex does not export, so every skill that runs a shipped script
also spells out a fallback resolving it relative to the skill's own directory. See
[Cross-tool portability](CONTRIBUTING.md#cross-tool-portability-claude-code-and-codex) in
`CONTRIBUTING.md`.

## Repository layout

```text
Tasachii-Tools/
├── .github/workflows/
│   ├── link-check.yml           # CI — re-checks every Markdown link
│   └── manifest-check.yml       # CI — ruff, all guards (check-all), fault-injection suite
├── scripts/
│   ├── check-versions.py        # version ↔ README ↔ marketplace ↔ CHANGELOG consistency
│   ├── check-plugins.py         # plugin.json + SKILL.md structural validation
│   ├── check-schema.py          # explicit manifest + frontmatter schema
│   ├── check-references.py      # every SKILL-referenced path resolves; scripts are cwd-safe
│   ├── check-links.py           # offline Markdown relative-link + anchor checker
│   ├── check-triggers.py        # cross-skill trigger-collision + broad-word advisories
│   ├── check-codex-compat.py    # every skill stays portable to Codex (${CLAUDE_PLUGIN_ROOT} fallback)
│   ├── check-all.py             # one-command runner for every guard
│   └── install.sh               # install every plugin into Claude Code and/or Codex
├── tests/
│   └── test_guards.py           # fault-injection self-test — proves each guard catches its drift
├── .claude-plugin/
│   ├── marketplace.json         # marketplace manifest (name: tasachii-tools)
│   └── README.md                # install guide
├── plugins/
│   ├── craft-readme/
│   │   ├── .claude-plugin/plugin.json
│   │   └── skills/craft-readme/
│   │       ├── SKILL.md                       # the skill + workflow
│   │       └── references/                    # house-style guide, template, 4 exemplars, CI action
│   ├── craft-caffe/
│   │   ├── .claude-plugin/plugin.json
│   │   └── skills/craft-caffe/SKILL.md              # keep-awake (caffeinate) utility
│   ├── craft-qa/
│   │   ├── .claude-plugin/plugin.json
│   │   └── skills/craft-qa/
│   │       ├── SKILL.md                       # the four-angle QA procedure
│   │       └── references/rubric.md           # 10-point scale + output format
│   ├── craft-slides/
│   │   ├── .claude-plugin/plugin.json
│   │   └── skills/craft-slides/
│   │       ├── SKILL.md                       # the deck builder + workflow
│   │       ├── references/                    # viewport-base.css, presets, thai-bilingual, architecture, verifying
│   │       └── scripts/screenshot-check.mjs   # Playwright overflow/overlap checker
│   ├── craft-html/
│   │   ├── .claude-plugin/plugin.json
│   │   └── skills/craft-html/
│   │       ├── SKILL.md                       # the page builder + workflow
│   │       ├── references/                    # base.css, design-system, page-architecture, thai-bilingual, verifying
│   │       └── scripts/page-check.mjs         # Playwright horizontal-overflow / off-canvas checker
│   ├── craft-mind/
│   │   ├── .claude-plugin/plugin.json
│   │   └── skills/                            # grill-me · decide · roadmap · sensei (one SKILL.md each)
│   ├── craft-data/
│   │   ├── .claude-plugin/plugin.json
│   │   └── skills/                            # pipeline-review · sql-surgeon · data-contract · de-interview
│   ├── craft-ml/
│   │   ├── .claude-plugin/plugin.json
│   │   └── skills/                            # ml-baseline · leak-check · experiment-log
│   ├── craft-stack/
│   │   ├── .claude-plugin/plugin.json
│   │   └── skills/                            # feature-spec · api-design · db-schema
│   ├── craft-uni/
│   │   ├── .claude-plugin/plugin.json
│   │   └── skills/                            # cram · assignment-plan · term-map · prof-email
│   └── craft-teach/
│       ├── .claude-plugin/plugin.json
│       └── skills/craft-teach/SKILL.md        # the zero → job-ready course builder (7 phases)
├── CHANGELOG.md
└── README.md
```

## Testing

Every guard is a small stdlib-Python `check(root)` under `scripts/`; run them all at once, then
prove they actually bite:

```bash
python3 scripts/check-all.py           # all guards, one PASS/FAIL summary
python3 -m unittest discover -s tests  # inject each fault class, assert the guard catches it
```

| Guard | Catches |
| --- | --- |
| `check-versions` | plugin ↔ README ↔ marketplace ↔ CHANGELOG version drift, bad semver, unrecorded bumps |
| `check-plugins` | missing or malformed `plugin.json` / `SKILL.md` frontmatter |
| `check-schema` | manifest + frontmatter schema — field types, name ↔ directory, description length, trigger presence |
| `check-references` | a SKILL.md pointing at a missing `references/` · `scripts/` · `${CLAUDE_PLUGIN_ROOT}/…` path, or a cwd-relative runnable script |
| `check-links` | broken relative Markdown links and heading anchors (offline; complements the lychee CI job) |
| `check-triggers` | one trigger phrase claimed by two skills (error) and over-broad bare-word triggers (advisory) |
| `check-codex-compat` | a skill that would break on Codex — a `${CLAUDE_PLUGIN_ROOT}` use with no unset-fallback (error), or a hard-coded Claude-only tool token (advisory) |

`tests/test_guards.py` is the self-test: for each row it injects that exact fault into a throwaway
copy of the repo and asserts the guard fails — a guard that can't fail is decoration.

## Versioning

Each plugin is versioned independently in its own `plugin.json` — the number shown in the
Plugins table above. The marketplace's `metadata.version` (currently `0.13.0`) is the **repo
release** version: it bumps on each published release (a new plugin, or a notable change),
while plugin versions move on their own — the two are not kept in lockstep.

CI enforces the discipline: `manifest-check` lints the guard scripts, runs `check-all.py` (all the
guards in [Testing](#testing)), and runs the `tests/` fault-injection suite; a separate `link-check`
re-checks every Markdown link on push, on PR, and weekly. The full release checklist lives in
[`CONTRIBUTING.md`](CONTRIBUTING.md).

## License

MIT © Phasathat Jaruchitsophon
