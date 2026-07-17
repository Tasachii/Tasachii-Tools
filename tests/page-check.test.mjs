import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { mkdtemp } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';
import test from 'node:test';

const execFileAsync = promisify(execFile);
const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const SCRIPT = join(ROOT, 'plugins/craft-html/skills/craft-html/scripts/page-check.mjs');
const FIXTURES = join(ROOT, 'tests/fixtures/craft-html');

async function run(name, args = []) {
  try {
    const { stdout, stderr } = await execFileAsync(
      process.execPath,
      [SCRIPT, join(FIXTURES, name), await mkdtemp(join(tmpdir(), 'craft-html-shots-')), ...args],
      { cwd: ROOT, env: process.env, timeout: 60_000 },
    );
    return { code: 0, stdout, stderr };
  } catch (error) {
    return { code: error.code, stdout: error.stdout, stderr: error.stderr };
  }
}

test('a cleanly responsive page passes at every viewport', async () => {
  const result = await run('clean.html');
  assert.equal(result.code, 0, result.stderr || result.stdout);
  const report = JSON.parse(result.stdout);
  assert.equal(report.clean, true);
  assert.equal(report.viewports.length, 3);
});

test('horizontal overflow fails with actionable metrics', async () => {
  const result = await run('overflow.html');
  assert.equal(result.code, 1, result.stderr || result.stdout);
  const { problems } = JSON.parse(result.stdout);
  assert.ok(problems.length > 0, 'expected at least one failing viewport');
  assert.equal(problems[0].viewport, '390x844');
  assert.ok(problems[0].docOverflowX > 2, `docOverflowX was ${problems[0].docOverflowX}`);
  assert.ok(problems[0].bleeders.includes('#wide'), problems[0].bleeders.join(' '));
});

test('a missing page fails before any browser work', async () => {
  const result = await run('does-not-exist.html');
  assert.equal(result.code, 2);
  assert.match(result.stderr, /page not found/i);
});

test('no argument prints usage and exits 2', async () => {
  try {
    await execFileAsync(process.execPath, [SCRIPT], { cwd: ROOT, timeout: 30_000 });
    assert.fail('expected a usage error');
  } catch (error) {
    assert.equal(error.code, 2, error.stderr || error.stdout);
    assert.match(error.stderr, /usage/i);
  }
});
