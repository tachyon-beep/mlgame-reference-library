// Mutation harness: break one data invariant at a time in a TEMP copy of systems/data and check whether the
// TypeScript data gate (packages/data/src/validate.ts) and the independent Python validator
// (systems/data/tools/validate.py) catch it. Canonical data is never modified.
//
//   npx tsx review2/repros/data-validator-mutation.ts
//
// Prints one row per mutation: BOTH / TS-only / PY-only / NEITHER, plus the check name that fired.
import { spawnSync } from 'node:child_process';
import { copyFileSync, cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { validateData } from '../../packages/data/src/validate.ts';

const root = new URL('../..', import.meta.url).pathname;
const tmp = mkdtempSync(join(tmpdir(), 'rc1-mut-'));
const sysData = join(tmp, 'systems/data');
cpSync(join(root, 'systems/data'), sysData, {
  recursive: true,
  filter: (src) => !src.includes('__pycache__'),
});
cpSync(join(root, 'systems/rules'), join(tmp, 'systems/rules'), { recursive: true });
copyFileSync(join(root, 'manual.md'), join(tmp, 'manual.md'));
copyFileSync(join(root, 'manual2.md'), join(tmp, 'manual2.md'));

const cardsPath = join(sysData, 'cards.json');
const sitsPath = join(sysData, 'situations.json');
const pristine = () => ({
  cards: JSON.parse(readFileSync(join(root, 'systems/data/cards.json'), 'utf8')) as any,
  sits: JSON.parse(readFileSync(join(root, 'systems/data/situations.json'), 'utf8')) as any,
});
const write = (d: { cards: any; sits: any }) => {
  writeFileSync(cardsPath, JSON.stringify(d.cards));
  writeFileSync(sitsPath, JSON.stringify(d.sits));
};
const tsGate = () => {
  const r = validateData({ dataDir: sysData, schemaDir: join(sysData, 'schema') });
  return r.checks.filter((c) => !c.ok).map((c) => c.name);
};
const pyGate = () => {
  const r = spawnSync('python3', [join(sysData, 'tools/validate.py')], { encoding: 'utf8' });
  const fails = (r.stdout.match(/^FAIL .*/gm) ?? []).map((l) => l.replace(/^FAIL {2}/, '').split(/ {2}\[/)[0]);
  if (r.status !== 0 && fails.length === 0) fails.push(`PYTHON EXIT ${r.status} (crash/uncaught)`);
  return { code: r.status, fails };
};

const first = (arr: any[], pred: (x: any) => boolean) => { const v = arr.find(pred); if (!v) throw new Error('fixture not found'); return v; };

let DOCS: any;
const mutations: { name: string; run: (c: any[], s: any[]) => void }[] = [
  { name: 'card: unknown extra key', run: (c) => { c[0].bogus = 1; } },
  { name: 'card: name removed', run: (c) => { delete c[0].name; } },
  { name: 'card: rulesName != name (alias drift)', run: (c) => { c[0].rulesName = c[0].name + ' (drifted)'; } },
  { name: 'card: troupe deck card moved to world deck', run: (c) => { first(c, (x) => x.family === 'tool').deck = 'world'; } },
  { name: 'card: countsToward relabelled (troupe->world)', run: (c) => { first(c, (x) => x.family === 'tool').countsToward = 'worldDeckCopy'; } },
  { name: 'card: reference specialist given 3 copies', run: (c) => { first(c, (x) => x.family === 'specialist').copies = 3; } },
  { name: 'card: holding controller contradicted by side', run: (c) => { const h = first(c, (x) => x.family === 'holding' && x.side === 'troupe'); h.controller = 'world'; } },
  { name: 'card: empty behaviour.primitives', run: (c) => { first(c, (x) => x.family === 'tool').behaviour.primitives = []; } },
  { name: 'card: unknown primitive type', run: (c) => { first(c, (x) => x.family === 'tool').behaviour.primitives.push({ type: 'totally-unknown-primitive', foo: 1 }); } },
  { name: 'card: primitive payload corrupted (adjustSupplies amount: "lots")', run: (c) => { const card = first(c, (x) => (x.behaviour?.primitives ?? []).some((p: any) => p.type === 'adjustSupplies')); card.behaviour.primitives.find((p: any) => p.type === 'adjustSupplies').amount = 'lots'; } },
  { name: 'card: crew effort = 0', run: (c) => { first(c, (x) => x.family === 'crew').effort = 0; } },
  { name: 'card: specialist payment removed', run: (c) => { delete first(c, (x) => x.family === 'specialist').payment; } },
  { name: 'card: attachedPermanent host replaced by nonsense', run: (c) => { first(c, (x) => x.family === 'attachedPermanent').host = 'does-not-exist'; } },
  { name: 'card: tokenCopy flag removed', run: (c) => { first(c, (x) => x.tokenCopy === true).tokenCopy = false; } },
  { name: 'meta: counts.countableCards = 164', run: () => { DOCS.cards.meta.counts.countableCards = 164; } },
  { name: 'meta: counts.decks.troupe.toolCopies = 11', run: () => { DOCS.cards.meta.counts.decks.troupe.toolCopies = 11; } },
  { name: 'meta: counts.byFamily.tool deleted', run: () => { delete DOCS.cards.meta.counts.byFamily.tool; } },
  { name: 'meta: powerTokenDefinitions[0].arrivalSources = []', run: () => { DOCS.cards.meta.powerTokenDefinitions[0].arrivalSources = []; } },
  { name: 'meta: powerTokenDefinitions[0].arrivalSources dangling name', run: () => { DOCS.cards.meta.powerTokenDefinitions[0].arrivalSources = ['No Such Situation']; } },
  { name: 'reward: holdingId dangling', run: (_c, s) => { first(s, (x) => x.reward).reward.holdingId = 'does-not-exist'; } },
  { name: 'reward: holdingName mismatched (id valid)', run: (_c, s) => { first(s, (x) => x.reward).reward.holdingName = 'Wrong Name'; } },
  { name: 'reward: securedReward convenience id disagrees', run: (_c, s) => { first(s, (x) => x.securedReward).securedReward.holdingId = 'other'; } },
  { name: 'reward: outcome/winner contradiction', run: (_c, s) => { const r = first(s, (x) => x.reward?.outcome === 'secured').reward; r.winner = 'world'; } },
  { name: 'situation: quiet added to a second Situation', run: (_c, s) => { first(s, (x) => !x.quiet).quiet = true; } },
  { name: 'situation: keywords += Arcane on non-Arcane Situation', run: (_c, s) => { const nonArcane = first(s, (x) => !x.keywords.includes('Arcane')); nonArcane.keywords.push('Arcane'); } },
  { name: 'situation: district.factionId swapped to another faction', run: (_c, s) => { first(s, (x) => x.district.factionId === 'river').district.factionId = 'commission'; } },
  { name: 'situation: securedAward = 5 (out of printed range)', run: (_c, s) => { first(s, () => true).securedAward = 5; } },
  { name: 'situation: worldAward = -1', run: (_c, s) => { first(s, () => true).worldAward = -1; } },
  { name: 'situation: source.line moved to line 1', run: (_c, s) => { first(s, () => true).source.lines = [1]; } },
  { name: 'escalation: position beyond finalPosition', run: (_c, s) => { const sit = first(s, (x) => x.escalation.length > 0); sit.escalation[0].position = 'V'; } },
  { name: 'escalation: grog factionId unknown id', run: (_c, s) => { const e = first(s, (x) => x.escalation.some((y: any) => y.type === 'grog')).escalation.find((y: any) => y.type === 'grog'); e.factionId = 'nowhere'; } },
  { name: 'escalation: atFinalPosition flipped true on non-final entry', run: (_c, s) => { const sit = first(s, (x) => x.escalation.some((e: any) => !e.atFinalPosition)); sit.escalation.find((e: any) => !e.atFinalPosition).atFinalPosition = true; } },
  { name: 'escalation: negative? duplicate muster row on one Situation', run: (_c, s) => { const sit = first(s, (x) => x.escalation.some((e: any) => e.type === 'musterPoint')); const m = sit.escalation.find((e: any) => e.type === 'musterPoint'); sit.escalation.push({ ...m }); } },
  { name: 'situation: hardRoutes key removed', run: (_c, s) => { delete first(s, () => true).hardRoutes.approach; } },
  { name: 'situation: holdEffects position invalid', run: (_c, s) => { const sit = first(s, (x) => x.holdEffects.length > 0); sit.holdEffects[0].position = 'VII'; } },
  { name: 'panel: route hard flag flipped', run: (_c, s) => { const p = first(s, () => true).positions[0].routes.approach; p.A.hard = !p.A.hard; } },
  { name: 'panel: capability level 4', run: (_c, s) => { first(s, () => true).positions[0].routes.approach.A.capabilities[0].level = 4; } },
  { name: 'panel: final flag removed', run: (_c, s) => { const sit = first(s, () => true); sit.positions[sit.positions.length - 1].final = false; } },
];

// baseline
write(pristine());
const baseTs = tsGate();
const basePy = pyGate();
console.log(`tmp tree: ${tmp}`);
console.log(`baseline: TS ${baseTs.length === 0 ? 'PASS' : 'FAIL ' + baseTs.join(';')} | PY ${basePy.code === 0 ? 'PASS' : 'FAIL ' + basePy.fails.join(';')}`);
console.log('');
const rows: string[][] = [];
for (const m of mutations) {
  const d = pristine();
  DOCS = d;
  try {
    m.run(d.cards.cards, d.sits.situations);
    write(d);
    const ts = tsGate();
    const py = pyGate();
    const who = ts.length && !py.fails.length ? 'TS-only' : !ts.length && py.fails.length ? 'PY-only' : ts.length && py.fails.length ? 'BOTH' : 'NEITHER';
    const detail = `${ts.length ? 'TS: ' + ts.join(' / ') : 'TS: -'}${py.fails.length ? ' | PY: ' + py.fails.join(' / ') : ' | PY: -'}`;
    rows.push([m.name, who, detail]);
  } catch (e) {
    rows.push([m.name, 'ERROR', String(e)]);
  }
}
for (const [n, w, d] of rows) console.log(`${w.padEnd(8)} ${n}\n         ${d}`);
rmSync(tmp, { recursive: true, force: true });
