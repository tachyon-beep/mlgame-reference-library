// Independent verification of the vector-coverage gate (scripts/vector-coverage.mjs --check) by running it on a
// THROWAWAY copy of the repo inputs. Proves the gate actually fails on: below-floor coverage, phantom IDs, a new
// spec suite without a floor, and a stale generated report; and that an above-floor suite is only a note.
//
//   node review2/repros/data-vector-coverage-gate.mjs
import { cpSync, mkdtempSync, readdirSync, readFileSync, rmSync, symlinkSync, writeFileSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { execFileSync } from 'node:child_process';

const REPO = new URL('../..', import.meta.url).pathname;
const FILES = [
  'scripts/vector-coverage.mjs', 'scripts/vector-floors.json', '.github/workflows/ci.yml',
  'playwright.config.ts', 'systems/testing/VECTOR-COVERAGE.md',
  'systems/testing/vectors/core-loop.md', 'systems/testing/vectors/creatures-holdings.md',
  'systems/testing/vectors/aftermath.md', 'systems/testing/vectors/client-ux.md',
  'e2e/client.spec.ts', 'e2e/phone.spec.ts',
  'packages/engine/test/vectors/registry.ts',
];
const tmp = mkdtempSync(join(tmpdir(), 'rc1-cov-'));
const copyFile = (rel) => { mkdirSync(dirname(join(tmp, rel)), { recursive: true }); cpSync(join(REPO, rel), join(tmp, rel)); };
const reset = () => {
  for (const e of readdirSync(tmp)) if (e !== 'node_modules') rmSync(join(tmp, e), { recursive: true, force: true });
  for (const f of FILES) copyFile(f);
};
try { symlinkSync(join(REPO, 'node_modules'), join(tmp, 'node_modules'), 'dir'); } catch { /* exists */ }
const run = () => {
  try {
    const out = execFileSync('node', [join(tmp, 'scripts/vector-coverage.mjs'), '--check'], { cwd: tmp, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
    return { code: 0, out, err: '' };
  } catch (e) {
    return { code: e.status ?? -1, out: e.stdout ?? '', err: e.stderr ?? '' };
  }
};
const show = (label, r) => {
  const lines = `${r.out}${r.err}`.trim().split('\n').filter((l) => /FAIL|PASS|vector coverage:|note:/.test(l));
  console.log(`${r.code === 0 ? 'PASS' : 'FAIL'}  ${label}  (exit ${r.code})${lines.length ? '\n      ' + lines.join('\n      ') : ''}`);
};

reset(); show('baseline committed tree', run());

reset();
{ // raise the client floor above actual coverage
  const p = join(tmp, 'scripts/vector-floors.json');
  const floors = JSON.parse(readFileSync(p, 'utf8')); floors.client += 1;
  writeFileSync(p, JSON.stringify(floors, null, 2));
}
show('client floor raised by 1', run());

reset();
{ // lower a floor: coverage is above it -> note only, still passes
  const p = join(tmp, 'scripts/vector-floors.json');
  const floors = JSON.parse(readFileSync(p, 'utf8')); floors.core -= 4;
  writeFileSync(p, JSON.stringify(floors, null, 2));
}
show('core floor lowered (coverage above floor)', run());

reset();
{ // a test claims an ID no spec defines
  const p = join(tmp, 'e2e/client.spec.ts');
  const src = readFileSync(p, 'utf8');
  writeFileSync(p, src.replace(/test\('/, "test('CLIENT-UX-VEC-999 "));
}
show('phantom client ID in a test title', run());

reset();
{ // a new spec suite appears with no floor
  writeFileSync(join(tmp, 'systems/testing/vectors/deployment.md'), '# Deployment vectors\n\n### DEP-VEC-001 — smoke\n');
}
show('new vectors suite without a floor', run());

reset();
{ // generated report is stale
  const p = join(tmp, 'systems/testing/VECTOR-COVERAGE.md');
  writeFileSync(p, readFileSync(p, 'utf8').replace('| core | 58 | 54 | 93% |', '| core | 58 | 50 | 86% |'));
}
show('stale VECTOR-COVERAGE.md', run());

reset();
rmSync(tmp, { recursive: true, force: true });
