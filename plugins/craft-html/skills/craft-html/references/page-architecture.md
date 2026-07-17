# Page architecture

The skeleton, fonts, dark-mode toggle, scroll reveal, and offline variant for a craft-html
page. Everything is inline in one `.html` file. Read at Phase 3.

## Skeleton

```html
<!DOCTYPE html>
<html lang="en">  <!-- or lang="th" for a Thai-primary page -->
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="description" content="One-line, factual summary of the page." />
  <title>Page title — grounded, not invented</title>
  <!-- Fonts: Google Fonts / Fontshare, with a Thai face in every stack if bilingual.
       For an OFFLINE build, delete these links and use the system stack in base.css. -->
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,600&family=Hanken+Grotesk:wght@400;600;700&family=Noto+Sans+Thai:wght@400;600;700&display=swap" rel="stylesheet" />
  <style>
    /* === PASTE base.css HERE (full) === */
    :root {
      /* === THEME === override the base tokens with the chosen palette + type === */
      --f-display: "Fraunces", "Noto Serif Thai", Georgia, serif;
      --f-body: "Hanken Grotesk", "Noto Sans Thai", system-ui, sans-serif;
    }
    /* === SECTION LAYOUTS — mobile-first; widen with min-width media / intrinsic grid === */
  </style>
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header">
    <nav class="wrap" aria-label="Primary"> … </nav>
  </header>
  <main id="main">
    <section class="section hero" aria-labelledby="hero-title">
      <div class="wrap"> <h1 id="hero-title"> … </h1> </div>
    </section>
    <!-- only the sections the content earns: features, how-it-works, pricing, FAQ, contact -->
  </main>
  <footer class="site-footer">
    <div class="wrap"> … </div>
  </footer>
  <script> /* === optional: theme toggle + scroll reveal below === */ </script>
</body>
</html>
```

One `h1` per page (the hero). Sections use `aria-labelledby` pointing at their own heading, so
the document outline is real. Buttons that do something are `<button>`; links that navigate are
`<a>` — never a `<div>` with an onclick.

## Optional dark-mode toggle

`base.css` already follows `prefers-color-scheme`. Add a toggle only if the user wants one; it
sets `data-theme` on `<html>`, which overrides the OS preference, and persists the choice.

```js
(function theme() {
  const root = document.documentElement;
  const saved = localStorage.getItem('theme');           // 'light' | 'dark' | null
  if (saved) root.setAttribute('data-theme', saved);
  const btn = document.getElementById('theme-toggle');
  if (!btn) return;
  const sync = () => {
    const dark = getComputedStyle(root).getPropertyValue('--bg').trim() !== '#ffffff';
    btn.setAttribute('aria-pressed', String(dark));
  };
  sync();
  btn.addEventListener('click', () => {
    const now = root.getAttribute('data-theme')
      || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
    const next = now === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    localStorage.setItem('theme', next);
    sync();
  });
})();
```

The toggle is progressive enhancement: with JS off, the OS preference still themes the page.

## Scroll reveal (subtle, guarded)

One tasteful entrance, off by default for reduced-motion users. Elements start visible and are
only *hidden then revealed* when motion is allowed and IntersectionObserver exists — so nothing
is ever stuck invisible.

```html
<style>
  @media (prefers-reduced-motion: no-preference) {
    .reveal-ready .reveal { opacity: 0; transform: translateY(20px);
      transition: opacity .6s ease, transform .6s ease; }
    .reveal-ready .reveal.in { opacity: 1; transform: none; }
  }
</style>
<script>
  (function reveal() {
    if (!('IntersectionObserver' in window)) return;
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    document.body.classList.add('reveal-ready');
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -10% 0px' });
    document.querySelectorAll('.reveal').forEach((el) => io.observe(el));
  })();
</script>
```

## Responsive section patterns

- **Hero:** a single-column stack on phone; on `min-width: 48rem` split into a text/visual
  two-column with `grid-template-columns: 1.1fr 0.9fr`. The headline uses `--h1` (already fluid).
- **Feature grid:** `.auto-grid` from `base.css` — it collapses to one column on a phone and
  fans out with `repeat(auto-fit, minmax(…))` on wider screens, no media query needed.
- **Pricing / comparison:** cards in `.auto-grid`; a wide table must live in a
  `overflow-x: auto` wrapper so the table scrolls, not the page.
- **Sticky header:** `position: sticky; top: 0` with a translucent background; give `main` no
  offset — sticky doesn't need one.

## The offline variant

When the user asks for an offline / no-network build:

1. Delete the Google Fonts `<link>`s.
2. Use the system-font stack already in `base.css` (`--f-body: system-ui, …`), or embed a
   `@font-face` with a base64 `src` if a specific face is essential (note the file-size cost).
3. Keep every other asset inline — inline SVG for icons/illustration, a `data:` URI for a small
   raster. No external URL should remain.

State clearly whether the delivered file is the default (web-font) build or the offline build.

## Images

Use relative `src` paths (not absolute filesystem paths) so deploy resolves them, and keep an
`assets/` folder beside the HTML — or inline small graphics as SVG / `data:` URIs to keep the
page a single file. Every meaningful image needs `alt`; decorative images take `alt=""`.
