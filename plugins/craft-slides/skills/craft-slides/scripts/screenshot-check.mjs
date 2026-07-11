#!/usr/bin/env node
// craft-slides · visual self-check.
//
// Loads a generated deck in headless Chromium, walks every `.slide`, and for
// each one: makes it visible, measures overflow, screenshots it at 1920×1080,
// and reports any slide whose content spills past the stage or overlaps.
//
// Usage:  node screenshot-check.mjs <deck.html> [outDir]
// Output: <outDir>/slide-01.png … and a JSON report on stdout.
//
// Needs Playwright (auto-installs Chromium on first run):
//   npm i -D playwright   # or:  npx playwright install chromium
//
// Exit codes: 0 = all slides clean · 1 = a slide has an issue · 2 = bad usage · 3 = Playwright missing.

import { createRequire } from 'node:module';
import { existsSync, mkdirSync } from 'node:fs';
import { basename, resolve, dirname } from 'node:path';
import { pathToFileURL } from 'node:url';

const htmlArg = process.argv[2];
if (!htmlArg) {
  console.error('usage: node screenshot-check.mjs <deck.html> [outDir]');
  process.exit(2);
}
const htmlPath = resolve(htmlArg);
const outDir = resolve(process.argv[3] || dirname(htmlPath) + '/.craft-slides-check');

if (!existsSync(htmlPath)) {
  console.error(`screenshot-check: deck not found: ${htmlPath}`);
  process.exit(2);
}

// A plugin is often installed outside the project that owns the deck. ESM normally resolves
// dependencies relative to this script, so also look beside the deck and in the caller's checkout.
// CRAFT_SLIDES_PLAYWRIGHT_ROOT is the explicit CI escape hatch: point it at a checkout containing
// node_modules/playwright (or at that node_modules directory itself).
async function loadPlaywright() {
  try {
    const module = await import('playwright');
    return module.chromium ? module : module.default;
  } catch {
    // Continue with consumer-relative resolution below.
  }

  const roots = [
    process.env.CRAFT_SLIDES_PLAYWRIGHT_ROOT,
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
    'screenshot-check: Playwright is required.',
    'Install it in the deck/consumer checkout: `npm install --no-save playwright && npx playwright install chromium`.',
    'For CI or a separate tool checkout, set CRAFT_SLIDES_PLAYWRIGHT_ROOT to the directory containing node_modules/playwright.',
  ].join('\n'));
  process.exit(3);
}

mkdirSync(outDir, { recursive: true });

const W = 1920, H = 1080;
const TOL = 2; // px tolerance — sub-pixel rounding is not an overflow

const browser = await playwright.chromium.launch();
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
await page.goto(pathToFileURL(htmlPath).href, { waitUntil: 'networkidle' });
await page.evaluate(() => document.fonts && document.fonts.ready);

const count = await page.locator('.slide').count();
const report = [];

if (count === 0) {
  await browser.close();
  console.log(JSON.stringify({
    deck: htmlPath,
    slides: 0,
    clean: false,
    problems: [{ slide: null, error: 'No .slide elements found' }],
    screenshots: outDir,
  }, null, 2));
  process.exit(1);
}

