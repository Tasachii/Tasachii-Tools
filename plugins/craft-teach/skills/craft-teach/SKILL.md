---
name: craft-teach
description: Build a deep, interactive, single-file HTML course that takes a total beginner from zero to job-ready in a chosen skill (coding, SQL, chess, a craft — anything). Use whenever the user says '/craft-teach', 'craft teach', 'teach me X from zero', 'teach me', 'สอน X แบบจับมือทำ', 'สอนจาก 0', 'make a course/tutorial on X', 'สร้างคอร์ส', 'ทำคอร์ส', 'จนทำงานได้', 'high-schooler to junior', or asks to turn a topic into a hands-on learn-by-doing web course. The loop is (1) research the real skill tree, (2) design an interactive HTML vessel with runnable sandboxes + missions + quizzes, (3) author chapters to a strict template, (4) assemble + auto-validate, (5) review through independent lenses — LEARNER, TEACHER, senior ADVERSARY, and for job-outcome courses a hiring-LEAD (does it skip steps? too shallow? correct? can they actually DO it — and would a lead hire them?), (6) close gaps, (7) ship to a local file + record. Produces a self-contained offline HTML file (no CDN).
---

# craft-teach — Zero → Job-Ready, the Full Loop

Turn a topic into **one self-contained interactive HTML course** that a person with **zero background** can follow until they can *actually do the thing* — get the junior job, win the game, ship the project. Not a reading list. A hands-on gym.

> **Reference files are optional.** The house-template files named in Appendices F and G (paths under `~/Documents/Full Course by Tasachi`) are the author's own finished courses and are not shipped with this plugin. When a path is absent, build the template from the tokens and component spec written in that appendix — each appendix is self-contained.

## North Star (never lose this)

Judge every chapter by one question, in the learner's voice:

> **"I started knowing nothing. If I read this and do the exercises — can I actually do the job / build the project for real?"**

And the companion truth that shapes the whole design:

> **Reading ≠ ability. Watching someone swim ≠ swimming.** The course must *force doing* — runnable sandboxes, missions with no answer key, real projects built line-by-line. If a learner *can* passively read through and skip all practice, the course has already failed them.

## Operating principles

- **Depth over coverage-theater.** One concept truly understood + practiced beats ten name-dropped. But also: *no gaps* — chapter N may not assume anything not taught by N-1.
- **Every abstract idea earns its keep with a runnable example immediately after it.**
- **Explain the jargon.** The target reader is a smart beginner, not a peer. Every technical term gets a plain-language unpacking the first time.
- **Author and review are different people.** Never self-approve in the same pass. The review lens (Phase 5) is a separate lane — ideally a fresh subagent — because the author is blind to their own skipped steps and false claims. (In practice this catches real bugs: e.g., a testing chapter that uses `toBeInTheDocument()` without installing `@testing-library/jest-dom`, or a TS chapter claiming "all valid JS is valid TS" right after enabling `strict`.)
- **Ship something runnable every round.** Each iteration ends with a file that actually opens and works, even if incomplete.
- **Match the user's real constraints.** Default deliverable = a single offline HTML file saved to their machine (see Field Notes: artifact links may 404 for them; CDN is blocked by CSP). Confirm language (default = the user's language), stack, and the end-state job/task before building.

---

## The Full Loop (7 phases)

