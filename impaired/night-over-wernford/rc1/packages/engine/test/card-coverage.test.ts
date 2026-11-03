import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { CardDatabase, PRIMITIVE_PAYLOADS, PRIMITIVE_TYPES, primitivePayloadChecker } from '@rc1/data';

/**
 * Hard data-coverage gate: every card must be classified, every primitive must be
 * known to the engine (or data-only), and non-Situation cards must not be bespoke.
 *
 * N4 (CODE-REVIEW-2): beyond vocabulary, the payload keys the engine computes state from are bound to the data
 * contract — ENGINE_READS lists, per primitive type, the keys an engine reader dereferences (file cited); each must be a
 * REQUIRED key of the closed payload table (packages/data/src/primitives.ts), every shipped primitive must satisfy that
 * table, and clause payloads the engine turns into contributions must be non-empty and well-formed. Emptying a tool's
 * `toolProfile.contribution` therefore fails here and in validateData. Limitation: the engine has no exported
 * handler registry, so ENGINE_READS and SUPPORTED remain hand-maintained lists checked against the data, not
 * derived from engine code.
 */
const DATA_ONLY = new Set(['grog', 'situationDefinition', 'holdingProfile', 'creatureProfile', 'rewardHolding', 'musterPoint', 'powerToken', 'specialistToken', 'anchor', 'drive']);
const SUPPORTED = new Set([
  ...DATA_ONLY,
  'attachPassive', 'barredTools', 'capabilityChoice', 'contribute', 'createHolding', 'enhanceHolding', 'gainHolding', 'gainPoint',
  'drawCards', 'discardCards', 'reveal', 'removeFatigue', 'restoreEffort', 'adjustSupplies', 'containStrain', 'stun',
  'suppressContribution', 'restrictRole', 'preventAttempt', 'negateAttempt', 'counterMagic', 'cancelIntervention',
  'satisfyClause', 'movePower', 'movePreparedPlan', 'modifyRequirement', 'forcedChoice', 'priceModifier', 'recruitPriceModifier',
  'powerIntervention', 'specialistIntervention', 'toolProfile', 'panelEffect',
]);

/** Payload keys engine readers dereference to compute state (reader in comment). */
const ENGINE_READS: Record<string, string[]> = {
  toolProfile: ['contribution'], // challenge.ts toolCapabilities
  anchor: ['clauses'], // anchor profile (data-only mirror of card.anchor; validateData cross-checks)
  creatureProfile: ['capabilities', 'effort'], // mirror of crew capabilities/effort
  adjustSupplies: ['side', 'amount'], // effects.ts executeDayPlan, challenge.ts parseEffect suppliesAdjust
  containStrain: ['amount'], // challenge.ts parseEffect contain
  drawCards: ['count'], discardCards: ['count'], // effects.ts executeDayPlan
  reveal: ['target', 'count'], // effects.ts reveal; challenge.ts Reply 'preparedPlan'
  createHolding: ['destination'], // effects.ts createHolding
  enhanceHolding: ['options'], // effects.ts enhanceHolding
  gainHolding: ['choice'], // effects.ts gainHolding
  modifyRequirement: ['operation'], // challenge.ts parseEffect
  forcedChoice: ['options'], // challenge.ts parseEffect forcedOptions
  suppressContribution: ['target'], // challenge.ts parseEffect suppress scope
  // contribute: challenge.ts reads required/options (one of them is enforced by the table's anyOf), castOnInvocation, requires.
  // restoreEffort: only `target` is compared (optional, enum); amounts are hard-coded by Plan name (challenge.ts Reply).
  // satisfyClause / removeFatigue: keyed on the type (removeFatigue also reads optional requiresFatigued).
};

