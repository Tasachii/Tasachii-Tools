---
name: craft-teach
description: Build a deep, interactive, single-file offline HTML course that takes a total beginner from zero to job-ready in any skill (coding, SQL, chess, a craft) — runnable sandboxes, missions, quizzes, and a multi-lens review before shipping. Use when the user says '/craft-teach', 'craft teach', 'teach me X from zero', 'make a course/tutorial on X', 'high-schooler to junior', 'สอน X แบบจับมือทำ', 'สอนจาก 0', 'สร้างคอร์ส', 'ทำคอร์ส', 'จนทำงานได้', or asks to turn a topic into a hands-on course. Builds a course file; for tutoring in chat use sensei.
---

# craft-teach — Zero → Job-Ready, the Full Loop

## Host compatibility
- Runs on any agent host that loads `SKILL.md` — Claude Code, Antigravity, Codex, Grok. Use only the tools the host exposes, and resolve bundled files relative to this skill's own directory.
- If structured questions are unavailable, ask the same questions in normal chat.
- ChatGPT or any upload-only host: use only uploaded or pasted files and enabled tools; return exportable artifacts when local writes are unavailable.
- Do not assume a local filesystem, shell, browser, database, persistent memory, or subagents.
- If a required capability is unavailable, adapt or skip it and state the limitation; mark checks not actually run as unexecuted.
- Do not claim independent or subagent review unless the host actually ran it.

Turn a topic into **one self-contained interactive HTML course** that a person with **zero background** can follow until they can *actually do the thing* — get the junior job, win the game, ship the project. Not a reading list. A hands-on gym.

> Appendices live in `references/`; each phase says when to open one (index at the end).

## North Star (never lose this)

Judge every chapter by one question, in the learner's voice:

> **"I started knowing nothing. If I read this and do the exercises — can I actually do the job / build the project for real?"**

And the companion truth that shapes the whole design:

> **Reading ≠ ability. Watching someone swim ≠ swimming.** The course must *force doing* — runnable sandboxes, missions with no answer key, real projects built line-by-line. If a learner *can* passively read through and skip all practice, the course has already failed them.

## Operating principles

- **Depth over coverage-theater.** One concept truly understood + practiced beats ten name-dropped. But also: *no gaps* — chapter N may not assume anything not taught by N-1.
- **Every abstract idea earns its keep with a runnable example immediately after it.**
- **Explain the jargon.** The target reader is a smart beginner, not a peer. Every technical term gets a plain-language unpacking the first time.
- **Authoring and review are separate passes.** Use a fresh subagent when the host provides one; otherwise run a clearly labelled second-pass review yourself and disclose that it was not independent.
- **Ship something runnable every round.** Each iteration ends with a file that actually opens and works, even if incomplete.
- **Match the user's real constraints.** Default deliverable = a single offline HTML file saved to their machine (hosted links can stop working; see `references/field-notes.md`: CSP blocks CDNs). Confirm language (default = the user's language), stack, and the end-state job/task before building.

---

## The Full Loop (7 phases)

```
0 CONTRACT   → who/what/end-state + the lens question, locked
1 RESEARCH   → the real skill tree + the 3–5 projects that force integration
2 VESSEL     → the interactive HTML shell + component template + runtime
3 AUTHOR     → chapters to a strict template (parallel workers if the host supports them)
4 ASSEMBLE   → concatenate, inject nav, set totals, escape; AUTO-VALIDATE
5 REVIEW     → TEACHER lens + LEARNER lens + adversarial code proofread (separate lane)
6 CLOSE GAPS → fix build-breakers → cliffs → depth; re-validate; loop until lens passes
7 SHIP       → save or export artifact(s), keep build scripts when possible, report extension notes
```

Do them in order, but **1↔5 is a spiral**: the review in Phase 5 often sends you back to research or author. Loop until the Phase-5 checklist genuinely passes.

---

## Phase 0 — Contract (define the transformation)

**Goal:** a one-paragraph, unambiguous contract before any content.

