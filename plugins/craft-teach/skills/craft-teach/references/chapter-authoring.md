# Chapter authoring — component template, language, diagrams, seams

Read this before authoring the first chapter (Phase 3), and when fixing the component set while building the vessel (Phase 2).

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

## Appendix E — Language: prefer ทับศัพท์ (keep tech terms in English)

Write the prose in Thai, but **keep technical terms in English (ทับศัพท์) — do not translate them to Thai.** Say `function`, `variable`, `loop`, `array`, `dictionary`, `class`, `inheritance`, `query`, `index`, `transaction`, `deploy`, `commit`, `request/response`, `dependency`, `endpoint` — as the English word, not a Thai calque.

- **Why:** it matches how Thai developers actually talk, and it's the form the learner will meet in real docs, error messages, Google searches, code, and interviews. A Thai-translated term teaches a word they'll never see again.
- **Still unpack the jargon the first time** in plain Thai (one line: "`immutable` = แก้ค่าไม่ได้"), but the **term itself stays English** from then on.
- Applies to lesson text, headings, quiz, missions, and chapter titles. Keep only genuinely Thai connective/explanatory language in Thai. When unsure whether to translate a term — don't; keep it English.

## Appendix D — Inline SVG diagrams (theme-aware, parser-safe)

A course that is all text + code + tables is hard to *get* for visual concepts (system layers, request/response, data relationships, pipelines). **Zero diagrams is a red flag — check for it in review.** The CSP blocks external images, so draw diagrams as **inline SVG** styled through the course's own CSS variables so they adapt to light/dark automatically.

- Style SVG shapes with CSS classes (not presentation attributes) so `var(--accent)` resolves: `.fig .n{fill:var(--accent-soft);stroke:var(--accent)}`, `.fig .t{fill:var(--ink);text-anchor:middle}`.
- **Self-close every leaf element** (`<rect/>`, `<path/>`, `<line/>`, `<circle/>`) so an HTML tag-balance validator treats them as void and stays balanced.
- Generate with tiny helpers — a `box(x,y,w,h,title,sub)` and a `harrow(x1,x2,y)` that draws a line + a triangle head. Hand-writing SVG coordinates invites errors.
- One short label goes *inside* the SVG; the full explanation goes in `<figcaption>` (HTML wraps; SVG text does not).
- Highest-value spots: system layers, request/response cycle, data relationships, auth flow, deploy pipeline — and **the seams between parts** (below).

## Teach the SEAMS, not just the parts

Learners grasp each part in isolation but get lost at the **handoffs** — frontend↔backend, client↔server, service↔service. For any multi-part system add an explicit **round-trip explainer**: one diagram of the full cycle + the code from **both sides shown paired** (e.g. the client `fetch('/api/x')` next to the `route.js` handler it hits) + the 2–3 invariants of the seam ("the frontend never touches the DB directly; they speak JSON; the URL path is the meeting point"). The seams are where real understanding — and real bugs — live.