describe('card data coverage gate', () => {
  const db = CardDatabase.load();
  it('engine-known primitive set equals the data vocabulary (validateData enforces the vocabulary on the data)', () => {
    expect([...SUPPORTED].sort()).toEqual([...PRIMITIVE_TYPES].sort());
  });

  it('every primitive type is known to the engine/data layer', () => {
    const unknown = new Set<string>();
    for (const card of db.cards) {
      for (const p of (card.behaviour?.primitives ?? []) as any[]) {
        if (!SUPPORTED.has(String(p.type))) unknown.add(`${card.family}:${card.rulesName}:${p.type}`);
      }
    }
    expect([...unknown]).toEqual([]);
  });

  it('only Situations use custom resolvers (all panel effects are understood)', () => {
    const custom = db.cards.filter((c) => c.behaviour?.custom);
    expect(custom.every((c) => c.family === 'situation')).toBe(true);
  });

  it('every card is executable or pure data', () => {
    for (const card of db.cards) {
      const prims = (card.behaviour?.primitives ?? []) as unknown[];
      expect(prims.length, `${card.family}/${card.rulesName} has no behaviour mapping`).toBeGreaterThan(0);
      for (const p of prims) {
        expect(p !== null && typeof p === 'object' && typeof (p as { type?: unknown }).type === 'string', `${card.rulesName}: malformed primitive`).toBe(true);
      }
    }
  });

  it('all family contracts are present', () => {
    for (const card of db.cardsByFamily('crew')) expect(card.effort).toBeGreaterThan(0);
    for (const card of db.cardsByFamily('tool')) expect((card.behaviour?.primitives ?? []).some((p: any) => p.type === 'toolProfile')).toBe(true);
    for (const card of db.cardsByFamily('specialist')) {
      expect(Array.isArray(card.anchor) && card.anchor.length > 0, `${card.rulesName} anchor`).toBe(true);
      for (const a of card.anchor ?? []) expect(typeof a.capability === 'string' && a.level > 0, `${card.rulesName} anchor clause`).toBe(true);
    }
    for (const card of db.cardsByFamily('holding')) {
      expect(typeof card.grogProfile?.name === 'string' && card.grogProfile.name.length > 0, `${card.rulesName} grogProfile`).toBe(true);
      expect(card.side === 'troupe' || card.side === 'world', `${card.rulesName} side`).toBe(true);
    }
    for (const card of db.cardsByFamily('worldPower')) expect((card.behaviour?.primitives ?? []).some((p: any) => p.type === 'anchor')).toBe(true);
    expect(db.cardsByFamily('situation')).toHaveLength(30);
  });

  it('contribute must offer clauses through required and/or options (anyOf)', () => {
    expect(JSON.stringify(PRIMITIVE_PAYLOADS.contribute!.extra)).toContain('"required":["required"]');
    expect(JSON.stringify(PRIMITIVE_PAYLOADS.contribute!.extra)).toContain('"required":["options","chooseAt"]');
  });

  it('every engine-read payload key is a required key of the closed payload table (N4)', () => {
    for (const [type, keys] of Object.entries(ENGINE_READS)) {
      expect(PRIMITIVE_PAYLOADS[type], type).toBeDefined();
      expect(keys.filter((k) => !PRIMITIVE_PAYLOADS[type]!.required.includes(k)), type).toEqual([]);
    }
  });

  it('every shipped primitive satisfies its closed payload definition (same checker as validateData)', () => {
    const schema = JSON.parse(readFileSync(new URL('../../data/schema/card.schema.json', import.meta.url), 'utf8'));
    const check = primitivePayloadChecker(schema);
    const bad: string[] = [];
    for (const card of db.cards) for (const p of (card.behaviour?.primitives ?? []) as unknown[]) {
      const errs = check(p);
      if (errs.length) bad.push(`${card.id}: ${errs.join('; ')}`);
    }
    expect(bad).toEqual([]);
  });

  it('tool contributions the engine reads are non-empty, well-formed and match the printed contribution', () => {
    const CAPS = ['lockwork', 'stealth', 'influence', 'force', 'lore', 'magic'];
    for (const card of db.cardsByFamily('tool')) {
      const profile = ((card.behaviour?.primitives ?? []) as any[]).find((p) => p.type === 'toolProfile');
      const clauses = (profile?.contribution ?? []) as { capability: string; level: number }[];
      expect(clauses.length, `${card.rulesName} toolProfile.contribution`).toBeGreaterThan(0);
      for (const c of clauses) expect(CAPS.includes(c.capability) && Number.isInteger(c.level) && c.level >= 1 && c.level <= 3, `${card.rulesName} clause ${JSON.stringify(c)}`).toBe(true);
      expect(clauses, `${card.rulesName} toolProfile vs contribution`).toEqual(card.contribution);
    }
  });
});