for (let i = 0; i < count; i++) {
  // Force exactly one slide visible at the authored stage size, unscaled.
  await page.evaluate((idx) => {
    const stage = document.querySelector('.deck-stage');
    if (stage) stage.style.transform = 'none';
    document.querySelectorAll('.slide').forEach((s, k) => {
      const on = k === idx;
      s.classList.toggle('active', on);
      s.classList.toggle('visible', on);
    });
  }, i);
  await page.waitForTimeout(120); // let reveal transitions settle

  const metrics = await page.evaluate(({ idx, tolerance }) => {
    const slide = document.querySelectorAll('.slide')[idx];
    const r = slide.getBoundingClientRect();
    const label = (el) => {
      if (el.id) return `#${el.id}`;
      const classes = typeof el.className === 'string'
        ? el.className.trim().split(/\s+/).filter(Boolean).slice(0, 2).join('.')
        : '';
      return `${el.tagName.toLowerCase()}${classes ? `.${classes}` : ''}`.slice(0, 64);
    };
    const visible = (el, style, box) =>
      box.width > 0 && box.height > 0 && style.display !== 'none' &&
      style.visibility !== 'hidden' && Number(style.opacity) > 0;
    const ignored = (el) =>
      Boolean(el.closest('[data-overlap-ignore], .decorative, .decoration'));
    const alpha = (color) => {
      const match = color.match(/rgba?\([^)]*(?:,|\s\/)\s*([\d.]+)\s*\)$/);
      return match ? Number(match[1]) : color === 'rgba(0, 0, 0, 0)' ? 0 : 1;
    };
    const meaningful = (el, style, box) => {
      if (el.hasAttribute('data-overlap-check')) return true;
      if (ignored(el) || box.width < 8 || box.height < 8) return false;
      if (['IMG', 'PICTURE', 'VIDEO', 'CANVAS', 'TABLE'].includes(el.tagName)) return true;
      const hasText = Boolean(el.textContent.trim());
      const hasLayoutChild = [...el.children]
        .some((child) => !['inline', 'contents'].includes(getComputedStyle(child).display));
      const leafTextBox = hasText && !hasLayoutChild;
      const semanticText = leafTextBox &&
        /^(H[1-6]|P|LI|BLOCKQUOTE|FIGCAPTION|LABEL|TD|TH|DT|DD)$/.test(el.tagName);
      const positionedText = leafTextBox && ['absolute', 'fixed'].includes(style.position);
      const blockText = leafTextBox && style.display !== 'inline';
      const painted = alpha(style.backgroundColor) > 0 || style.backgroundImage !== 'none' ||
        style.boxShadow !== 'none' || ['Top', 'Right', 'Bottom', 'Left']
          .some((side) => parseFloat(style[`border${side}Width`]) > 0);
      const layoutContainer = (style.display === 'grid' || style.display === 'flex') && el.children.length > 0;
      return painted || layoutContainer || semanticText || positionedText || blockText;
    };

    // Does any visible descendant extend past the slide's box?
    let overX = 0, overY = 0, clipped = [];
    slide.querySelectorAll('*').forEach((el) => {
      const b = el.getBoundingClientRect();
      const style = getComputedStyle(el);
      if (!visible(el, style, b) || ignored(el)) return;
      overX = Math.max(overX, b.right - r.right, r.left - b.left);
      overY = Math.max(overY, b.bottom - r.bottom, r.top - b.top);
      if (b.right - r.right > tolerance || r.left - b.left > tolerance ||
          b.bottom - r.bottom > tolerance || r.top - b.top > tolerance) {
        clipped.push(label(el));
      }
    });

    // Pairwise overlap is intentionally limited to visible, meaningful layout/paint/text boxes. Parent-child
    // pairs are structural containment, while data-overlap-allow/ignore make decorative intent
    // explicit and reviewable in the deck source.
    const candidates = [...slide.querySelectorAll('*')].flatMap((el) => {
      const box = el.getBoundingClientRect();
      const style = getComputedStyle(el);
      return visible(el, style, box) && meaningful(el, style, box) ? [{ el, box }] : [];
    });
    const overlaps = [];
    for (let a = 0; a < candidates.length; a++) {
      for (let b = a + 1; b < candidates.length; b++) {
        const left = candidates[a], right = candidates[b];
        if (left.el.contains(right.el) || right.el.contains(left.el)) continue;
        if (left.el.hasAttribute('data-overlap-allow') || right.el.hasAttribute('data-overlap-allow')) continue;
        const width = Math.min(left.box.right, right.box.right) - Math.max(left.box.left, right.box.left);
        const height = Math.min(left.box.bottom, right.box.bottom) - Math.max(left.box.top, right.box.top);
        if (width <= tolerance || height <= tolerance) continue;
        const area = width * height;
        const smallerArea = Math.min(left.box.width * left.box.height, right.box.width * right.box.height);
        if (area < 100 || area / smallerArea < 0.02) continue;
        overlaps.push({
          elements: [label(left.el), label(right.el)],
          intersection: { width: Math.round(width), height: Math.round(height) },
        });
        if (overlaps.length >= 12) break;
      }
      if (overlaps.length >= 12) break;
    }
    return {
      scrollOverflow: {
        x: slide.scrollWidth - slide.clientWidth,
        y: slide.scrollHeight - slide.clientHeight,
      },
      boxOverflow: { x: Math.round(overX), y: Math.round(overY) },
      clipped: [...new Set(clipped)].slice(0, 6),
      overlaps,
    };
  }, { idx: i, tolerance: TOL });

  const n = String(i + 1).padStart(2, '0');
  await page.locator('.slide').nth(i).screenshot({ path: `${outDir}/slide-${n}.png` });

  const bad =
    metrics.scrollOverflow.x > TOL || metrics.scrollOverflow.y > TOL ||
    metrics.boxOverflow.x > TOL || metrics.boxOverflow.y > TOL ||
    metrics.overlaps.length > 0;
  report.push({ slide: i + 1, ok: !bad, ...metrics, shot: `${outDir}/slide-${n}.png` });
}

await browser.close();

const problems = report.filter((r) => !r.ok);
console.log(JSON.stringify({
  deck: htmlPath, slides: count, clean: problems.length === 0,
  problems, screenshots: outDir,
}, null, 2));
process.exit(problems.length === 0 ? 0 : 1);
