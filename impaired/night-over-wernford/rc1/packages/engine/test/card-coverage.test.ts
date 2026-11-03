import { describe, expect, it } from 'vitest';
import { CardDatabase } from '@rc1/data';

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
      const prims = (card.behaviour?.primitives ?? []) as any[];
      expect(prims.length, `${card.family}/${card.rulesName} has no behaviour mapping`).toBeGreaterThan(0);
    }
  });

  it('all family contracts are present', () => {
    for (const card of db.cardsByFamily('crew')) expect(card.effort).toBeGreaterThan(0);
    for (const card of db.cardsByFamily('tool')) expect((card.behaviour?.primitives ?? []).some((p: any) => p.type === 'toolProfile')).toBe(true);
    for (const card of db.cardsByFamily('specialist')) expect(typeof card.anchor).toBe('object');
    for (const card of db.cardsByFamily('holding')) expect((card as any).grogProfile).toBeTruthy();
    for (const card of db.cardsByFamily('worldPower')) expect((card.behaviour?.primitives ?? []).some((p: any) => p.type === 'anchor')).toBe(true);
    expect(db.cardsByFamily('situation')).toHaveLength(30);
  });
});