```
0 CONTRACT   → who/what/end-state + the lens question, locked
1 RESEARCH   → the real skill tree + the 3–5 projects that force integration
2 VESSEL     → the interactive HTML shell + component template + runtime
3 AUTHOR     → chapters to a strict template (parallel subagents if large)
4 ASSEMBLE   → concatenate, inject nav, set totals, escape; AUTO-VALIDATE
5 REVIEW     → TEACHER lens + LEARNER lens + adversarial code proofread (separate lane)
6 CLOSE GAPS → fix build-breakers → cliffs → depth; re-validate; loop until lens passes
7 SHIP       → save to local file(s), open, keep build scripts, record in memory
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

**Exit criteria:** you can state, in one sentence, "After this course a [start state] person will be able to [job to be done], proven by building [projects]." If you can't, interview the user (use AskUserQuestion for stack/scope forks).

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

**Exit criteria:** no chapter depends on a concept introduced later; every "job skill" from step 1 maps to at least one chapter; each project integrates a named span of chapters.

---

## Phase 2 — Design the vessel (interactive HTML)

**Goal:** a self-contained HTML shell with the interactive affordances that make *doing* possible, plus a **strict component template** every chapter obeys.

**The vessel is one HTML file** with inline CSS + JS. No external anything (CDN, fonts, images-by-URL) — a strict CSP blocks it and it must work fully offline. Embed assets as data URIs; inline the font as `@font-face` base64 only if truly needed.

**Interactive affordances (pick what the topic needs):**
- **Runnable sandboxes** — the single most important feature. Learners must *do the thing and see the result in the page*. For web: live HTML/CSS/JS via `<iframe srcdoc>`. For SQL: a small pure-JS SQL engine over a seeded in-memory DB (the DE/backend courses ship a hand-written engine supporting window/CTE/subquery/arithmetic + a themed seed dataset). **The "sandbox" generalizes past code** — for a non-code craft the interactive widget IS the sandbox: the chess course uses a playable board + puzzles-with-immediate-verdict as its "run and see", so a learner *makes the move* rather than reading about it. Whatever the skill, find the "run it yourself and get feedback" primitive and build it.
- **Quizzes** — check-understanding, answer revealed on click.
- **Missions** — hands-on tasks, each ending with **one "no answer key" challenge** (the struggle is where skill forms).
- **Persistent chapter sidebar (REQUIRED for any multi-chapter course — not optional).** A fixed left nav listing *every* chapter as a jump link, scrollspy-highlighting the current one, collapsing to a ☰ hamburger + off-canvas drawer + scrim on narrow screens. Without it a long single-file course is nearly unusable — the reader can't move between chapters or see where they are. Build it from the chapter id→title list (reuse an existing inline TOC's links if present); on desktop pin it left and shift content right (`@media(min-width:1080px){ body{padding-left:288px} }`), on mobile toggle an `.open` class. It's easy to forget — a course once shipped without one and had to retrofit it. Verify it exists in review.
- **Progress** — `localStorage` per-lesson checkboxes + a live `n/TOTAL` bar.
- **Projects** — a distinct visual block; built step-by-step ("every screw explained").

**Design quality:** load the `artifact-design` skill's calibration — a course deserves real typographic hierarchy, a chosen (not defaulted) palette, light+dark themes, and a subject-specific identity. Avoid the generic-AI look.

**Ship a strict component template** (see Appendix A). Every chapter is authored against it so assembly is mechanical and the look is uniform.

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

**Scaling to size (large courses):** author in parallel with subagents, each writing ONE chapter to the exact template (Appendix A) into its own file, given: the escaping rules, the component list, its chapter number + id, its content spec, and an instruction to READ one existing exemplar chapter first for tone. Then you (the orchestrator) assemble + validate. Keep authoring and reviewing in different passes.

**Resilience:** subagents can die mid-task (API/spend limits). Because each writes a *complete* file per atomic Write, a killed agent still leaves a usable (if un-polished) chapter — verify it's complete (ends with `</section>`, tags balanced) and proceed; don't block the whole build on one polish pass.

**Exit criteria:** every chapter file is a single valid `<section>`, correct id, balanced tags, code properly escaped, has ≥ the recipe's blocks.

---

## Phase 4 — Assemble & auto-validate (mechanical, scriptable)

**Goal:** one file, provably well-formed, built by an *abort-safe* script — never hand-edit a multi-MB file blindly.

**Assembly steps (script them):**
1. Concatenate shell + chapters in order into the sections container.
2. Inject the nav (one anchor per chapter, grouped) and set the progress `TOTAL`.
3. Replace any runtime placeholders (inline the engine, seed the DB).
4. Escape `<`, `>`, `&` as `&lt; &gt; &amp;` inside every `<pre><code>` and `<textarea>` — raw `<`/`>` there breaks rendering.

**Injecting into an already-validated big file** (adding chapters later): prefer surgical injection into the shipped file over a full rebuild you can't reproduce. Do it with a script that **asserts an exact expected count for every string replacement** and **aborts without writing if any count is off** (build in memory → assert all → back up → write). Count-asserted edits are how you safely touch a 2MB file.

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

**Goal:** an honest verdict on whether a real beginner reaches the end state — from two lenses plus an adversary. **Run this as a separate pass** (fresh subagent(s) preferred; the author cannot see their own gaps).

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
The lens the *buyer* ultimately cares about, and distinct from the senior's "is the code correct": **"would I actually hire this course's graduate as a junior, and trust them with a real ticket?"** A senior checks correctness; a lead checks *employability*. It catches what the other three miss because they're all looking at the material, not the job:
- **The non-code job.** Working in a team, reading someone else's code/pipeline, code review, on-call/incidents, debugging production, cost awareness, data governance, stakeholder communication. A course can be technically flawless and still produce someone unhireable because it only ever taught greenfield solo coding.
- **Credible portfolio + interview prep.** Does it yield *demonstrable* projects and prepare for the real interview shape (system design, SQL/live-coding rounds, behavioral)? A portfolio of toy exercises won't pass a screen.
- **Scope & priorities for the bar.** Is the depth/breakdown right for the actual junior bar, or over-invested in exotic topics while under-investing in the boring things every junior is handed day one?
Run this lens especially for career/job-outcome courses. It reliably surfaces gaps that read as "complete" to a learner but as "not ready" to a hiring manager.

**Use as many lenses as the course's stakes warrant** — for a job-outcome course, run all four (learner → teacher → senior → lead), each a separate fresh subagent, scored independently. The learner lens weights what the buyer feels; the lead lens weights whether the outcome is real.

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

Apply fixes with the same count-asserted, abort-safe scripting from Phase 4. Re-run the full validation gate. Re-run the relevant review lens. **Loop 5↔6 until the North-Star question is honestly "yes, if they build it."**

**Exit criteria:** every build-breaker and cliff resolved; validation green; the honest verdict is that a disciplined beginner who *does the work* reaches the end state.

---

## Phase 7 — Ship & record

**Steps**
1. Save the single HTML file to the user's real location (default: their Downloads, plus a copy in Documents). Open it in the browser.
2. Keep the build sources + the `assemble` and `validate` scripts alongside — future extensions inject into the shipped file; a lost build script means a fragile rebuild.
3. **Record in memory** (project note): artifact path(s), structure/chapter map, the projects, how to extend it (inject, don't rebuild), known residual warts, and the stats. Convert relative dates to absolute.
4. Tell the user, honestly: what they can do now, the one determinant that's on them (they must *build*, not read), and any residual gaps you chose not to close yet.

**Exit criteria:** file opens and works for the user; memory updated; honest hand-off delivered.

---

## Appendix A — Component template (author to this exactly)

```html
<section class="lesson" id="lNN">
  <div class="lesson-head">
    <p class="eyebrow">บทที่ NN · GROUP</p>
    <h2>TITLE</h2>
  </div>
  <p>WHY this matters (1 para)</p>

  <h3>heading</h3>
  <p>short theory</p>
  <pre><code>// code — escape &lt; &gt; &amp; ALWAYS</code></pre>

  <div class="note"><p><strong>label:</strong> helpful tip</p></div>
  <div class="warnbox"><p><strong>label:</strong> common mistake / gotcha</p></div>

  <div class="step-head"><span class="step-no">1</span><h3>step</h3></div>
  <details class="explain"><summary>explain each part</summary><div class="ex-body"><p>…</p></div></details>
  <div class="tbl-wrap"><table class="doc"><tr><th>..</th><th>..</th></tr><tr><td>..</td><td>..</td></tr></table></div>

  <!-- runnable: web playground / SQL sandbox / interactive widget goes here -->

  <div class="project"><div class="project-inner"><span class="project-badge">🎯 Project N</span><h3>name</h3><p class="goal"><strong>เป้าหมาย:</strong> … <strong>ได้ทักษะ:</strong> …</p></div></div>

  <div class="mission"><p class="mission-t">ภารกิจบทที่ NN — ทำจริง</p>
    <ol><li>…</li><li>…</li><li>โจทย์ยาก (ไม่มีเฉลย): …</li></ol></div>

  <div class="quiz" data-answer="b">
    <span class="quiz-tag">เช็กความเข้าใจ</span>
    <p class="quiz-q">question?</p>
    <button class="quiz-opt" data-k="a" type="button">…</button>
    <button class="quiz-opt" data-k="b" type="button">… (correct)</button>
    <button class="quiz-opt" data-k="c" type="button">…</button>
    <p class="quiz-ex" hidden><strong>ถูกต้อง!</strong> explanation</p>
  </div>

  <label class="done-box"><input type="checkbox" data-lesson="NN"><span>เรียนจบบทที่ NN<small>skills gained</small></span></label>
