# Verifying the page

A page is not done because the HTML was written. It is done when it has been loaded at phone,
tablet, and desktop widths with **no horizontal scrollbar, no element bleeding off-canvas, and
no console error** — and its contrast and keyboard access hold in both themes. Read at Phase 4.

## The self-check

```bash
node "${CLAUDE_PLUGIN_ROOT}/skills/craft-html/scripts/page-check.mjs" path/to/page.html
```

The script (Playwright + headless Chromium) loads the page at 390×844, 768×1024, and 1440×900,
and for each width measures document/element overflow, captures console errors, and screenshots
the full page. It prints a JSON report:

```json
{ "page": "…/page.html", "clean": false,
  "problems": [
    { "viewport": "390x844", "docOverflowX": 42, "bleeders": ["img.logo", ".pricing-table"] }
  ],
  "screenshots": "…/.craft-html-check" }
```

`clean: true` and exit 0 means every viewport fits with no console error. Otherwise each problem
names the width, how many pixels the content overflows, and the offending elements.

If `CLAUDE_PLUGIN_ROOT` is unavailable (only Claude Code exports it), resolve the checker relative to
the installed `craft-html` skill directory and run that absolute path. The page itself stays a
single self-contained file; only this development checker needs Playwright. Install it in the
page/consumer checkout, then install Chromium once:

```bash
npm install --no-save playwright
npx playwright install chromium
```

The checker resolves Playwright from its plugin, the page directory, or the current checkout. In
CI or when the dependency lives in a separate tool checkout, set `CRAFT_HTML_PLAYWRIGHT_ROOT` to
the directory containing `node_modules/playwright`.

## What counts as a problem

| Symptom | Reading |
| --- | --- |
| `docOverflowX > 2` at any viewport | the page scrolls sideways — the single most common responsive defect |
| `bleeders` lists an element | that element's right edge extends past the viewport (a fixed width, an unwrapped word, an image with no `max-width`) |
| `consoleErrors` is non-empty | a script or resource failed — fix or remove it before delivery |

The fix is never `overflow-x: hidden` on `html`/`body` — that hides the bug from this check and
leaves real content clipped on phones. Fix the element that overflows.

## Fixing — in order

1. **Wrap.** A long URL, code token, or Thai run without spaces forces width — `overflow-wrap:
   break-word` (already in `base.css`) or `word-break` on that element.
2. **Constrain the media.** Any `img`/`video`/`iframe`/`svg` that bleeds is missing
   `max-width: 100%` — `base.css` sets it globally, so a bleeder means an inline width or a
   `min-width` is fighting it.
3. **Drop the fixed width.** A layout container with `width:` in `px` (or a `min-width` larger
   than the phone) can't shrink — switch to `max-width` + `%`/`vw`, or an intrinsic grid.
4. **Wrap wide tables.** A data table wider than the phone belongs in an `overflow-x: auto`
   container so the table scrolls, not the page.

Re-run the check after each fix until `clean: true`.

## Contrast & accessibility pass (by eye, still mandatory)

The script catches layout and console errors, not judgement. Also confirm, in **both** themes:

1. **Contrast.** Body and muted text meet WCAG AA (4.5:1 for normal text) on their background —
   check the dark theme too, where a muted grey often fails.
2. **Keyboard.** Tab through the page: every link/button is reachable, the focus ring is visible,
   the skip-link works, and order is logical.
3. **Structure.** Exactly one `h1`, headings step down without skipping, images have `alt`, and
   landmarks (`header`/`nav`/`main`/`footer`) are present.
4. **Zoom.** At 200% browser zoom the layout still holds and nothing is clipped.

## If Playwright is unavailable

Fall back to a manual pass — still mandatory, just by eye:

1. `open` the page and resize the window from a narrow phone width up to full desktop.
2. Watch the bottom of the window for a **horizontal scrollbar** at any width — if it appears,
   find the element wider than the viewport and fix it with the order above.
3. Toggle the OS between light and dark; confirm both themes are legible.
4. Tab through for focus and order.

A page shipped without either pass is unverified — say so rather than implying it was checked.