**Steps**
1. Pin the **learner's start state** ("15-year-old, never coded", "knows spreadsheets", "casual chess player").
2. Pin the **end state as a concrete capability**, not a vibe: "can build & deploy a full-stack CRUD app and pass a junior interview", not "understands web dev". Name the *job to be done*.
3. Write **the lens question** in the learner's voice (the North Star, specialized to this topic).
4. Lock **constraints**: language (default user's), stack/tools, single-file-HTML, offline, depth, size target, where to save.
5. Decide the **3–5 real projects** that will be the spine (they come from Phase 1 but the *count* and ambition are set here).

**Exit criteria:** you can state, in one sentence, "After this course a [start state] person will be able to [job to be done], proven by building [projects]." If you can't, interview the user with the host's structured-question tool, or ask the same focused questions in normal chat when that tool is unavailable.

**Read** `references/exam-prep-and-bilingual.md` now if the end state is passing an exam or the course must be bilingual in one file.

---

## Phase 1 — Research the real skill tree

**Goal:** a curriculum that mirrors what a *practitioner actually does*, ordered by true prerequisite.

**Steps**
1. **Reverse-engineer the job.** What does someone competent at this actually do all day? For a junior dev: mostly *reads and modifies existing code*, debugs, uses Git in a team, deploys — not just writes greenfield code. Teach the real job, not the textbook.
2. **Consult authoritative sources** for anything version- or API-specific (official docs via Context7/chub; fall back to web). Training data drifts — verify current syntax (e.g., framework APIs change: a param that used to be sync becomes a Promise).
3. **Build the dependency graph.** List concepts; draw edges "X requires Y". The chapter order is a topological sort of this graph. A missed edge = a skipped step = a learner who quits.
4. **Choose the integration projects.** Each project should *force* the learner to combine everything up to that point. Escalate: toy → real → full-stack → deployed. These are where learning actually happens.
5. **Find the cliffs in advance.** Where do beginners quit? (Environment setup, the first time they leave the safe sandbox for their own machine, the first unaided bug.) Plan explicit hand-holding chapters there.

**Outputs:** a chapter outline (title, what it teaches, which concepts it depends on, which project it feeds), plus the project list.

**Read** `references/job-course-scope.md` when the end state is a job ("0 → junior <role>") — it fixes teaching order and where the in-browser sandbox line falls.

**Exit criteria:** no chapter depends on a concept introduced later; every "job skill" from step 1 maps to at least one chapter; each project integrates a named span of chapters.

---

## Phase 2 — Design the vessel (interactive HTML)

**Goal:** a self-contained HTML shell with the interactive affordances that make *doing* possible, plus a **strict component template** every chapter obeys.

**The vessel is one HTML file** with inline CSS + JS. No external anything (CDN, fonts, images-by-URL) — a strict CSP blocks it and it must work fully offline. Embed assets as data URIs; inline the font as `@font-face` base64 only if truly needed.

**Interactive affordances (pick what the topic needs):**
- **Runnable sandboxes** — the single most important feature. Learners must *do the thing and see the result in the page*. For web: live HTML/CSS/JS via `<iframe srcdoc>`; for SQL: a small pure-JS engine over a seeded in-memory DB; for a non-code craft the interactive widget IS the sandbox (a playable chess board + puzzles-with-verdict). Whatever the skill, find the "run it yourself and get feedback" primitive and build it.
- **Quizzes** — check-understanding, answer revealed on click.
- **Missions** — hands-on tasks, each ending with **one "no answer key" challenge** (the struggle is where skill forms).
- **Persistent chapter sidebar (REQUIRED for any multi-chapter course — not optional).** A fixed left nav listing *every* chapter as a jump link, scrollspy-highlighting the current one, collapsing to a ☰ hamburger + off-canvas drawer + scrim on narrow screens. Easy to forget — verify it exists in review.
- **Progress** — `localStorage` per-lesson checkboxes + a live `n/TOTAL` bar.
- **Projects** — a distinct visual block; built step-by-step ("every screw explained").

**Design quality:** use the host's design-guidance skill (e.g. `artifact-design`) if it has one — a course deserves real typographic hierarchy, a chosen (not defaulted) palette, light+dark themes, and a subject-specific identity. Avoid the generic-AI look. **Read** `references/house-templates.md` before choosing tokens, type and layout — default to its template A unless the user says otherwise.

**Ship a strict component template** (the exact markup is in `references/chapter-authoring.md`). Every chapter is authored against it so assembly is mechanical and the look is uniform. **Read** `references/runnable-sandboxes.md` before building any sandbox.

**Exit criteria:** an empty shell that opens offline, one sample sandbox actually runs, the template renders correctly light+dark, progress persists across reload.

---

## Phase 3 — Author the chapters

**Goal:** rich, deep chapters that obey the template.

**Per-chapter recipe** (the rhythm that keeps it practice-heavy, ~70% doing / 30% theory):
```
short WHY (1 para: why this matters for the job)
→ short theory, grounded
→ EXAMPLE (runnable / with expected output)
→ more examples (this is where "ตัวอย่างเยอะๆ" lives)
→ common-mistake warnbox (the gotcha that separates working from broken)
→ MISSION (do it for real) incl. one NO-answer-key hard task
→ QUIZ (check understanding)
→ done-box recap (skills gained, one line)
```
Projects get the same rhythm but stretched over multiple chapters, each step numbered and explained line-by-line, with a `<details>` "explain each part" for the hardest bit.

**Read** `references/chapter-authoring.md` before the first chapter — the exact component markup, the ทับศัพท์ language rule, inline SVG diagrams, the seams to teach. Hard rules: exactly one `<section class="lesson" id="lNN">`; `data-answer` matches a real `data-k`; `quiz-ex` starts `hidden`; done-box `data-lesson` == chapter number; escape all code.

**Scaling to size (large courses):** when parallel workers are available, give each ONE chapter to write to the exact template (`references/chapter-authoring.md`) in its own file, including the escaping rules, component list, chapter number + id, content spec, and one exemplar chapter for tone. Otherwise author sequentially in isolated chapter files. Then assemble + validate. Keep authoring and reviewing in different passes. With many parallel authors, also **read** `references/exam-prep-and-bilingual.md`.

**Resilience:** workers or long host operations can stop mid-task. Keep each chapter as one complete atomic file so completed chapters remain usable; verify each ends with `</section>` and has balanced tags before proceeding.

**Exit criteria:** every chapter file is a single valid `<section>`, correct id, balanced tags, code properly escaped, has ≥ the recipe's blocks.

---

## Phase 4 — Assemble & auto-validate (mechanical, scriptable)

**Goal:** one file, provably well-formed, built by an *abort-safe* script — never hand-edit a multi-MB file blindly.

**Assembly steps (script them):**
1. Concatenate shell + chapters in order into the sections container.
2. Inject the nav (one anchor per chapter, grouped) and set the progress `TOTAL`.
3. Replace any runtime placeholders (inline the engine, seed the DB).
4. Escape `<`, `>`, `&` as `&lt; &gt; &amp;` inside every `<pre><code>` and `<textarea>` — raw `<`/`>` there breaks rendering.

**Read** `references/field-notes.md` before the first assembly, and `references/big-course-assembly.md` for module-built courses, injecting into a shipped file, or any renumber/reorder.

**Automated validation gate (all must pass):**
- section ids contiguous & ordered `l1..lN`; count == expected
- nav anchors cover `l1..lN`; `TOTAL == N`; progress texts updated
- **no raw unescaped `<`/`>` inside any `<pre><code>`**
- `<section>` / `<div>` / `<pre>` / `<code>` tag balance; full `html.parser` parse yields no unclosed/stray tags
- **every runnable sandbox actually executes** (run each query/snippet headless; 0 errors)
- quiz `data-answer` matches one real option; every chapter has its done-box
- file size hits the target (remember multi-byte languages: Thai/CJK ≈ 3 bytes/char, so char-count ≠ byte-count)

**Exit criteria:** validation script prints ALL PASS; file opens in a browser and every interactive element works.

---

## Phase 5 — Dual-Lens Review (the heart of this skill)

**Goal:** an honest verdict on whether a real beginner reaches the end state — from two lenses plus an adversary. **Run this as a separate pass.** Prefer fresh reviewers when available; otherwise run each lens sequentially and state that the review was self-performed rather than independent.

### Lens A — the TEACHER (pedagogy)
- **Ordering & scaffolding:** does each chapter stand on only what came before?
- **Skipped steps (ข้ามขั้นไหม):** find every place that assumes un-taught knowledge, an un-installed tool, an un-explained term. These are silent quit-points.
- **Cliffs & completion:** where will learners drop off? (Setup, first unaided bug, the leap from sandbox to their own machine.) Is there hand-holding there? Long courses have brutal completion rates — is momentum engineered (quick wins, visible progress)?
- **Assessment integrity:** do quizzes/missions actually measure the skill? Do resume/README/sample artifacts claim things the course never taught (e.g., "integration tests", "JWT auth" it never covered)? That's a lie to the learner — flag it.

### Lens B — the LEARNER (zero background, walking it for real)
- **รู้เรื่องไหม (is it intelligible?):** can I follow every sentence with only prior chapters?
- **ครอบคลุมไหม (comprehensive?):** for the job to be done, what's missing? (For junior dev, recurring holes: auth/authorization depth, input-validation/SQLi/XSS, backend/integration testing against a real DB, server-data patterns, N+1 & indexes.)
- **ตื้นเขินเกินไปไหม (too shallow?):** is any chapter name-only — a topic mentioned but not usable after?
- **Can I get unstuck alone?** When my code breaks (not the book's), does the course equip me?
- **เรียนจบทำได้จริงไหม (can I actually DO it?):** the decisive question — simulate finishing and attempting the real task.

### Lens C — the ADVERSARY (code/fact correctness)
A skeptical expert proofreads every code/factual claim for things that are *actually wrong* and would mislead or break for a beginner: wrong/outdated API usage, missing imports/deps, false "output is X" comments, security holes, commands that don't run. Report file + exact quote + exact fix. This routinely finds real defects the author was confident about.

### Lens D — the LEAD / hiring manager (job-readiness)
**"Would I actually hire this course's graduate as a junior, and trust them with a real ticket?"** A lead checks *employability*: the non-code job, a credible portfolio + interview prep, scope matched to the junior bar.

**Read** `references/review-lenses-and-checklist.md` before this phase — full Lens D, the checklist, the review rules and the anti-patterns.

**Use as many lenses as the course's stakes warrant** — for a job-outcome course, run all four (learner → teacher → senior → lead), scored separately. The learner lens weights what the buyer feels; the lead lens weights whether the outcome is real.

**Output of Phase 5:** a ranked findings list (build-breakers → cliffs → shallow spots → inaccuracies → missing coverage → job-readiness gaps) and a blunt verdict on the North-Star question, with a score per lens. Be honest, not flattering — the user relies on this to know if the course truly works.

**Exit criteria:** a written verdict + a concrete fix list. (Passing = the loop can stop; failing = go to Phase 6.)

---

## Phase 6 — Close the gaps & iterate

**Goal:** turn the findings into a better file, in priority order.

**Fix order (highest leverage first):**
1. **Build-breakers** — anything that stops a learner cold (a project that won't run, a missing import, a wrong command). These waste the learner's trust the most (they blame themselves).
2. **Cliffs** — add the hand-holding chapter where people quit (environment setup + a real error-triage table is the classic one).
3. **Missing coverage** — add chapters for the job-critical holes the review found.
4. **Shallow spots** — deepen name-only topics into usable ones.
5. **Inaccuracies** — correct every false claim; make sample artifacts (resumes/READMEs) only claim what's taught.

Apply fixes by script: back up, assert each replacement's exact count, abort without writing on a mismatch (`references/big-course-assembly.md` before any renumber or reorder; `references/job-course-scope.md` for job-readiness gaps or a 400+ lesson path). Re-run the full validation gate. Re-run the relevant review lens. **Loop 5↔6 until the North-Star question is honestly "yes, if they build it."**

**Exit criteria:** every build-breaker and cliff resolved; validation green; the honest verdict is that a disciplined beginner who *does the work* reaches the end state.

---

## Phase 7 — Ship & record

**Steps**
1. Save the single HTML file to the user's chosen location when filesystem access exists; otherwise return it as an exportable artifact. Open it only when a browser tool is available.
2. Keep or export the build sources plus the `assemble` and `validate` scripts — future extensions inject into the shipped file; a lost build script means a fragile rebuild.
3. **Record extension notes** in available project memory or a companion file: artifact location/name, structure/chapter map, projects, how to extend it (inject, don't rebuild), known residual warts, and stats. Convert relative dates to absolute. If neither is available, include these notes in the hand-off.
4. Tell the user, honestly: what they can do now, the one determinant that's on them (they must *build*, not read), and any residual gaps you chose not to close yet.

**Read** `references/field-notes.md` before delivering.

**Exit criteria:** file opens and works for the user; extension notes recorded (memory, companion file, or hand-off); honest hand-off delivered.

---

## Reference index

The appendices live in these files. Open one only when its condition applies.

| Appendices | File | Read when |
|---|---|---|
| A component template · D SVG diagrams · E ทับศัพท์ · seams | `references/chapter-authoring.md` | Before the first chapter (Phase 3) |
| F Relational · G Console-Steel · sidebar spec | `references/house-templates.md` | Choosing the look (Phase 2) |
| sandbox spec · J sandboxes without a heavy runtime | `references/runnable-sandboxes.md` | Building or proving sandboxes (Phase 2) |
| B, I field notes | `references/field-notes.md` | Before assembly and shipping (Phases 4, 7) |
| injection · H module seams · K renumbering · M reordering | `references/big-course-assembly.md` | Modules, injection, renumber/reorder (Phases 4, 6) |
| Lens D · C checklist · anti-patterns · review v2 | `references/review-lenses-and-checklist.md` | Before every review (Phase 5) |
| N 0 → junior order · L 400+ lesson path | `references/job-course-scope.md` | Job-outcome course (Phases 1, 6) |
| O exam prep, bilingual, many authors | `references/exam-prep-and-bilingual.md` | Exam or bilingual course (Phase 0); many authors (Phase 3) |