</section>
```
Rules: exactly one `<section>`; `data-answer` matches a real `data-k`; `quiz-ex` starts `hidden`; done-box `data-lesson` == chapter number; escape all code.

## Appendix B — Field notes (hard-won gotchas)

- **CSP blocks external hosts.** No CDN-hosted scripts, styles, fonts, or images, no fetch. Inline everything. Test offline.
- **User may prefer the local file** — hosted artifact links can 404 for them. Default to saving a real file to Downloads + Documents.
- **Escaping is the #1 rendering bug.** Any raw `<`/`>` inside `<pre><code>`/`<textarea>` breaks the page. Auto-check for it every build.
- **Multi-byte size math.** Thai/CJK ≈ 3 bytes/char; `len(string)` counts chars, not bytes — verify byte size on disk against any size target.
- **Never hand-edit a multi-MB file free-hand.** Use count-asserted, abort-safe scripts (assert every replacement count; abort without writing on mismatch; back up first).
- **Subagents die (spend/API limits).** Atomic Writes mean a killed author still left a complete file — validate and continue; don't lose the build to one agent.
- **Framework APIs drift.** Verify version-specific syntax against current docs; the same wrong pattern often repeats across chapters — fix all occurrences.
- **Consistency across chapters.** Watch for a concept taught one way early and another way later (e.g., two different auth library versions). Reconcile or the learner is confused.

## Appendix C — The review checklist (run every course through this)

Teacher: ☐ persistent chapter sidebar present ☐ ordering sound ☐ zero skipped steps ☐ cliffs have hand-holding ☐ momentum/quick-wins ☐ assessments measure the skill ☐ no sample artifact claims un-taught skills
Learner: ☐ intelligible from priors only ☐ comprehensive for the job ☐ nothing name-only/too shallow ☐ can self-unstick ☐ **can actually DO the task after finishing**
Adversary: ☐ every code snippet runs ☐ deps/imports present ☐ output-claims true ☐ no security holes ☐ commands correct
Lead / hiring manager (job-outcome courses): ☐ teaches the non-code job (team, code review, on-call, cost, governance, comms) ☐ portfolio is credible & demonstrable ☐ prepares for the real interview shape ☐ scope/depth matches the actual junior bar ☐ **would I hire this graduate for a real ticket**
Assembly (multi-module courses): ☐ lesson numbers monotonic + zero duplicate in reading order ☐ every prose cross-ref points to a valid lesson ☐ stable keys (`data-key`/localStorage) unchanged by any renumber ☐ structural counts (quiz/sandbox/termbox/anchors) identical before/after a mechanical edit

## Anti-patterns (do not ship these)

- Passive-readable course with skippable practice (learner reads, learns nothing).
- Coverage theater: many topics named, none usable.
- Self-approval: author reviews own work in the same pass.
- Flattering review: telling the user it's great when a beginner would hit a wall in chapter 3.
- Sample resumes/READMEs bragging about skills the course never taught.
- Hand-editing the giant file without count assertions.

---

## Appendix D — Inline SVG diagrams (theme-aware, parser-safe)

A course that is all text + code + tables is hard to *get* for visual concepts (system layers, request/response, data relationships, pipelines). **Zero diagrams is a red flag — check for it in review.** The CSP blocks external images, so draw diagrams as **inline SVG** styled through the course's own CSS variables so they adapt to light/dark automatically.

- Style SVG shapes with CSS classes (not presentation attributes) so `var(--accent)` resolves: `.fig .n{fill:var(--accent-soft);stroke:var(--accent)}`, `.fig .t{fill:var(--ink);text-anchor:middle}`.
- **Self-close every leaf element** (`<rect/>`, `<path/>`, `<line/>`, `<circle/>`) so an HTML tag-balance validator treats them as void and stays balanced.
- Generate with tiny helpers — a `box(x,y,w,h,title,sub)` and a `harrow(x1,x2,y)` that draws a line + a triangle head. Hand-writing SVG coordinates invites errors.
- One short label goes *inside* the SVG; the full explanation goes in `<figcaption>` (HTML wraps; SVG text does not).
- Highest-value spots: system layers, request/response cycle, data relationships, auth flow, deploy pipeline — and **the seams between parts** (below).

## Teach the SEAMS, not just the parts

Learners grasp each part in isolation but get lost at the **handoffs** — frontend↔backend, client↔server, service↔service. For any multi-part system add an explicit **round-trip explainer**: one diagram of the full cycle + the code from **both sides shown paired** (e.g. the client `fetch('/api/x')` next to the `route.js` handler it hits) + the 2–3 invariants of the seam ("the frontend never touches the DB directly; they speak JSON; the URL path is the meeting point"). The seams are where real understanding — and real bugs — live.

## Review, v2 — learner-first, and again after fixes

- **Order the lenses learner → teacher → senior, and score each separately.** The learner lens weights what the buyer actually cares about (hands-on, examples, "can I do it"); the senior lens is harshest on correctness and gaps. A per-lens score + composite is more honest than one number.
- **A fresh independent reader catches what the author's own proofread missed.** Real case: after a full senior proofread *and* fixes, an independent cold-reader still found real defects — a test example missing its `@testing-library/jest-dom` dependency (so `toBeInTheDocument()` throws), a "valid JS = valid TS" claim that contradicts the same chapter's `strict` mode, a duplicated `.env` line. **Run the review at least once more after fixing, with genuinely fresh eyes** (a new subagent, not the author).
- **Teaching-integrity is a hard rule:** grep the sample artifacts (resumes, READMEs, "what you built" claims) against what the course actually teaches. A sample that brags about "integration tests" or "JWT auth" the course never covers is lying to the learner — cut the claim or teach the skill.
- **Fixes shift line numbers and can reveal new seams** — re-run the full validation gate + the relevant lens after every fix batch; never assume a fix was isolated.

---

## Appendix F — House template A: the "Relational" style (default; backend / full-stack / general)

> The house styles form a small **template library — pick ONE per course.** **A = "Relational"** (this section, warm petrol+honey, system fonts) for backend / full-stack / general. **B = "Console-Steel"** (Appendix G, cool steel+amber, embedded IBM Plex fonts) for data / infra / DevOps courses. Same component + a11y contract; they differ only in palette and font delivery.

The user's preferred general course look (from the Backend & SQL Masterclass). Reuse this design system for every course unless the user says otherwise. Reference files: `~/Documents/Full Course by Tasachi/Backend & SQL — Masterclass.html` and the Python-course skeleton `~/Documents/python-fullstack-course/dist/course-SKELETON.html`.

**Identity:** petrol/teal ink + honey accent on porcelain; dark "console" panels for code. Calm, technical, Thai-first. Full light + dark (via `@media (prefers-color-scheme)` **and** `:root[data-theme=...]` override — toggle must win both directions).

**Tokens (CSS custom properties):** `--bg #F3F4F1` · `--raised #FFF` · `--ink #14262A` · `--soft #566A6E` · `--line #DDE1DA` · `--accent #0E7A6E` (petrol) · `--accent-2 #0B5E55` · `--accent-soft #E1F0ED` · `--honey #B57A17` · `--honey-soft #F7ECD6` · `--ok #2F7D4F` · `--err #B4443B` · console `#0C1B1E` / ink `#D6E5E3` / key `#6FD3C4` / str `#E0B15E`. (Dark set flips bg→`#0B1618`, raised→`#10211F`, accent→`#4FC7B6`, honey→`#D9A84A`, etc.)

