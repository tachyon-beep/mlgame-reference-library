import type { SituationDefinition } from '@rc1/data';
import type { EngineContext, GameEvent, GameState, SituationState } from './types.ts';

const POS_LABEL = ['I', 'II', 'III', 'IV', 'V'];

/** Resolve a Situation's panel effect at a printed position (handles sameAs). */
export function panelEffectAt(def: SituationDefinition, position: number): any | null {
  const label = POS_LABEL[position - 1];
  const direct: any = (def.positions[position - 1] as any)?.panelEffect;
  if (direct && !direct.sameAs) return direct;
  const effects: any[] = (def.panelEffects ?? []) as any[];
  const target = direct?.sameAs ?? label;
  const fromDef = effects.find((e) => e.position === target);
  if (fromDef?.sameAs) return effects.find((e) => e.position === fromDef.sameAs) ?? null;
  return fromDef ?? direct ?? null;
}

export interface GlobalPanelState {
  gainSupplies?: number;
  drawCards?: number;
  /** Largest live global Costly on paid Day actions (e.g. Reorganisation). */
  dayCostly: number;
  /** Largest live global Cheap / Costly on Plan payments (e.g. Open exchange, Conflicting commitments). */
  planCheap: number;
  planCostly: number;
  keywords: Set<string>;
}

/** Global/scoped panel effects currently active on live Situations. */
export function globalPanelState(ctx: EngineContext, state: GameState): GlobalPanelState {
  const out: GlobalPanelState = { dayCostly: 0, planCheap: 0, planCostly: 0, keywords: new Set() };
  for (const sit of state.situations.filter((s) => s.live)) {
    const def = ctx.data.getSituation(sit.definitionId);
    const effect = panelEffectAt(def, sit.position);
    if (!effect) continue;
    if (effect.gainSupplies?.amount) out.gainSupplies = Math.max(out.gainSupplies ?? 0, Number(effect.gainSupplies.amount));
    if (effect.drawAction?.amount) out.drawCards = Math.max(out.drawCards ?? 0, Number(effect.drawAction.amount));
    // Largest of each kind, never summed (manual ch. 12 "Payment order").
    if (effect.dayActionPriceModifier?.costly) out.dayCostly = Math.max(out.dayCostly, Number(effect.dayActionPriceModifier.costly));
    if (effect.planPriceModifier?.cheap) out.planCheap = Math.max(out.planCheap, Number(effect.planPriceModifier.cheap));
    if (effect.planPriceModifier?.costly) out.planCostly = Math.max(out.planCostly, Number(effect.planPriceModifier.costly));
  }
  return out;
}

/** Keywords active at a Situation from its accumulated printed panels. */
export function situationKeywords(ctx: EngineContext, sit: SituationState): Set<string> {
  const def = ctx.data.getSituation(sit.definitionId);
  const set = new Set<string>();
  for (let pos = 1; pos <= sit.position; pos++) {
    const effect = panelEffectAt(def, pos);
    if (!effect) continue;
    if (effect.removesKeyword) set.delete(String(effect.removesKeyword));
    if (effect.grantsKeyword) set.add(String(effect.grantsKeyword));
  }
  return set;
}

export function panelBarredTools(ctx: EngineContext, state: GameState, situationId: string, stage: string): boolean {
  const sit = state.situations.find((s) => s.id === situationId && s.live);
  if (!sit) return false;
  const def = ctx.data.getSituation(sit.definitionId);
  const effect = panelEffectAt(def, sit.position);
  if (!effect?.barred) return false;
  if (effect.timing === 'securingChallenge' && stage !== 'securing') return false;
  return effect.barred === 'tools';
}

/** Aftermath step 4 printed panel effects (Funding). */
export function applyAftermathStep4Panels(ctx: EngineContext, state: GameState, events: GameEvent[]): void {
  for (const sit of state.situations.filter((s) => s.live).sort((a, b) => a.creationOrder - b.creationOrder)) {
    const def = ctx.data.getSituation(sit.definitionId);
    const effects = (def.holdEffects ?? []) as any[];
    for (const e of effects) {
      if (e.effectName !== 'Funding' || e.timing !== 'aftermathStep4') continue;
      if (sit.position < 2 || sit.position > 3) continue; // live at II or III
      if (sit.fundingMarker === 'used') continue;
      sit.fundingMarker = 'used';
      const before = state.players.world.resources.supplies;
      state.players.world.resources.supplies = Math.min(12, before + 2);
      events.push({ type: 'SuppliesGained', payload: { seat: 'world', amount: state.players.world.resources.supplies - before, capped: state.players.world.resources.supplies === 12, source: 'Funding', situationId: sit.id }, visibility: 'public', seq: state.log.seq + events.length });
    }
  }
}
