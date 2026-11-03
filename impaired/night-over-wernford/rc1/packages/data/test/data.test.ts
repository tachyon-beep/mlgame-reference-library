import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { afterAll, describe, expect, it } from 'vitest';
import { CardDatabase } from '../src/index.ts';
import { validateData } from '../src/validate.ts';

const pkgRoot = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const schemaDir = join(pkgRoot, 'schema');

/** Every check the gate runs, in order. Pinned exactly so a deleted/renamed check fails CI. */
const EXPECTED_CHECKS = [
  'schema cards', 'schema situations',
  '165 countable cards', '165 countable cards (meta.counts agrees)', '145 definitions', '145 definitions (meta.counts agrees)',
  '145 raw card entries', '30 situations', 'situation cards match situation dataset', '19 minor / 11 major',
  '48 reference cards', '48 reference cards (meta.counts agrees)', 'Troupe deck 40 copies', 'Troupe deck 40 copies (meta.counts agrees)',
  'World deck 40 copies', 'World deck 40 copies (meta.counts agrees)', 'Troupe deck 29 names', 'Troupe deck 29 names (meta.counts agrees)',
  'World deck 31 names', 'World deck 31 names (meta.counts agrees)', '6 starting crew', '6 starting crew (meta.counts agrees)',
  '16 specialists', '16 specialists (meta.counts agrees)', '28 holdings', '28 holdings (meta.counts agrees)',
  '4 attached permanents', '4 attached permanents (meta.counts agrees)', '4 token-only powers', '4 token-only powers (meta.counts agrees)',
  'byFamily crew (meta.counts agrees)', 'byFamily tool (meta.counts agrees)', 'byFamily troupePlan (meta.counts agrees)',
  'byFamily worldPower (meta.counts agrees)', 'byFamily worldPlan (meta.counts agrees)', 'byFamily attachedPermanent (meta.counts agrees)',
  'byFamily specialist (meta.counts agrees)', 'byFamily holding (meta.counts agrees)', 'byFamily situation (meta.counts agrees)',
  '13 rewards', '59 escalation entries', '8 faction musters present', '8 secured / 5 world rewards', 'unique card ids', 'unique situation ids',
  'situation card ids = situations.json ids',
  'family/kind/deck/countsToward/controller/copies coupling',
  'card keywords in RC1.0 vocabulary',
  'factioned cards carry a valid factionId',
  'behaviour primitives typed from the known vocabulary',
  'per-family required payload fields',
  'rewards resolve to correct-side holdings (outcome/winner coherent)',
  'escalation entries resolve to existing definitions',
  'escalation printed budgets (minor <=2 & no power; major <=3 & <=1 power)',
  'one World muster row per faction, each on a Situation',
  'panels valid (finalPosition, tier/tight/Hold, final/tight flags, hardRoutes/closed routes, clauses)',
];

const COUPLING = 'family/kind/deck/countsToward/controller/copies coupling';
const PANELS = 'panels valid (finalPosition, tier/tight/Hold, final/tight flags, hardRoutes/closed routes, clauses)';
const REWARDS = 'rewards resolve to correct-side holdings (outcome/winner coherent)';
const ESCALATION = 'escalation entries resolve to existing definitions';

describe('RC1.0 data package', () => {
  it('loads the extracted datasets', () => {
    const db = CardDatabase.load();
    expect(db.cards).toHaveLength(145);
    expect(db.situations).toHaveLength(30);
    expect(db.cardsByFamily('crew')).toHaveLength(6);
    expect(db.cardsByFamily('specialist')).toHaveLength(16);
    expect(db.cardsByFamily('holding')).toHaveLength(28);
  });

  it('passes the data validation gate with exactly the pinned checks', () => {
    const result = validateData();
    expect(result.ok, JSON.stringify(result.errors)).toBe(true);
    expect(result.checks.filter((c) => !c.ok)).toEqual([]);
    expect(result.checks.map((c) => c.name)).toEqual(EXPECTED_CHECKS);
  });

  it('has both decks at 40 copies', () => {
    const db = CardDatabase.load();
    const sum = (deck: 'troupe' | 'world') => db.deckEntries(deck).reduce((n, e) => n + e.copies, 0);
    expect(sum('troupe')).toBe(40);
    expect(sum('world')).toBe(40);
  });
});

/**
 * Mutation tests for the cross-reference checks: each case breaks one invariant in a temp copy of the data and
 * requires the named check to fail. A check that cannot be made to fail would not be a gate.
 */