**Type (Thai-first — this is what fixes Thai rendering):** body `"Sukhumvit Set","Noto Sans Thai","Leelawadee UI","Thonburi",system-ui,sans-serif`, **17px / line-height 1.85**; mono `ui-monospace,"SF Mono","Cascadia Code",Menlo,Consolas,monospace`. Do NOT use a serif display face for Thai headings (it falls back ugly) — headings are bold sans; use **mono for eyebrows / file names / code chips**. CSP blocks font CDNs → rely on this system stack (no @font-face needed).

**Layout:** `.app` = `grid 300px sidebar + 1fr main`. Sidebar sticky full-height `.side` (white raised): brand (mono chip like `SELECT *` / `def senior()` + name+subtitle) → progress (label + track + gradient fill) → grouped nav → `.side-tip`. Main `.wrap` max-width ~800–820px centered. **Mobile ≤960px:** sidebar becomes off-canvas drawer (`.side.open`) with `.topbar` (☰) + `.scrim`.

**Nav:** group labels `.grp` (honey, uppercase, mono, letter-spaced) + links with a `.num` chip (mono, rounded); done state fills the num with `--accent`. For big courses, wrap each file in a collapsible `<details class="navfile">`.

**Hero:** mono `.eyebrow` (honey, uppercase) → `h1` with `<em>` colored `--accent` for the key phrase → `.lede` (~46–52ch) → `.hero-note` pill (honey-soft) → optional `.pillars` row (3 cards, each a mono `.tag` + h4 + soft p) to orient the learner.

**Component set (class names to author against):** `.note` (accent left-border) · `.warnbox` (err) · `.applybox` (honey) · `.mission` (honey dashed) · `.quiz` (`.quiz-opt` → `.right`/`.wrong`, `.solved` **locks options + dims non-answers**, `.quiz-ex`) · `.codepad` (dark console head + "คัดลอกไป IDE"/run button, `pre` body, `.expect`) · `.sqlpad` + `table.rs` for live SQL · `.schema`/`.schema-tbl` for DB reference · `.done-box` (big checkbox, persists) · `.step-head`+`.step-no` · `.pillar` · `table.doc` (`.tbl-wrap`) · `details.dd`/`.explain` · `.roadmap`.

**A11y baseline (bake in every build):** `skip-link` to main · progress track `role="progressbar"` + live `aria-valuenow` · theme toggle `aria-pressed` · **dual-encode state, never color-only** (done = accent fill **and** a `✓` tick) · quiz `.solved` locks + a `role="status"` toast · honor `prefers-reduced-motion`.

## Appendix E — Language: prefer ทับศัพท์ (keep tech terms in English)

Write the prose in Thai, but **keep technical terms in English (ทับศัพท์) — do not translate them to Thai.** Say `function`, `variable`, `loop`, `array`, `dictionary`, `class`, `inheritance`, `query`, `index`, `transaction`, `deploy`, `commit`, `request/response`, `dependency`, `endpoint` — as the English word, not a Thai calque.

- **Why:** it matches how Thai developers actually talk, and it's the form the learner will meet in real docs, error messages, Google searches, code, and interviews. A Thai-translated term teaches a word they'll never see again.
- **Still unpack the jargon the first time** in plain Thai (one line: "`immutable` = แก้ค่าไม่ได้"), but the **term itself stays English** from then on.
- Applies to lesson text, headings, quiz, missions, and chapter titles. Keep only genuinely Thai connective/explanatory language in Thai. When unsure whether to translate a term — don't; keep it English.

## Appendix G — House template B: "Console-Steel" (Data Engineer course)

Template B of the library (see Appendix F for A). Use **Console-Steel** for data / infra / DevOps-flavored courses — it reads more "terminal + engineering dashboard". Thai-first, full light/dark, same component + a11y contract as Relational; differs in palette + font delivery. Source: `~/Documents/Full Course by Tasachi/Data Engineer — Full Course.html` and `~/Downloads/de-course/assets/course.css`.

**Identity:** steel-blue structure + amber accent on cool paper; near-black code consoles. Cooler / more "engineering" than Relational's warm petrol+honey.

**Tokens — light:** `--paper #F2F5F8` (bg) · `--surface #FFF` · `--surface2 #E9EEF2` · `--ink #17222F` · `--muted #55677C` · `--line #D6DEE6` · `--accent #C97407` (amber) / `--accent-soft #F8E9D2` · `--steel #2F5E8E` / `--steel-soft #DEEAF5` · `--ok #1F8A5B` / `--ok-soft #DCF0E6` · console `--code-bg #0F1722` / `--code-ink #D7E2EF` / `--code-line #233246`.

