import { describe, expect, it } from 'vitest';
import { CardDatabase, PRIMITIVE_TYPES } from '@rc1/data';

/**
 * Hard data-coverage gate: every card must be classified, every primitive must be
 * known to the engine (or data-only), and non-Situation cards must not be bespoke.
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
});
