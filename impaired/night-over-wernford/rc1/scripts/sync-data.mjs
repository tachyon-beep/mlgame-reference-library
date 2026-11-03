import { copyFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
const root = new URL('..', import.meta.url).pathname;
const pairs = [
  ['systems/data/cards.json', 'packages/data/data/cards.json'],
  ['systems/data/situations.json', 'packages/data/data/situations.json'],
  ['systems/data/schema/card.schema.json', 'packages/data/schema/card.schema.json'],
  ['systems/data/schema/situation.schema.json', 'packages/data/schema/situation.schema.json'],
  ['systems/data/schema/game-state.schema.json', 'packages/data/schema/game-state.schema.json'],
];
for (const [src, dst] of pairs) {
  const out = join(root, dst);
  mkdirSync(dirname(out), { recursive: true });
  copyFileSync(join(root, src), out);
  console.log('synced', dst);
}