**Tokens — dark:** `--paper #0B111B` · `--surface #121B29` · `--surface2 #1A2536` · `--ink #DCE5EF` · `--muted #8CA0B6` · `--line #243349` · `--accent #F0A93B` / `--accent-soft #33270F` · `--steel #7FB0DF` / `--steel-soft #16283C` · `--ok #46C388` / `--ok-soft #0F2C1F` · `--code-bg #0D1522`.

**Type (the defining difference from Relational):** body **IBM Plex Sans Thai**, code **IBM Plex Mono** — **embedded as woff2 `data:` URIs via `@font-face`** (CSP-safe; do NOT link a CDN). Body stack `'IBM Plex Sans Thai',-apple-system,'Sukhumvit Set','Leelawadee UI',sans-serif` ~17px; headings bold sans (no serif). This buys a consistent look across machines that the system-font Relational template trades away for zero font weight.

**Level chips (signature component):** every lesson tagged `BASIC / INTERMEDIATE / ADVANCED / REAL WORLD` via `.chip`/`.level` pills (radius 999px) — learners use them to gauge difficulty.

**Layout / components:** same contract as Relational — sticky sidebar + progress + collapsible lessons (`.level-head`/`.level-num`/`.level-goal`/`.level-intro`), `.quiz` with `data-ok`, `.done-box` persisted to localStorage (this course's key was `dec2-progress`; namespace per course). Radii 10–14px, pill 999px. Ships either as a **multi-page site** (index hub + `chXX-*.html` + shared `course.css` + `course.js` in an `assets` folder) or a **single self-contained HTML** (user's current preference — inline everything, one file in `~/Downloads`).

**A11y:** same baseline as Appendix F — skip-link, `role="progressbar"`, `aria-pressed` toggle, dual-encoded done state (not color-only), honor `prefers-reduced-motion`.

## Appendix H — Assembling a big course from independent modules (the seam defects)

Large courses (400+ lessons) get authored as **independent modules** and concatenated. The modules are individually excellent and *still* the assembled whole is broken — because the defects live **only at the seams**, invisible until you read the full file end-to-end. This is the analogue of "teach the seams" for the *build*: validate the assembled artifact as its own thing, not just each part. Hard-won from finishing the DE course (23 modules → one 5.4 MB file):

- **Numbering collides & goes non-monotonic.** Each module numbers its own lessons `X.Y` against the top-level slot it *imagined* it would sit in. Assembled, you get **duplicate numbers** (two different "3.1") and a reading order that jumps `5.6 → 3.1 → 7.1` — deeply confusing when scrolled linearly, even though each module looks fine alone. **Detect it** by dumping the leading number token of every lesson *in document order* and asserting monotonic-major + zero duplicate `(major.minor)`. **Fix it** by renumbering to `Part.Lesson` where Part = the containing top-level section's ordinal *in reading order* and Lesson counts sequentially within it.
- **Decouple display number from anchor id.** If nav/TOC links target `#L123` (a stable id) rather than the visible "3.1", you can renumber the *display* freely without breaking a single link. Design it that way from the start so numbering stays malleable forever.
- **Cross-references are built on the OLD numbers — and old numbers are ambiguous.** Prose like "ตามที่เรียนในบท 6.15" references a lesson by its old number, but old numbers *repeat across modules*, so "บท 3.6" is genuinely ambiguous. Naïve find-replace corrupts them. **Resolve each reference to the NEAREST lesson (by document position) that carried that old number** — authors almost always cite a nearby lesson, so proximity is right ~all the time. And handle **multi-target refs** ("บท 9.15, 9.5", "บท 18.40 + 24.8", "บท 12.38-17.9"): a single trigger word (`บท`) is followed by a *chain* of numbers separated by `, + / -` — remap every number in the chain, not just the first, or the tail keeps stale (now-wrong) numbers.
- **Never let a renumber touch the stable keys.** `data-key` / `data-lesson` / the `localStorage` progress keys are the learner's saved progress — renumber the *visible label* and the done-box *text*, but keep the key byte-identical, or every learner's checkmarks vanish. After any such edit, assert the key count and the sandbox/quiz/termbox counts are **unchanged** (only numbers changed); the display-number places that must stay in sync are three per lesson — the `<summary>`, the done-box recap label, and the mini-TOC link text.
- **Metrics mislead about "terseness."** A density proxy (paragraphs-per-lesson) flagged a module as "terse" that was actually excellent — it just taught with `<ul>/<ol>` lists instead of `<p>`. **Judge terse-vs-taught by reading, never by a proxy count.** Use metrics only to *triage what to read*, never as the verdict.
- **Do the whole mutation as span-collection applied once**, not sequential regex passes — collect every `(start, end, replacement)` on the original string, assert no overlaps, apply in one pass. Sequential `.sub()` calls drift offsets and silently corrupt. Back up first; diff structural counts (quiz/sandbox/termbox/keys/anchors) before vs after and require every count identical except the intended change.

## Appendix I — Field notes v2 (from finishing DE + Full-Stack + Chess + Backend)

- **The assembled course is a distinct artifact.** Re-run the full validation gate + a linear read-through *after concatenation*; seam defects (numbering, cross-refs, difficulty whiplash between modules) exist nowhere in the parts.
- **A course-wide glossary + inline term boxes is a retention multiplier.** The DE course ships ~480 glossary terms plus per-lesson `termbox` (term + plain-Thai unpack + example); the glossary doubles as a searchable index. Namespace the glossary anchors so they survive renumbering.
- **Course-wide difficulty chips pay off** (`BASIC/INTERMEDIATE/ADVANCED/REAL WORLD`) — learners self-pace, and in review they make an out-of-order difficulty curve visible at a glance.
- **Front/back matter deserves letters, not numbers.** Setup (`S.x`), appendix/drills (`A.x`), capstone steps (`ขั้น N`), projects (`โปรเจค N`), glossary (`หมวด`) read better as clearly-labeled non-numeric sections — keep them out of the `Part.Lesson` sequence so the numbered spine stays clean.
- **Capstone + "N real projects" is the employability engine** (Lens D). The single highest-value block is the hand-held, every-line-explained end-to-end project the learner can put on a portfolio — protect and deepen it over adding more theory chapters.

