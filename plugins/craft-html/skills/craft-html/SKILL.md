---
name: craft-html
description: Builds one self-contained, responsive `.html` page — landing page, one-pager, personal site, event or docs page — designed around the topic from the user's real content (repo, URL, file, or pasted material; never invented), with dark mode, Thai/English awareness, and a horizontal-overflow check at phone, tablet, and desktop widths. Trigger on '/craft-html', '/html', 'landing page', 'make a landing page', 'build a web page', 'one-pager', 'single-page site', 'web page from this', 'สร้างเว็บ', 'ทำเว็บเพจ', 'หน้าเว็บ', 'ทำ landing page'. Fast one-shot by default; interview on request.
---

# craft-html

## Host compatibility
- Runs on any agent host that loads `SKILL.md` — Claude Code, Antigravity, Codex, Grok. Use only the tools the host exposes, and resolve bundled files relative to this skill's own directory.
- If structured questions are unavailable, ask the same questions in normal chat.
- ChatGPT or any upload-only host: use only uploaded or pasted files and enabled tools; return exportable artifacts when local writes are unavailable.
- Do not assume a local filesystem, shell, browser, database, persistent memory, or subagents.
- If a required capability is unavailable, adapt or skip it and state the limitation; mark checks not actually run as unexecuted.
- Do not claim independent or subagent review unless the host actually ran it.

Build one self-contained HTML page that runs entirely in the browser — a single `.html`
file, no npm, no build step, no framework. The page is **fluid and responsive**: it reflows
from a 360 px phone to a wide desktop, ships a dark mode, and is authored around the subject
rather than poured into a fixed template.

This is the page sibling of `craft-slides`. Where a deck is a fixed 16:9 stage, a page reflows;
where a deck is stepped through, a page scrolls. craft-html improves on a from-scratch page
generator in six concrete ways:

| Improvement | What it means |
| --- | --- |
| **Content is grounded, never invented** | Copy comes from the user's real material — a repo, a URL, a file, or what they paste. Unverifiable facts are asked about or left as a visible `[[TODO: …]]`, never guessed. |
| **Responsive + dark mode are first-class** | One fluid layout from phone to desktop, a `prefers-color-scheme` dark theme, and semantic, accessible HTML — not a desktop-only mock that breaks on a phone. |
| **Bilingual Thai/English is first-class** | Thai is a designed-for language — correct font pairing, mixed-script spacing, and TH/EN layout patterns. See `references/thai-bilingual.md`. |
| **It verifies its own output** | After generating, it loads the page at phone/tablet/desktop widths and fixes any horizontal overflow, off-canvas element, or console error before handing it over. See `references/verifying.md`. |
| **Offline on request** | Web fonts come from Google Fonts/Fontshare by default; ask for an offline build and it drops to a system-font stack (or embeds the fonts) so the one file works with no network. |
| **Auto by default** | No interview unless asked. It infers purpose, sections, and tone from the material and ships one strong design. |

## Top rule — never invent the content

A page that states a number, a feature, a price, a date, or a claim the user did not give and
the code does not show is a defect, not a draft. In order:

1. **Read** the real source — a repo's `README`/`package.json`/`src`, a pasted brief, a linked
   page, an attached file.
2. **Ask** the user when a needed fact cannot be read.
3. **Leave a marker** — `[[TODO: confirm pricing]]` rendered visibly on the page — when neither
   is possible.

Design is invented freely; **content is not**. Made-up testimonials, fake logos, and invented
metrics on a landing page are the failure this rule exists to prevent.

**Names and attribution are content too.** A brand name, author, company, contact email, or
social link is never assumed and never filled with a default. Ask once how to sign the page — a
name, a brand, or nothing — and leave it off until told. Do not carry a name over from a
previous page, from the user's account, or from this plugin's author; the skill ships nameless
so anyone can use it.

## Design philosophy — design around the topic

The page's look is chosen *for this subject*, not pulled from a fixed skin. Converge away from
generic "AI-slop": no Inter/Roboto/Arial display type, no purple-gradient-on-white hero, no
identical three-card feature grid every time. Commit to one distinctive typographic voice, a
cohesive palette with sharp accents, and atmosphere (layered gradients, a motif, texture) over
flat fills. Pick a mood that fits the purpose and audience, then hold it from hero to footer.
The curated starting points live in `references/design-system.md` — read it at design time and
treat its presets as launch pads, not constraints.

## The responsive contract — non-negotiable invariants

These hold for every page:

- **No fixed page width in `px`.** Constrain content with a `max-width` measure (e.g.
  `min(1120px, 92vw)`) centred in a fluid viewport. Never set `width` in `px` on layout
  containers.
- **Mobile-first, one layout that reflows.** Design the small screen first, then add
  `min-width` media queries or intrinsic `grid`/`flex` (`repeat(auto-fit, minmax(…))`,
  `clamp()`) that widen it. Do not build a separate mobile page.
- **No horizontal scrollbar, ever.** A sideways scrollbar at any width is a defect — the verify
  step exists to catch it. Do **not** paper it over with `overflow-x: hidden`; fix the cause
  (an unwrapped word, a fixed-`px` element, an image with no `max-width`).
- **Dark mode via `prefers-color-scheme`.** Define colours as CSS variables and give a dark
  theme; never hardcode `#000`/`#fff` into components. An optional manual toggle may override it.
- **Semantic, accessible HTML.** Real landmarks (`header`/`nav`/`main`/`footer`), one `h1`, an
  ordered heading outline, `alt` text on meaningful images, labelled and keyboard-reachable
  controls, visible focus states, and text that meets WCAG AA contrast in both themes.
