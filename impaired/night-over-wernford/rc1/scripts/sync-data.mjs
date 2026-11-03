// Copies the canonical datasets/schemas in systems/data into packages/data (the generated copies).
//   node scripts/sync-data.mjs           copy (npm run sync:data)
//   node scripts/sync-data.mjs --check   byte-compare only; exit 1 if any copy is missing or differs (CI)
import { copyFileSync, existsSync, mkdirSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('..', import.meta.url));
const check = process.argv.includes('--check');
/** @type {[string, string][]} */
const pairs = [
  ['systems/data/cards.json', 'packages/data/data/cards.json'],
  ['systems/data/situations.json', 'packages/data/data/situations.json'],
  ['systems/data/schema/card.schema.json', 'packages/data/schema/card.schema.json'],
  ['systems/data/schema/situation.schema.json', 'packages/data/schema/situation.schema.json'],
  ['systems/data/schema/game-state.schema.json', 'packages/data/schema/game-state.schema.json'],
];

let drift = 0;
for (const [src, dst] of pairs) {
  const from = join(root, src);
  const out = join(root, dst);
  if (check) {
    const same = existsSync(out) && readFileSync(from).equals(readFileSync(out));
    if (same) console.log(`ok     ${dst}`);
    else { drift++; console.error(`DRIFT  ${dst} differs from ${src}`); }
    continue;
  }
  mkdirSync(dirname(out), { recursive: true });
  copyFileSync(from, out);
  console.log('synced', dst);
}
if (check) {
  if (drift) {
    console.error(`\n${drift} generated file(s) out of sync with systems/data; run \`npm run sync:data\`.`);
    process.exit(1);
  }
  console.log('\nsync check: packages/data copies match systems/data');
}
