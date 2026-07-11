import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { copyFile, mkdir, mkdtemp } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';
import test from 'node:test';

const execFileAsync = promisify(execFile);
const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const SCRIPT = join(ROOT, 'plugins/craft-slides/skills/craft-slides/scripts/screenshot-check.mjs');
const FIXTURES = join(ROOT, 'tests/fixtures/craft-slides');

async function run(name, options = {}) {
  try {
    const { stdout, stderr } = await execFileAsync(
      process.execPath,
      [SCRIPT, join(FIXTURES, name), await mkdtemp(join(tmpdir(), 'craft-slides-shots-'))],
      { cwd: options.cwd || ROOT, env: options.env || process.env, timeout: 60_000 },
    );
    return { code: 0, stdout, stderr };
  } catch (error) {
    return { code: error.code, stdout: error.stdout, stderr: error.stderr };
  }
}

test('clean layout and explicit decorative overlap pass', async () => {
  for (const fixture of ['clean.html', 'intentional-overlap.html']) {
    const result = await run(fixture);
    assert.equal(result.code, 0, `${fixture}: ${result.stderr || result.stdout}`);
    assert.equal(JSON.parse(result.stdout).clean, true);
  }
});

test('overflow and clipping fail with actionable metrics', async () => {
  const overflow = await run('overflow.html');
  assert.equal(overflow.code, 1, overflow.stderr || overflow.stdout);
  assert.ok(JSON.parse(overflow.stdout).problems[0].boxOverflow.x > 2);

  const clipped = await run('clipped.html');
  assert.equal(clipped.code, 1, clipped.stderr || clipped.stdout);
  assert.match(JSON.parse(clipped.stdout).problems[0].clipped.join(' '), /clipped-card/);
});

test('meaningful painted boxes that collide are reported', async () => {
  const result = await run('overlap.html');
  assert.equal(result.code, 1, result.stderr || result.stdout);
  const [problem] = JSON.parse(result.stdout).problems;
  assert.deepEqual(problem.overlaps[0].elements, ['article.card.first', 'article.card.second']);
});

test('visible semantic text boxes that collide are reported', async () => {
  for (const fixture of [
    'text-overlap.html',
    'wrapped-text-overlap.html',
    'layout-wrapped-text-overlap.html',
  ]) {
    const result = await run(fixture);
    assert.equal(result.code, 1, `${fixture}: ${result.stderr || result.stdout}`);
    const [problem] = JSON.parse(result.stdout).problems;
    const pairs = problem.overlaps.map((overlap) => overlap.elements.join(' <> '));
    assert.ok(
      pairs.includes('p.first <> p.second') ||
        pairs.includes('span <> span') ||
        pairs.includes('span.first-text <> span.second-text'),
      `${fixture}: ${JSON.stringify(problem.overlaps)}`,
    );
  }
});

test('Playwright resolves from an explicit consumer/CI checkout', async () => {
  const isolated = await mkdtemp(join(tmpdir(), 'craft-slides-consumer-'));
  const deck = join(isolated, 'deck.html');
  const isolatedScript = join(isolated, 'plugin/scripts/screenshot-check.mjs');
  await mkdir(dirname(isolatedScript), { recursive: true });
  await copyFile(join(FIXTURES, 'clean.html'), deck);
  await copyFile(SCRIPT, isolatedScript);
  const shots = join(isolated, 'shots');
  const { stdout } = await execFileAsync(process.execPath, [isolatedScript, deck, shots], {
    cwd: isolated,
    env: { ...process.env, CRAFT_SLIDES_PLAYWRIGHT_ROOT: ROOT },
    timeout: 60_000,
  });
  assert.equal(JSON.parse(stdout).clean, true);
});

test('isolated checker gives an actionable dependency error without a resolver', async () => {
  const isolated = await mkdtemp(join(tmpdir(), 'craft-slides-no-playwright-'));
  const deck = join(isolated, 'deck.html');
  const isolatedScript = join(isolated, 'plugin/scripts/screenshot-check.mjs');
  await mkdir(dirname(isolatedScript), { recursive: true });
  await copyFile(join(FIXTURES, 'clean.html'), deck);
  await copyFile(SCRIPT, isolatedScript);
  const env = { ...process.env };
  delete env.CRAFT_SLIDES_PLAYWRIGHT_ROOT;
  try {
    await execFileAsync(process.execPath, [isolatedScript, deck], {
      cwd: isolated,
      env,
      timeout: 30_000,
    });
    assert.fail('expected missing Playwright to exit 3');
  } catch (error) {
    assert.equal(error.code, 3, error.stderr || error.stdout);
    assert.match(error.stderr, /CRAFT_SLIDES_PLAYWRIGHT_ROOT/);
  }
});

test('missing deck fails before dependency/browser work', async () => {
  const result = await run('missing.html');
  assert.equal(result.code, 2);
  assert.match(result.stderr, /deck not found/i);
});

test('a deck with zero slides is rejected', async () => {
  const result = await run('zero-slides.html');
  assert.equal(result.code, 1);
  assert.equal(JSON.parse(result.stdout).clean, false);
});