## Appendix J — Runnable sandboxes without a heavyweight runtime (and how to prove they run)

The #1 differentiator is *in-page execution* — but the obvious runtimes are too heavy for a CSP-blocked offline single file. What actually works (from the DE course):

- **SQL: hand-write a tiny teaching engine in pure JS** (~900 lines: tokenizer → `parseSelect` → `execSelect` over a seeded in-memory dataset). It covers SELECT/WHERE/JOIN/GROUP BY/HAVING/ORDER BY/LIMIT/subquery/CTE/window/arithmetic/COALESCE — enough to *teach*. No `sql.js` WASM needed. Ship one themed seed dataset (a "coffee-shop" with deliberate traps: a NULL city, a guest order, a refund, a customer who never ordered) and reuse it across every SQL chapter so the learner builds on one mental model.
- **Python: embed Skulpt (~0.95 MB), NOT Pyodide (~10 MB).** Pyodide is infeasible to inline offline (bloats the file 3×). Skulpt runs **pure-Python stdlib** (print, f-strings, loops, functions, lists/dicts/comprehensions, str methods) — exactly the beginner tier where drop-off is highest. `import pandas`/`numpy`/`requests` do NOT exist in Skulpt — keep pandas/PySpark examples as copy-paste (they need a real env anyway; that's *correct*, not a gap). Inline the two Skulpt scripts + a ~15-line runtime that wires any `.py-run` button.
- **The "sandbox" generalizes past code** — a playable chessboard + puzzles-with-verdict is the chess course's engine. Whatever the skill, find the "do it and get feedback" primitive.
- **PROVE every sandbox runs — headless, against the real engine.** Write a node verifier that extracts every sandbox's code and executes it: `verify_sql_boxes.js` (load the inlined engine + seed, run each query) and `verify_pyboxes.js` (load Skulpt in node, run each `.py-in`). "It renders" is not "it runs." Agents authoring sandbox content **will** exceed a hand-engine's subset (e.g. `COUNT(DISTINCT)`, a nested derived table) — the verifier catches it and you send them back with the exact failures. Re-run after every edit that could touch a box.
- **The engine must obey what the course teaches.** Real bug found late: the SQL engine's `!=`/`<>`/`=` ignored NULL 3-valued logic, so `WHERE city != 'Bangkok'` returned the NULL-city row — directly contradicting the lesson titled "NULL compared to anything is UNKNOWN." A curious learner who types `!=` sees the engine refute the lesson. When you build a teaching engine, its semantics must match the *correct* behavior you teach, especially the edge cases the course makes a point of.

## Appendix K — Renumbering, consolidation & label-sync (the operations that bite twice)

Extends Appendix H with what only showed up under a real 480→437-lesson revision:

- **Lesson major should equal the chapter's *displayed* number** ("บทที่ 8" → its lessons are `8.x`). A first pass numbered by reading-order-ordinal (counting front matter as Parts 1,2,3) and produced a NEW desync — the header said "บทที่ 8" while lessons showed `13.x`, then `11.x`. Align lesson-major to the canonical chapter number; it also keeps chapter-level prose ("ในบทที่ 8") valid.
- **The ~2× duplicate-track defect is pervasive and easy to under-count.** Modules assembled from two source versions teach the same topic twice (a short overview pass + a fuller from-scratch pass), often with a stranded mid-chapter "จบบทที่ N" checkpoint at the seam. The first sweep found it in 4 chapters; a later full read found 2 MORE (6 total). Don't stop at the obvious ones — a fresh reader/QA lens per chapter is what finds them all. **Consolidate** by keeping the fuller pass, folding in only the genuinely-unique lessons from the short pass, and *moving the stranded checkpoint to the true end*.
- **Reordering lessons leaves dangling cross-refs that a proximity-remapper will "confirm" wrong.** Moving Idempotency from `4.5`→`4.9` left 8 prose refs saying "บท 4.5" — which now points to *Pagination*. A remapper keyed on the current number happily resolves "4.5" to the new 4.5. After ANY reorder, re-scan every numbered cross-ref against *what that number now is*, not against proximity.
- **Numbers hide in many label formats — sync ALL of them, per lesson.** The same lesson number appears in: `<summary>`, done-row (two variants: `จบบทเรียน X.Y` *and* `บทเรียน X.Y เสร็จ`), practice tag (`โจทย์ฝึก X.Y`), chapter eyebrow (`บทที่ N`), mini-TOC text, and prose (`บท X.Y`, `บทเรียน X.Y`). A renumber that fixes only `จบบทเรียน` leaves the rest stale (found ~44). **Self-referential** labels (the lesson's own done-row/practice) must match the summary; **cross-references** (in prose) point elsewhere and must NOT be touched. Distinguish by location, sync the self-labels, then verify every *remaining* mismatch is a legitimate prose cross-ref before declaring done.
- **Concatenate-merge is not merge.** Consolidating two lessons by stacking them in one `<details>` leaves doubled intro + two "Checkpoint" quizzes + two done-rows in one lesson — a quality regression a senior reviewer will catch. Truly interleave: one intro, union of unique examples/quizzes, ONE checkpoint, ONE done-row.
- **Re-QA after every fix batch — it finds NEW issues *and* the regressions your fixes introduced.** Each round surfaced defects the previous missed (the 2 extra dup chapters) AND ones the fixes created (the 4.5→4.9 dangle, the double-checkpoints). Treat your own fix pass as untrusted; review it fresh.
- **Stated counts drift with every edit.** The hero/roadmap "N บทเรียน" goes stale on every dedup/add — re-derive and fix it (and don't confuse "480 บท" *lessons* with "480 คำ" *glossary terms*: same number, different meaning). And the multi-byte trap is real even to someone who wrote the warning: a script printing `len(str)` shows *characters* (Thai ≈ 3 bytes/char) — a 5.35 MB file reads as "3.37M" and looks like catastrophic data loss. Check bytes on disk.
- **The safe-edit toolchain for a multi-MB file** — a set of tiny idempotent scripts, each run with backup + count-assert + a headless verify after: `extract-fragment → escape-fix` (re-escape raw `<>&` inside `<pre>`, protecting `<span>`/entities) `→ validate` (balance, ends `</section>`, keys present) `→ reinject` (count-asserted splice + global tag-balance assert) `→ renumber → regen per-chapter TOC → sync-labels → verify-sql/py`. Never hand-edit the giant file; never apply without asserting the exact expected replacement count.
- **Parallelize content work over extracted fragments.** For per-chapter consolidation/authoring, extract each chapter to its own file and hand it to a parallel subagent (separate files = zero write-conflict); the orchestrator reinjects sequentially and verifies each. Note: a background agent's *final message is truncated in the completion notification* — instruct it to send the full report via a message to the main thread, or resume it and re-request.

## Appendix L — Scaling the learner's path in a huge course (400+ lessons)

- **A roadmap page is the single cheapest high-impact add.** A 12–16 week schedule (mapped to Parts, with a weekly project milestone) + an explicit **"minimum viable path to first job"** (the ordered subset that gets hired fastest, naming what to *skip* first pass) + an anti-quit note ("ship before you polish; stuck >2 days → skip and return"). It directly counters the "480 lessons, I'll never finish" drop-off.
- **Tag the deep-dives OPTIONAL where the learner meets them.** A one-line "OPTIONAL — เก็บหลังได้งาน, ข้ามรอบแรกได้" banner at the head of the heavy chapters (distributed-systems theory, Databricks, bonus/DS-ML) matches the roadmap's advice at the point of contact. **But if the roadmap promises per-lesson CORE/OPTIONAL badges, they must actually render** — don't advertise UI you didn't build; either add the badges or reword the promise to point at the banners you did add.
- **Job-readiness is a distinct lane a pure-tech course skips** (Lens D): a *timed* mock interview (not a question bank) with a self-scoring rubric; team rituals (ticket lifecycle, PR review, standup); an "inherit a broken pipeline with a planted bug" debug exercise; and a capstone that becomes a **real public repo + live deploy** (a checkable artifact) using the stack the course actually taught (dbt + a real warehouse, a Dockerfile, one DQ test in CI) — not a toy cron script.

## Appendix M — Reordering a live course, cross-ref hygiene, and the QA-READ imperative (Backend build, hardest-won)

The single most expensive lesson of the whole effort: **structural validation is necessary but NOT sufficient — you must QA-READ the actual content.** I shipped ~15 agent-authored lessons verifying only balance/counts/ids; a 4-lens QA that *read the words and ran the code* then found: a Dockerfile whose inline comments break `docker build`, a static "output: 4 days" that the runnable sandbox prints as 3, JS lessons claiming "we already learned SQL" (false after a reorder), and stale cross-references everywhere. None of these are visible to a tag-balance check. **Always run at least one lens that reads the prose and executes the code; treat green structural checks as "not broken," never as "correct."**

- **Reordering is a CONTENT operation, not a renumber.** Moving a block (e.g. JS before SQL) silently breaks: (1) prose that assumes the old order ("ที่ผ่านมาเราเรียน SQL มาแล้ว" — now a forward-reference); (2) seam transitions ("พร้อมลุย Express!" when the next lesson is now SQL); (3) orphan cross-*course* refs ("go do the web course first" when this course now teaches that); (4) a redundant re-introduction (two "what is backend" lessons). After any reorder, re-read every SEAM (last-para→next-intro at each boundary) and rewrite the transitions — a script can't do this part.
- **Lesson numbers hide in FAR more places than you think.** Beyond `<summary>`, `id`, `data-lesson`, and mini-TOC: the **done-box label** (multiple phrasings — "จบบทที่ N", "เรียนจบบทที่ N"), **practice tags**, **bare "บท N"** (no "ที่"), **numbers inside `<td>` cells** (a capstone "skills used" table, a roadmap build-map), the **hero subtitle count** ("25 บท"), and the **roadmap header badges** ("SQL · บท 3–8"). A remap that only fixes `บทที่ N` leaves all the rest stale — and reviewers (learner AND lead, independently) will flag the exact same stale capstone/roadmap tables. Grep every form; the header + capstone tables are the first and last things a learner sees, so their staleness reads as "sloppy" loudest.
- **Reassemble-by-explicit-order beats piecewise shifts** for a big reorder: extract every `<section class="lesson">` into a dict, define the target order + an old→new map, remap each section atomically, sort by new id, concatenate, then REGENERATE the nav from the new order. One clean pass. Insertions in the middle are the same map with a shift — but remember the map must also rewrite the bare-number table cells (they don't match a `บทที่ N` pattern).
- **Number-remap collisions need two-phase placeholders.** When a source value equals another's target (29→30 while 30→31, or 34→35 while 35→36), a sequential replace double-applies. Replace each source cell with a unique token first, then tokens→final; or use a single function-sub that reads the original. And **scope the replace to the specific table** — bare `<td>30</td>` also appears in unrelated tables.
- **An escaper must protect `<code>`, not just `<span>`.** My `<pre>`-escaper protected `<span>`/`<br>` but not `<code>`; run on lessons that used `<pre><code>…</code></pre>`, it turned the `<code>` *tags* into visible literal text (`&lt;code&gt;`) in ~25 blocks across 2 lessons. Only a reader caught it. Protect every legitimate inline tag your template uses (`code`, `span`, `br`, `a`) before escaping raw `<>&`; and prefer sandboxes/codepads that put code directly in `<pre>` (no nested `<code>`) so there's less to protect.
- **Re-QA after fixing finds the regressions your fixes introduced** (the escaped-`<code>` bug and the stale insert-shifted tables were both born from *my* fixes). Budget a second read-through after every fix batch; the loop isn't done at "applied," it's done at "re-read clean."

## Appendix N — Pedagogical order & scope for "0 → junior <role>" (from the Backend course)

- **Teach the language before the domain that uses it.** SQL-first is fine for a data/backend course (declarative, beginner-friendly, instant sandbox feedback), but a real **programming-language foundation** (e.g. JavaScript from zero, *including async/await + modules* since every DB/HTTP call is async) must come before the framework code that assumes it. A single "refresher" lesson is not enough for a true zero learner — build a proper 5–7 lesson from-0 language module.
- **The runnable-sandbox line, by domain:** SQL → a hand-written pure-JS engine; language basics (Python/JS) → a light in-browser interpreter (Skulpt for Python); but a **web framework/server (Node/Express + a real DB) is NOT runnable in-browser offline** — same class as pandas/Pyodide. Don't fake it: teach copy-run-locally, and make the **install-the-real-database lesson** first-class. The #1 beginner cliff there is installing Postgres with credentials that MATCH the app's `DATABASE_URL` — a dedicated step-by-step setup lesson (both OS + a cloud fallback like Neon + an error→cause table for ECONNREFUSED/auth-failed/db-missing) is the fix, and its `.env` example must use the exact same db name the rest of the course uses.
- **A Lead lens catches market-currency gaps a Senior lens won't.** For a Node course in 2026 the biggest single hire-blocker was *no TypeScript*; the right fix is an **appendix that converts the course's own project to TS** (typed Request/Response, `z.infer<typeof schema>` as the single source of truth for DTO+validation, typed `pool.query<T>`), not a from-scratch TS course.
- **A spec-only capstone stalls beginners — give a starter kit, keep the no-answer-key spirit.** Provide the scaffolding (DDL for the tables, seed data, folder tree, one integration-test stub that already encodes the acceptance criteria like an IDOR-403 check), so the learner builds *logic and security* on a running skeleton instead of stalling on project setup — while the graded checklist stays "do it yourself."

## Appendix O — Exam-prep variant, bilingual EN/TH, and orchestrating a 15-agent build (KE midterm course, Sep 13 2026)

The KE (ontology/OWL/Protégé/SPARQL) midterm course was built in one session with 7 chapter authors + 4 question-bank authors + 3 reviewers running in parallel. What generalises:

**Contract for an EXAM course is the exam shape, not the topic.** Read the past papers first and write `EXAM_NOTES.md`: every question type → points/time → the verified model answer → `[CORRECTION]` flags where the student's draft key is wrong (there were ~10). Every chapter and every question must trace to a line in it; "exam-only" is then a mechanical check, not a vibe. Two tools made the answers *verified* rather than confident: a **real reasoner** (owlready2 bundles HermiT; Java present → `pip install owlready2`, encode the exam ontologies, run each planted error in isolation) and a **teaching engine whose semantics were checked against it** (a ~700-line Manchester-syntax OWL reasoner with 3-valued open-world evaluation, and a ~600-line SPARQL engine over a mini-Wikidata seed). The engine then powers the in-page sandboxes AND the chapter validator, so every printed "expected: …" line is executed before it ships.

**Bilingual in one file.** `<span class="en">…</span><span class="th">…</span>` on every prose block, a three-state toggle (EN / TH / both, "both" shows Thai as a muted second line), question stems English-first because the paper is English, Thai ทับศัพท์ for terms. The validator asserts `count(class="en") == count(class="th")` and that every en-span is immediately followed by a th-span (use a tempered regex `(?:(?!<\/span>)[\s\S])*` — a lazy `[\s\S]*?` backtracks past the pair and fires false warnings on every correct file). **Blind spot found by the learner reviewer:** SVG `<text>` is not in spans, so 260 diagram labels shipped English-only and the validator passed them — keep only entity names inside SVG, put explanatory prose in the bilingual `<figcaption>`, and add an SVG-text check.

**Parallel authoring needs four written contracts, not a prompt:** `CONTRACT.md` (exact markup, language rules, escaping, the sandbox/panel markup and the dataset vocabulary), `EXAM_NOTES.md`, `OUTLINE.md` (per-chapter spec with source slides), `QSCHEMA.md` (question object format + validator one-liner). Give each author the lecture text files and a validator they can run (`check_chapter.js`) that fails on structure AND runs every sandbox; tell them the checker's engine matches the ground truth so "if the engine disagrees with your prose, the prose is wrong". Authors then self-correct and *report engine gaps back* — five real gaps were found this way (functional ⇒ effectively closed; `only∧only` on disjoint fillers ⇒ max 0; necessary `value` conditions propagate to members; qualified `max 1` merges; class-level `p some C` ⊑ domain(p); functional facet conflicts ⇒ unsatisfiable). Each fix was pushed to the engine and every affected author was messaged to re-run the checker — treat the engine as a shared dependency with change notices.

**Mid-build user demands land while authors are running — relay, don't restart.** "Teach thoroughly first, then MANY applied problems, exam-only" arrived after dispatch; one message per author with a per-chapter concrete target (≥ 6 applied problems with `<details class="answer">` model answers, quizzes moved below the theory, cut sections the exam notes never test) was enough — every author restructured without losing the checker.

**Protégé look-alike panels are a first-class component** for "read the screenshot" questions: CSS-only class tree (yellow dot, orange ≡ for defined, yellow background for inferred placement, red for unsatisfiable), Description pane, Characteristics checkbox pane, Property-assertions pane. Reuse them inside question-bank items via a `panel` HTML field.

**Question bank as data, not HTML:** 200 objects in 4 JS files (`mcq | multi | short`, bilingual q/opts/ex/model, optional `code`/`panel`/`sparql`), rendered by the shell with practice mode (one at a time, instant explanation, "wrong only" filter) and timed exam mode (90 s/question), progress in localStorage, per-topic summary. Multi-select is graded exactly (complete set) because that's how graders read "which characteristics apply". Don't claim the bank "mirrors the paper's weighting" unless it does — design questions were 38/75 points but only 10/200 questions; say so and route design drilling to the applied problems + a past-papers chapter.

**Ship while reviewing.** The strict `assemble.py` aborts on any failing chapter; keep the last good build and copy it to Downloads immediately, then re-ship after each fix batch. A `#selftest` hash in the shell runs every sandbox in real headless Chrome and prints `KE_SELFTEST {…}` to the DOM/console — grep it after every assembly; it caught nothing structural but proves the runtime, which the node checker cannot.

**Reviewer lenses run concurrently with the last authors** — acceptable only if the reviewer reads the LIVE files and re-verifies at the end (the learner lens did, and correctly recorded mid-review fixes as resolved). Expect one build-blocker the author team can't see (here: a chapter id added to the assembler before the file existed).
