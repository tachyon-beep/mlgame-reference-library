// Robustness probes for scripts/sync-data.mjs (byte-identical drift gate), run on a THROWAWAY mirrored tree so no
// workspace file is touched. Proves: missing/edited generated copies fail --check; an edit to the canonical source
// fails --check; the script does not detect stale/extra generated files that are no longer in its pair list; a
// missing canonical source throws an uncaught ENOENT stack instead of a clean error.
//
//   node review2/repros/data-sync-check.mjs
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { execFileSync } from 'node:child_process';

const REPO = new URL('../..', import.meta.url).pathname;
const tmp = mkdtempSync(join(tmpdir(), 'rc1-sync-'));
const pairs = [
  ['systems/data/cards.json', 'packages/data/data/cards.json'],
  ['systems/data/situations.json', 'packages/data/data/situations.json'],
  ['systems/data/schema/card.schema.json', 'packages/data/schema/card.schema.json'],
  ['systems/data/schema/situation.schema.json', 'packages/data/schema/situation.schema.json'],
];
const put = (rel, text) => { mkdirSync(dirname(join(tmp, rel)), { recursive: true }); writeFileSync(join(tmp, rel), text); };
const reset = () => {
  put('scripts/sync-data.mjs', readFileSync(join(REPO, 'scripts/sync-data.mjs'), 'utf8'));
  for (const [src, dst] of pairs) put(dst, readFileSync(join(REPO, src), 'utf8'));
  for (const [src] of pairs) put(src, readFileSync(join(REPO, src), 'utf8'));
};
const run = (args = ['--check']) => {
  try {
    const out = execFileSync('node', [join(tmp, 'scripts/sync-data.mjs'), ...args], { cwd: tmp, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
    return { code: 0, out, err: '' };
  } catch (e) { return { code: e.status ?? -1, out: e.stdout ?? '', err: e.stderr ?? '' }; }
};
const show = (label, r) => {
  const first = (r.out + r.err).trim().split('\n').find((l) => /DRIFT|ok |sync check|ENOENT|Error/.test(l)) ?? '';
  console.log(`${r.code === 0 ? 'PASS' : 'FAIL'}  ${label}  (exit ${r.code})  ${first.trim()}`);
};

reset(); show('baseline mirrored tree', run());
reset(); writeFileSync(join(tmp, 'packages/data/data/cards.json'), readFileSync(join(tmp, 'packages/data/data/cards.json'), 'utf8') + '\n'); show('generated copy edited', run());
reset(); writeFileSync(join(tmp, 'systems/data/situations.json'), readFileSync(join(tmp, 'systems/data/situations.json'), 'utf8') + '\n'); show('canonical source edited (drift)', run());
reset(); rmSync(join(tmp, 'packages/data/schema/situation.schema.json')); show('generated copy missing', run());
reset(); put('packages/data/schema/game-state.schema.json', '{"stale":true}'); show('extra stale generated file in target dir', run());
reset(); rmSync(join(tmp, 'systems/data/cards.json')); show('canonical source missing', run());
rmSync(tmp, { recursive: true, force: true });