- **Copy the full `references/base.css`** into the page's `<style>` — it carries the reset,
  fluid tokens, dark-mode scaffold, media guards, and `prefers-reduced-motion` support.
- Negate CSS functions with `calc(-1 * clamp(…))` — a bare `-clamp(…)` is silently dropped.

## Workflow

### Phase 0 — detect the mode

| Mode | Trigger | Go to |
| --- | --- | --- |
| **From a source** | "turn this repo / page / file into a landing page", a path, or a URL | Phase 1 (ground) |
| **From a brief** | the user pastes or describes what the page is for | Phase 1 (ground) |
| **Enhance** | "improve this page.html" | read it, keep its design system, re-verify after edits |

### Phase 1 — gather the content (auto, grounded)

Default to **auto mode**: do not run a questionnaire. Instead —

1. **Read the real material.** Given a repo, read `README`, `package.json`/manifest, and the
   entry points to learn what the thing actually is. Given a URL, fetch it. Given a file, read
   it. If the user only pasted text, use that. Delegate heavy reading only when the host exposes
   subagents; otherwise read the relevant material directly.
2. **Infer the frame** from what you read: purpose (sell / explain / portfolio / event / docs),
   the sections it needs (hero, features, how-it-works, pricing, FAQ, contact — only the ones
   the content supports), and tone.
3. **Ask only when blocked** — a single short line, e.g. "Is this to sell or to explain?" — then
   continue. Never hold the build for a form. Fold the attribution question in here when the
   page needs a name or a call-to-action target: "Sign it / where should the button go?"
4. **Interview on request only.** If the user says "ask me first" / "interview me", run the
   fuller purpose / audience / sections / tone questions; otherwise skip them.

Detect the page's language from the material and the user. If the subject is bilingual or the
user writes Thai, read `references/thai-bilingual.md` before designing.

### Phase 2 — choose the design (auto-pick one)

Pick the single direction that best fits the subject and purpose, build the page in it, and show
it — do not generate three variants to choose from unless the user asks to compare. Read
`references/design-system.md` for starting points and the anti-slop rules. Honor an explicit
request ("make it feel like a terminal", "warm and editorial") as the chosen direction.

### Phase 3 — generate

Read `references/page-architecture.md` (semantic skeleton, fonts, dark-mode toggle, scroll
reveal, the offline variant) and `references/design-system.md` (the chosen look) before writing.
Then:

- One self-contained `.html` file; all CSS/JS inline. Web fonts from Google Fonts or Fontshare
  by default; for an **offline** build use a system-font stack or embed the fonts so the file
  needs no network. Save it as a new file in the user's working folder (Enhance mode edits the
  given page); ask before overwriting any other existing file.
- **Structure, not a wall.** Real sections with a clear job each — a hero that states what this
  is in one line, then the supporting sections the content earns. Every section answers "why
  does this matter?" in a sentence, not only a label.
- Motion is subtle and optional: one tasteful scroll-reveal or hover treatment, all of it inside
  a `prefers-reduced-motion` guard. No autoplaying carousels.
- Comment every section with a `/* === SECTION === */` block.

### Phase 4 — verify before delivering

Do not declare the page done from the source alone. Run the responsive self-check. The checker
ships **with this skill**, so call it by an absolute path resolved from the skill's own
directory — not `scripts/…` relative to the page's folder, where it does not exist:

```bash
node "${CLAUDE_PLUGIN_ROOT}/skills/craft-html/scripts/page-check.mjs" <page.html>
```

If `${CLAUDE_PLUGIN_ROOT}` is unset (hosts that do not export it), resolve
`scripts/page-check.mjs` relative to this SKILL.md's own directory and run that absolute path
instead.

It loads the page at phone (390), tablet (768), and desktop (1440) widths and reports any
viewport with horizontal overflow, an element bleeding off-canvas, or a console error. Fix every
flagged viewport (wrap the word, drop the fixed width, add `max-width` to the media — never hide
the overflow), then re-run until clean. Read `references/verifying.md` for the full procedure, a
contrast/accessibility pass, and a fallback when Playwright is unavailable.

### Phase 5 — deliver

Open the file in a browser when the host can (`open` on macOS, `xdg-open` on Linux); otherwise
give the path. Then state, briefly: the file path, what the page is, the design direction,
which Phase 4 check ran (script, manual fallback, or none) and its result, and that it is
responsive with a dark mode. Offer the natural next steps — revise a section, deploy to a live
URL, or produce an offline build — without asking before you build.

## Reference files

Read each only when its phase arrives, to keep context lean. **All paths below are relative to
this skill's own directory** — resolve them there, not in the page's working folder.

| File | What it holds | Read at |
| --- | --- | --- |
| `references/base.css` | Mandatory reset, fluid tokens, dark-mode scaffold, media guards — copy into every page | Phase 3 |
| `references/design-system.md` | Curated anti-slop starting points + the design rules | Phase 2–3 |
| `references/page-architecture.md` | Semantic skeleton, fonts, dark-mode toggle, scroll reveal, offline variant | Phase 3 |
| `references/thai-bilingual.md` | Thai/English type pairing, mixed-script spacing, TH/EN layout | Phase 1–3 when bilingual |
| `references/verifying.md` | The responsive self-check loop, a11y/contrast pass, and a no-Playwright fallback | Phase 4 |
| `scripts/page-check.mjs` | Playwright horizontal-overflow / off-canvas / console checker | Phase 4 |

## Credit

The grounded-content, self-verifying, first-class-Thai approach is shared with this
marketplace's `craft-slides` skill; the fixed-stage lineage of that skill traces to the
open-source **frontend-slides** by zarazhangrui (MIT). craft-html is an independent page-oriented
skill in the same house style; no files are copied.
