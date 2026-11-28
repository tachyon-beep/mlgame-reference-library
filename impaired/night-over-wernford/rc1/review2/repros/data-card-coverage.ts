// Evidence for the "card-coverage gate is vocabulary-level, not behaviour-level" finding.
//   1. How many definitions are never named anywhere in the test corpus (registry/e2e/unit tests).
//   2. `behaviour.primitives[]` payloads are schema-typed as `{type: string, ...anything}` and validateData only
//      checks the `type` vocabulary; a corrupted payload passes both data gates.
//   3. `card-coverage.test.ts` would still pass for a card whose primitive payload was replaced with an empty
//      contribution, which silently removes the card's engine effect (engine reads toolProfile.contribution).
//
//   npx tsx review2/repros/data-card-coverage.ts
import { execSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { CardDatabase, PRIMITIVE_TYPES } from '../../packages/data/src/index.ts';
import { validateData } from '../../packages/data/src/validate.ts';

const REPO = new URL('../..', import.meta.url).pathname;
const db = CardDatabase.load();

// ---- 1. corpus scan
const files = execSync("git ls-files 'packages/**/*.test.ts' 'e2e/*.ts' 'packages/engine/test/*.ts' 'packages/testkit/test/*.ts'", { cwd: REPO, encoding: 'utf8' }).trim().split('\n');
const corpus = files.map((f) => readFileSync(join(REPO, f), 'utf8')).join('\n');
const never = db.cards.filter((c) => ![c.id, c.name, c.rulesName].some((n) => n && corpus.includes(n)));
console.log(`test corpus files: ${files.length}`);
console.log(`definitions never named in the test corpus: ${never.length}/${db.cards.length}`);
console.log('  by family:', Object.entries(never.reduce((m: Record<string, number>, c) => ({ ...m, [c.family]: (m[c.family] ?? 0) + 1 }), {})).map(([k, v]) => `${k}=${v}`).join(' '));
console.log('  sample:', never.slice(0, 6).map((c) => `${c.family}/${c.id}`).join(', '));

// ---- 2. primitive payload schema
const schema = JSON.parse(readFileSync(join(REPO, 'systems/data/schema/card.schema.json'), 'utf8'));
console.log(`\ncard.schema $defs.effect = ${JSON.stringify(schema.$defs.effect)}`);
const prims = db.cards.flatMap((c) => ((c.behaviour?.primitives ?? []) as Record<string, unknown>[]).map((p) => ({ card: c.id, p })));
const payloadKeys = new Set(prims.flatMap(({ p }) => Object.keys(p).filter((k) => k !== 'type')));
console.log(`primitives: ${prims.length}; distinct payload keys the gate does not validate: ${payloadKeys.size}`);
console.log(`  keys: ${[...payloadKeys].sort().join(', ')}`);
console.log(`PRIMITIVE_TYPES vocabulary size: ${PRIMITIVE_TYPES.length}`);

// ---- 3. mutate a tool's effect payload in a temp copy; both gates + the card-coverage.test rules still pass
const tmp = mkdtempSync(join(tmpdir(), 'rc1-cardcov-'));
try {
  cpSync(join(REPO, 'systems/data'), join(tmp, 'data'), { recursive: true });
  const cardsDoc = JSON.parse(readFileSync(join(tmp, 'data/cards.json'), 'utf8'));
  const tool = cardsDoc.cards.find((c: any) => c.family === 'tool');
  const before = structuredClone(tool.behaviour.primitives);
  tool.behaviour.primitives = before.map((p: any) => (p.type === 'toolProfile' ? { type: 'toolProfile', contribution: [], dayPassive: null } : p));
  writeFileSync(join(tmp, 'data/cards.json'), JSON.stringify(cardsDoc));
  const result = validateData({ dataDir: join(tmp, 'data'), schemaDir: join(tmp, 'data/schema') });
  console.log(`\nmutated tool ${tool.id}: validateData ok=${result.ok} failed=${result.checks.filter((c) => !c.ok).map((c) => c.name).join(';') || '-'}`);
  const mutatedDb = CardDatabase.load(join(tmp, 'data'));
  const mutated = mutatedDb.getCard(tool.id);
  // card-coverage.test.ts rules: every primitive known + tools carry a toolProfile primitive + custom only on Situations
  const DATA_ONLY = new Set(['grog', 'situationDefinition', 'holdingProfile', 'creatureProfile', 'rewardHolding', 'musterPoint', 'powerToken', 'specialistToken', 'anchor', 'drive']);
  const known = ((mutated.behaviour?.primitives ?? []) as any[]).every((p) => { const t = String(p.type); return DATA_ONLY.has(t) || PRIMITIVE_TYPES.includes(t); });
  const toolHasProfile = ((mutated.behaviour?.primitives ?? []) as any[]).some((p) => p.type === 'toolProfile');
  console.log(`mutated card would pass card-coverage.test.ts rules: primitive-types-known=${known} toolProfile-present=${toolHasProfile}`);
  console.log(`engine reads toolProfile.contribution from behaviour.primitives (packages/engine/src/challenge.ts:1136) -> effect contribution now [] (before ${JSON.stringify(before.find((p: any) => p.type === 'toolProfile')?.contribution)})`);
} finally {
  rmSync(tmp, { recursive: true, force: true });
}
