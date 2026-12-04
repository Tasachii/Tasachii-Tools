# House templates — the course look

Read this in Phase 2 when choosing the course's palette, type, layout and a11y baseline, or when building the persistent chapter sidebar.

> **Reference files are optional.** The house-template files named in Appendices F and G (paths under `~/Documents/Full Course by Tasachi`) are the author's own finished courses and are not shipped with this plugin. When a path is absent, build the template from the tokens and component spec written in that appendix — each appendix is self-contained.

## Persistent chapter sidebar (full spec, from Phase 2)

- **Persistent chapter sidebar (REQUIRED for any multi-chapter course — not optional).** A fixed left nav listing *every* chapter as a jump link, scrollspy-highlighting the current one, collapsing to a ☰ hamburger + off-canvas drawer + scrim on narrow screens. Without it a long single-file course is nearly unusable — the reader can't move between chapters or see where they are. Build it from the chapter id→title list (reuse an existing inline TOC's links if present); on desktop pin it left and shift content right (`@media(min-width:1080px){ body{padding-left:288px} }`), on mobile toggle an `.open` class. It's easy to forget — a course once shipped without one and had to retrofit it. Verify it exists in review.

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

## Appendix G — House template B: "Console-Steel" (Data Engineer course)

Template B of the library (see Appendix F for A). Use **Console-Steel** for data / infra / DevOps-flavored courses — it reads more "terminal + engineering dashboard". Thai-first, full light/dark, same component + a11y contract as Relational; differs in palette + font delivery. Source: `~/Documents/Full Course by Tasachi/Data Engineer — Full Course.html` and `~/Downloads/de-course/assets/course.css`.

**Identity:** steel-blue structure + amber accent on cool paper; near-black code consoles. Cooler / more "engineering" than Relational's warm petrol+honey.

**Tokens — light:** `--paper #F2F5F8` (bg) · `--surface #FFF` · `--surface2 #E9EEF2` · `--ink #17222F` · `--muted #55677C` · `--line #D6DEE6` · `--accent #C97407` (amber) / `--accent-soft #F8E9D2` · `--steel #2F5E8E` / `--steel-soft #DEEAF5` · `--ok #1F8A5B` / `--ok-soft #DCF0E6` · console `--code-bg #0F1722` / `--code-ink #D7E2EF` / `--code-line #233246`.

**Tokens — dark:** `--paper #0B111B` · `--surface #121B29` · `--surface2 #1A2536` · `--ink #DCE5EF` · `--muted #8CA0B6` · `--line #243349` · `--accent #F0A93B` / `--accent-soft #33270F` · `--steel #7FB0DF` / `--steel-soft #16283C` · `--ok #46C388` / `--ok-soft #0F2C1F` · `--code-bg #0D1522`.

**Type (the defining difference from Relational):** body **IBM Plex Sans Thai**, code **IBM Plex Mono** — **embedded as woff2 `data:` URIs via `@font-face`** (CSP-safe; do NOT link a CDN). Body stack `'IBM Plex Sans Thai',-apple-system,'Sukhumvit Set','Leelawadee UI',sans-serif` ~17px; headings bold sans (no serif). This buys a consistent look across machines that the system-font Relational template trades away for zero font weight.

**Level chips (signature component):** every lesson tagged `BASIC / INTERMEDIATE / ADVANCED / REAL WORLD` via `.chip`/`.level` pills (radius 999px) — learners use them to gauge difficulty.

**Layout / components:** same contract as Relational — sticky sidebar + progress + collapsible lessons (`.level-head`/`.level-num`/`.level-goal`/`.level-intro`), `.quiz` with `data-ok`, `.done-box` persisted to localStorage (this course's key was `dec2-progress`; namespace per course). Radii 10–14px, pill 999px. Ships either as a **multi-page site** (index hub + `chXX-*.html` + shared `course.css` + `course.js` in an `assets` folder) or a **single self-contained HTML** (user's current preference — inline everything, one file in `~/Downloads`).

**A11y:** same baseline as Appendix F — skip-link, `role="progressbar"`, `aria-pressed` toggle, dual-encoded done state (not color-only), honor `prefers-reduced-motion`.
