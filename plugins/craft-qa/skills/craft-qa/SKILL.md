---
name: craft-qa
description: Smoke-tests and QAs a whole project or app, scores it from four angles — CTO, tech lead, UX/UI designer, QA tester — then lists every weakness with where and how to fix it. Runs the project's own build / lint / test and, for a web app, any browser automation the host exposes. Never auto-fixes — it scores, then asks. Use when the user types "/qa", "qa", "qa this", "qa test", "smoke test", "review this project", "rate this", "score this project", "ตรวจโปรเจค", "ให้คะแนนโปรเจค", "qa โปรเจคนี้", or wants a quality verdict on a repo, web app, or dev server.
---

# craft-qa — smoke-test, QA, and score a project from four angles

## Host compatibility
- Runs on any agent host that loads `SKILL.md` — Claude Code, Antigravity, Codex, Grok. Use only the tools the host exposes, and resolve bundled files relative to this skill's own directory.
- If structured questions are unavailable, ask the same questions in normal chat.
- ChatGPT or any upload-only host: use only uploaded or pasted files and enabled tools; return exportable artifacts when local writes are unavailable.
- Do not assume a local filesystem, shell, browser, database, persistent memory, or subagents.
- If a required capability is unavailable, adapt or skip it and state the limitation; mark checks not actually run as unexecuted.
- Do not claim independent or subagent review unless the host actually ran it.

Run a project through its own checks, judge it as four different experts would, and hand back one
scorecard plus a precise, fixable list of what's wrong. The deliverable is a verdict and a to-do
list — not a wall of logs. **It never fixes anything on its own; it scores, then asks.**

## Inputs
- **Target** — a project directory (default: the current repo) and/or a URL / local dev server
  (`localhost:5173`) for a web app. If it's unclear which project, ask before starting.
- **Focus** (optional) — a specific area ("the checkout flow", "the build"). If omitted, run every
  applicable row of §2 and score all four angles.

## Procedure

### 1. Identify the project
Read the README and manifests (`package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`,
`.claude-plugin/`, `Makefile`) to learn the stack, the type (web app · library · service · CLI ·
plugin/marketplace), and the commands it actually defines. Never assume a command exists — detect it.

### 2. Smoke test — run only what the project actually has
Run the checks that exist, capture pass/fail and the real output. Map by stack:

| Stack / type | Run what is present |
| --- | --- |
| Node / web | `npm run build`, `lint`, `typecheck`, `test` — only scripts that exist in `package.json` |
| Python | `pytest`, `ruff` / `flake8`, `mypy`, or a documented `--dry-run` entrypoint |
| Rust / Go | `cargo build` / `test` / `clippy`, `go build` / `vet` / `test` |
| Agent plugin / marketplace | An available host CLI validator or repo-defined guard, plus manifest + version consistency |
| Anything | Does it start? Do referenced files and links resolve? Is committed junk present (`git ls-files`)? |

Don't fabricate a test suite that isn't there — record "no tests defined" as a finding, not a fake pass.
Ask before running anything that deploys, publishes, migrates, seeds or deletes data, or needs real
credentials. Record each check that was not run as unexecuted in the Evidence section.

### 3. Web apps — drive a real browser when available
Browser QA is optional and may use any browser automation exposed by the host (for example,
Chrome DevTools MCP, Playwright, or computer-use tools). If the target is reachable, exercise the
happy path: navigate → inspect or capture → click/fill through the flow → inspect console and
network errors when those capabilities exist. Do not make privacy or locality claims unless the
actual tool documents them. If no browser is available, mark browser checks unexecuted and score
the accessible codebase evidence without blocking the rest.

### 4. Score from four angles — each runs a five-point checklist
Give each angle a score out of 10 with a justification tied to its five checks, then an overall.
In the report, show each angle's five checks with a ✓ / ⚠ / ✗ so the score is traceable.

**🧑‍💼 CTO — would I bet the roadmap on this?**
1. **Strategic value & scope** — solves a real problem; scope is coherent, not half-built.
2. **Risk & security** — attack surface, secrets in the repo, dependency / supply-chain risk, data handling.
3. **Maintainability & bus-factor** — could someone else run it? docs, structure, no tribal knowledge.
4. **Cost & sustainability** — runtime / infra cost, free vs paid, tech-debt trajectory.
5. **Licensing & compliance** — a license is present and correct; third-party obligations are met.

**🛠️ Tech Lead — would I approve this PR?**
1. **Code quality & readability** — naming, dead code, duplication, function size.
2. **Architecture & modularity** — separation of concerns, coupling, extensibility.
3. **Correctness** — logic does what it claims; error handling; boundary conditions.
4. **Conventions & consistency** — follows the project / house style; lint and format are clean.
5. **CI/CD & automation** — tests, build, and guards run and pass; regressions are caught.

**🎨 UX/UI Designer — would a user enjoy this?** (no UI → read these as developer experience)
1. **Visual quality & hierarchy** — layout, spacing, typography, consistency.
2. **Usability & flow** — the core task completes without confusion.
3. **Accessibility & i18n** — contrast, keyboard nav, semantics, font / locale rendering.
4. **Copy & content** — clear, concise, correct; native UI strings preserved.
5. **Responsiveness & states** — mobile / desktop; loading, empty, and error states handled.

**🧪 QA Tester — does it actually work?**
1. **Smoke** — builds / starts / validates with exit 0.
2. **Happy path** — the main flow works end to end.
3. **Edge cases** — empty, invalid, and oversized input; back button; double-submit.
4. **Error handling** — graceful failures; no leaked stack traces or silent no-ops.
5. **Coverage & evidence** — tests exist and pass; results are reproducible.

**The overall reflects the weakest critical path** — don't average a broken core flow up because the
homepage is pretty. The 10-point scale and output format live in `references/rubric.md`.

### 5. Weaknesses — every flaw, in detail
List all of them, worst first. For each: a **severity tag** (`[blocker]` / `[high]` / `[medium]` /
`[low]`), the **location** (`file:line` or screen / flow), **why it matters**, and **how + where to
fix it**.

### 6. Ask before fixing — never auto-fix
End by asking whether to fix, and let the user scope it (**all · critical only · none**). Fix only
after they choose, then report exactly what changed.

## Honesty rules
- **Separate real bugs from test-environment artifacts.** A clean browser with no Thai font renders
  Thai as boxes — that's the environment, not the app; don't score it down (offer the bundled-webfont
  fix as a robustness note instead). A localhost-only API failing through a tunnel is an artifact too.
- **Cite evidence** — the exact command output, the `file:line`, the screenshot. A score must be
  defensible.
- **Never invent facts** — "no test script in `package.json`" beats a guessed test count.
