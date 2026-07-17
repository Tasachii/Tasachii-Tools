#!/usr/bin/env node
// craft-html · responsive self-check.
//
// Loads a generated page in headless Chromium at phone, tablet, and desktop
// widths, and for each: measures horizontal overflow, finds any element whose
// box bleeds past the viewport, captures console errors, and screenshots the
// full page. A page that scrolls sideways at any width — the single most common
// responsive defect — is reported.
//
// Usage:  node page-check.mjs <page.html> [outDir]
// Output: <outDir>/page-<width>.png … and a JSON report on stdout.
//
// Needs Playwright (auto-installs Chromium on first run):
//   npm i -D playwright   # or:  npx playwright install chromium
//
// Exit codes: 0 = every viewport clean · 1 = a viewport has an issue · 2 = bad usage · 3 = Playwright missing.

import { createRequire } from 'node:module';
import { existsSync, mkdirSync } from 'node:fs';
import { basename, resolve, dirname } from 'node:path';
import { pathToFileURL } from 'node:url';

const htmlArg = process.argv[2];
if (!htmlArg) {
  console.error('usage: node page-check.mjs <page.html> [outDir]');
  process.exit(2);
}
const htmlPath = resolve(htmlArg);
const outDir = resolve(process.argv[3] || dirname(htmlPath) + '/.craft-html-check');

if (!existsSync(htmlPath)) {
  console.error(`page-check: page not found: ${htmlPath}`);
  process.exit(2);
}

// A plugin is often installed outside the project that owns the page. ESM normally resolves
// dependencies relative to this script, so also look beside the page and in the caller's checkout.
// CRAFT_HTML_PLAYWRIGHT_ROOT is the explicit CI escape hatch: point it at a checkout containing
// node_modules/playwright (or at that node_modules directory itself).
async function loadPlaywright() {
  try {
    const module = await import('playwright');
    return module.chromium ? module : module.default;
  } catch {
    // Continue with consumer-relative resolution below.
  }

  const roots = [
    process.env.CRAFT_HTML_PLAYWRIGHT_ROOT,
    dirname(htmlPath),
    process.cwd(),
  ].filter(Boolean);

  for (const root of [...new Set(roots.map((candidate) => resolve(candidate)))]) {
    const bases = [root, basename(root) === 'node_modules' ? dirname(root) : null].filter(Boolean);
    for (const base of bases) {
      try {
        const requireFromConsumer = createRequire(resolve(base, 'package.json'));
        const entry = requireFromConsumer.resolve('playwright');
        const module = await import(pathToFileURL(entry).href);
        return module.chromium ? module : module.default;
      } catch {
        // Try the next supported consumer location.
      }
    }
  }

  return null;
}

const playwright = await loadPlaywright();
if (!playwright?.chromium) {
  console.error([
    'page-check: Playwright is required.',
    'Install it in the page/consumer checkout: `npm install --no-save playwright && npx playwright install chromium`.',
    'For CI or a separate tool checkout, set CRAFT_HTML_PLAYWRIGHT_ROOT to the directory containing node_modules/playwright.',
  ].join('\n'));
  process.exit(3);
}

mkdirSync(outDir, { recursive: true });

const VIEWPORTS = [
  { label: '390x844', width: 390, height: 844 },   // phone
  { label: '768x1024', width: 768, height: 1024 }, // tablet
  { label: '1440x900', width: 1440, height: 900 }, // desktop
];
const TOL = 2; // px tolerance — sub-pixel rounding is not an overflow

const browser = await playwright.chromium.launch();
const report = [];

for (const vp of VIEWPORTS) {
  const page = await browser.newPage({ viewport: { width: vp.width, height: vp.height }, deviceScaleFactor: 1 });
  const consoleErrors = [];
  page.on('console', (msg) => { if (msg.type() === 'error') consoleErrors.push(msg.text().slice(0, 200)); });
  page.on('pageerror', (err) => consoleErrors.push(String(err.message || err).slice(0, 200)));

  await page.goto(pathToFileURL(htmlPath).href, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts && document.fonts.ready);

  const metrics = await page.evaluate((tolerance) => {
    const doc = document.documentElement;
    const vw = doc.clientWidth; // viewport width without the scrollbar
    const label = (el) => {
      if (el.id) return `#${el.id}`;
      const classes = typeof el.className === 'string'
        ? el.className.trim().split(/\s+/).filter(Boolean).slice(0, 2).join('.')
        : '';
      return `${el.tagName.toLowerCase()}${classes ? `.${classes}` : ''}`.slice(0, 64);
    };
    const bleeders = [];
    for (const el of document.body.querySelectorAll('*')) {
      const style = getComputedStyle(el);
      if (style.display === 'none' || style.visibility === 'hidden' || Number(style.opacity) === 0) continue;
      // A fixed/sticky decoration pinned to the viewport is not page overflow.
      if (style.position === 'fixed') continue;
      const b = el.getBoundingClientRect();
      if (b.width < 1 || b.height < 1) continue;
      if (b.right - vw > tolerance || -b.left > tolerance) {
        const tag = label(el);
        if (!bleeders.includes(tag)) bleeders.push(tag);
      }
      if (bleeders.length >= 12) break;
    }
    return {
      docOverflowX: Math.max(0, doc.scrollWidth - doc.clientWidth),
      bleeders,
    };
  }, TOL);

  await page.screenshot({ path: `${outDir}/page-${vp.width}.png`, fullPage: true });
  await page.close();

  const bad = metrics.docOverflowX > TOL || metrics.bleeders.length > 0 || consoleErrors.length > 0;
  report.push({
    viewport: vp.label,
    ok: !bad,
    docOverflowX: metrics.docOverflowX,
    bleeders: metrics.bleeders,
    consoleErrors,
    shot: `${outDir}/page-${vp.width}.png`,
  });
}

await browser.close();

const problems = report.filter((r) => !r.ok);
console.log(JSON.stringify({
  page: htmlPath,
  viewports: VIEWPORTS.map((v) => v.label),
  clean: problems.length === 0,
  problems,
  screenshots: outDir,
}, null, 2));
process.exit(problems.length === 0 ? 0 : 1);