describe('data gate catches semantically broken data (mutation tests)', () => {
  const tmp = mkdtempSync(join(tmpdir(), 'rc1-data-mut-'));
  afterAll(() => rmSync(tmp, { recursive: true, force: true }));
  type Doc = Record<string, any>;
  const pristine = () => ({
    cards: JSON.parse(readFileSync(join(pkgRoot, 'data/cards.json'), 'utf8')) as Doc,
    sits: JSON.parse(readFileSync(join(pkgRoot, 'data/situations.json'), 'utf8')) as Doc,
  });
  let n = 0;
  const run = (mutate: (cards: Doc[], sits: Doc[]) => void) => {
    const { cards, sits } = pristine();
    mutate(cards.cards, sits.situations);
    const dir = join(tmp, String(++n));
    cpSync(join(pkgRoot, 'data'), dir, { recursive: true });
    writeFileSync(join(dir, 'cards.json'), JSON.stringify(cards));
    writeFileSync(join(dir, 'situations.json'), JSON.stringify(sits));
    return validateData({ dataDir: dir, schemaDir });
  };
  const failed = (result: ReturnType<typeof validateData>) => result.checks.filter((c) => !c.ok).map((c) => c.name);
  const card = (cards: Doc[], pred: (c: Doc) => boolean) => cards.find(pred)!;
  const sit = (sits: Doc[], pred: (s: Doc) => boolean) => sits.find(pred)!;

  it('baseline temp copy passes', () => {
    expect(failed(run(() => {}))).toEqual([]);
  });

  const cases: [string, string, (cards: Doc[], sits: Doc[]) => void][] = [
    ['deck world on a troupeDeckCopy tool', COUPLING, (c) => { card(c, (x) => x.family === 'tool').deck = 'world'; }],
    ['3 copies of a reference specialist', COUPLING, (c) => { card(c, (x) => x.family === 'specialist').copies = 3; }],
    ['troupe plan relabelled worldPlan', COUPLING, (c) => { card(c, (x) => x.family === 'troupePlan').family = 'worldPlan'; }],
    ['holding controller differs from side', COUPLING, (c) => { const h = card(c, (x) => x.family === 'holding' && x.side === 'troupe'); h.controller = 'world'; }],
    ['unknown primitive type', 'behaviour primitives typed from the known vocabulary', (c) => { card(c, (x) => x.family === 'tool').behaviour.primitives.push({ type: 'totally-unknown-primitive', foo: 1 }); }],
    ['keyword outside vocabulary', 'card keywords in RC1.0 vocabulary', (c) => { card(c, (x) => x.family === 'tool').keywords.push('Arcanee'); }],
    ['factioned card with bogus factionId', 'factioned cards carry a valid factionId', (c) => { card(c, (x) => x.family === 'specialist').factionId = 'nowhere'; }],
    ['specialist with empty anchor', 'per-family required payload fields', (c) => { card(c, (x) => x.family === 'specialist').anchor = []; }],
    ['situation card id not in situations.json', 'situation card ids = situations.json ids', (c) => { card(c, (x) => x.family === 'situation').id = 'ghost-situation'; }],
    ['reward holdingId dangling', REWARDS, (_c, s) => { sit(s, (x) => x.reward).reward.holdingId = 'does-not-exist'; }],
    ['secured reward won by world', REWARDS, (_c, s) => { sit(s, (x) => x.reward?.outcome === 'secured').reward.winner = 'world'; }],
    ['reward points at the wrong-side holding', REWARDS, (c, s) => {
      const w = card(c, (x) => x.family === 'holding' && x.side === 'world');
      const r = sit(s, (x) => x.reward?.outcome === 'secured');
      Object.assign(r.reward, { holdingId: w.id, holdingName: w.rulesName });
      Object.assign(r.securedReward, { holdingId: w.id, holdingName: w.rulesName });
    }],
    ['securedReward convenience field disagrees', REWARDS, (_c, s) => { sit(s, (x) => x.reward?.outcome === 'secured').securedReward.holdingId = 'other'; }],
    ['escalation muster holdingId dangling', ESCALATION, (_c, s) => { sit(s, (x) => x.escalation.some((e: Doc) => e.type === 'musterPoint')).escalation.find((e: Doc) => e.type === 'musterPoint').holdingId = 'does-not-exist'; }],
    ['escalation powerToken -> non-power', ESCALATION, (c, s) => { sit(s, (x) => x.escalation.some((e: Doc) => e.type === 'powerToken')).escalation.find((e: Doc) => e.type === 'powerToken').powerId = card(c, (x) => x.family === 'tool').id; }],
    ['power token on a minor Situation', 'escalation printed budgets (minor <=2 & no power; major <=3 & <=1 power)', (_c, s) => {
      const minor = sit(s, (x) => x.tier === 'minor' && x.escalation.length === 1);
      const power = s.flatMap((x) => x.escalation).find((e: Doc) => e.type === 'powerToken');
      minor.escalation.push({ ...power, position: 'II' });
    }],
    ['muster role stripped from a holding', 'one World muster row per faction, each on a Situation', (c) => { const h = card(c, (x) => x.family === 'holding' && x.roles?.includes('musterPoint')); h.roles = h.roles.filter((r: string) => r !== 'musterPoint'); }],
    ['finalPosition V on a 4-panel Situation', PANELS, (_c, s) => { sit(s, (x) => x.positions.length === 4).finalPosition = 'V'; }],
    ['no panel flagged final', PANELS, (_c, s) => { const x = sit(s, () => true); x.positions[x.positions.length - 1].final = false; }],
    ['hardRoutes contradict printed hard flags', PANELS, (_c, s) => { const x = sit(s, () => true); x.hardRoutes.approach = x.hardRoutes.approach === 'A' ? 'B' : 'A'; }],
    ['route closed before tight', PANELS, (_c, s) => { sit(s, () => true).positions[0].routes.approach.B.closed = true; }],
    ['tight flag wrong', PANELS, (_c, s) => { sit(s, () => true).positions[0].tight = true; }],
    ['holdPosition not final-1', PANELS, (_c, s) => { sit(s, (x) => x.holdPosition === 'III' && x.finalPosition === 'IV').holdPosition = 'II'; }],
  ];

  it.each(cases)('%s -> fails "%s"', (_label, check, mutate) => {
    expect(EXPECTED_CHECKS).toContain(check);
    expect(failed(run(mutate))).toContain(check);
  });
});
