import { findPreparedPlan, takeFromHand } from './cards.ts';
import type { CardDefinition } from '@rc1/data';
import type { Clause, EngineContext, GameEvent, GameState, PermanentRef, PreparedPlan, Seat } from './types.ts';

const clone = <T>(v: T): T => structuredClone(v);
function emit(state: GameState, events: GameEvent[], type: string, payload: Record<string, unknown> = {}, visibility: GameEvent['visibility'] = 'public'): void {
  events.push({ type, payload, visibility, seq: state.log.seq + events.length });
}
function holdingCardByName(ctx: EngineContext, name: string): CardDefinition | undefined {
  return ctx.data.findCard((c) => c.family === 'holding' && c.rulesName === name);
}
function zoneOf(state: GameState, id: string) { return state.situations.find((s) => s.id === id && s.live); }
function addHoldingToken(state: GameState, ctx: EngineContext, card: CardDefinition, controller: Seat, destination: 'covenant' | { situationId: string }): { ok: true; ref: PermanentRef } | { ok: false; error: string } {
  const ref: PermanentRef = {
    kind: 'holding', id: `hold-${++state.tokenCounter}`, definitionId: card.id, rulesName: card.rulesName,
    controller, owner: controller, face: 'up', isToken: true, role: 'permanent',
  };
  if (destination === 'covenant') {
    if (state.covenant.holdings.length >= 4) return { ok: false, error: 'The covenant already holds four holdings.' };
    state.covenant.holdings.push(ref);
    return { ok: true, ref };
  }
  const sit = zoneOf(state, destination.situationId);
  if (!sit) return { ok: false, error: 'Destination is not a live Situation.' };
  if (sit.zone.holding) return { ok: false, error: 'That zone already has a holding.' };
  ref.assignedTo = sit.id;
  sit.zone.holding = ref;
  return { ok: true, ref };
}

export interface EffectResult { ok: boolean; error?: string }

/** Execute a Day-only Plan's printed effect. Payment/action have already been validated by the caller. */
export function executeDayPlan(ctx: EngineContext, state: GameState, events: GameEvent[], actor: Seat, card: CardDefinition, choices: Record<string, unknown> = {}): EffectResult {
  const prims = (card.behaviour?.primitives ?? []) as any[];
  const hasCreate = prims.some((p) => p.type === 'createHolding');
  const hasEnhance = prims.some((p) => p.type === 'enhanceHolding');
  const existingHolding = (name: string | undefined) => {
    const pool = actor === 'troupe' ? state.covenant.holdings : state.situations.flatMap((s) => s.zone.holding ? [s.zone.holding] : []);
    return pool.some((h) => (name ? h.rulesName === name : true) && h.controller === actor);
  };
  let mode: 'create' | 'enhance' | undefined;
  if (hasCreate && hasEnhance) {
    const createName = prims.find((p) => p.type === 'createHolding')?.holdingName;
    mode = choices.mode === 'enhance' ? 'enhance' : choices.mode === 'create' ? 'create' : (existingHolding(createName) ? 'enhance' : 'create');
  }
  for (const p of prims) {
    if (hasCreate && hasEnhance && ((p.type === 'createHolding' && mode === 'enhance') || (p.type === 'enhanceHolding' && mode === 'create'))) continue;
    if (p.type === 'createHolding') {
      const choiceNames: string[] | undefined = Array.isArray(p.choice) ? p.choice : undefined;
      const name = choiceNames ? String(choices.holdingName ?? choiceNames[0]) : String(p.holdingName);
      if (choiceNames && !choiceNames.includes(name)) return { ok: false, error: 'Choose one of the printed holding names.' };
      const hc = holdingCardByName(ctx, name);
      if (!hc) return { ok: false, error: `Unknown holding ${name}` };
      if (existingHolding(name)) return { ok: false, error: 'You already control a holding with that name.' };
      const destination = p.destination === 'covenant' ? 'covenant' : { situationId: String(choices.situationId ?? '') };
      const added = addHoldingToken(state, ctx, hc, actor, destination);
      if (!added.ok) return { ok: false, error: added.error };
      emit(state, events, 'HoldingGained', { seat: actor, definitionId: hc.id, rulesName: hc.rulesName, destination: destination === 'covenant' ? 'covenant' : 'zone' });
    } else if (p.type === 'enhanceHolding') {
      const held = actor === 'troupe'
        ? state.covenant.holdings
        : state.situations.flatMap((s) => s.zone.holding ? [s.zone.holding] : []).filter((h) => h.controller === actor);
      const target = held.find((h) => h.id === (choices.holdingId ? String(choices.holdingId) : '')) ?? held.find((h) => h.rulesName === String(p.holdingName)) ?? (p.holdingName === 'anyHolding' ? held[0] : undefined);
      if (!target) return { ok: false, error: 'No matching holding to enhance.' };
      const opts = (p.options ?? []) as any[];
      const wanted = choices.capability ? String(choices.capability) : undefined;
      let option = opts.find((o) => o.capability === wanted) ?? opts[0];
      if (!option) return { ok: false, error: 'No enhancement option.' };
      let capability = String(option.capability);
      if (capability.startsWith('choice')) {
        const allowed = capability.replace(/^choice/, '').replace(/Or/g, ',').split(',').map((x) => x.toLowerCase()).filter(Boolean);
        if (!wanted || !allowed.includes(wanted)) return { ok: false, error: `Choose one of: ${allowed.join(', ')}` };
        capability = wanted;
      }
      target.upgrades = [...(target.upgrades ?? [])];
      const existing = target.upgrades.find((u) => u.capability === capability);
      const holdingCard = ctx.data.findCard((c) => c.id === target.definitionId);
      const baseProfile = ((holdingCard?.grogProfile as any)?.options ?? []) as Clause[];
      const baseLevel = baseProfile.find((c) => c.capability === capability)?.level ?? 1;
      const current = existing?.level ?? baseLevel;
      const by = Number(option.by ?? 0);
      const nextLevel = option.op === 'addAlternative'
        ? Math.min(3, Number(option.level ?? 1))
        : Math.min(3, current + (by || 1));
      if (existing) existing.level = Math.max(existing.level, nextLevel);
      else target.upgrades.push({ capability, level: nextLevel });
      emit(state, events, 'HoldingEnhanced', { seat: actor, holdingId: target.id, capability, level: target.upgrades.find((u) => u.capability === capability)?.level });
    } else if (p.type === 'gainHolding') {
      const names = (p.choice ?? []) as string[];
      const name = choices.holdingName ? String(choices.holdingName) : names[0]!;
      if (!names.includes(name)) return { ok: false, error: 'Choose one of the printed holding names.' };
      const hc = holdingCardByName(ctx, name);
      if (!hc) return { ok: false, error: `Unknown holding ${name}` };
      const added = addHoldingToken(state, ctx, hc, actor, 'covenant');
      if (!added.ok) return { ok: false, error: added.error };
      emit(state, events, 'HoldingGained', { seat: actor, definitionId: hc.id, rulesName: hc.rulesName, destination: 'covenant' });
    } else if (p.type === 'drawCards' || p.type === 'discardCards') {
      const count = Number(p.count ?? 1);
      if (p.type === 'drawCards') {
        for (let i = 0; i < count; i++) {
          const cardId = state.players[actor].deck.shift();
          if (!cardId) break;
          state.players[actor].hand.push(cardId);
          emit(state, events, 'CardDrawn', { seat: actor, count: state.players[actor].hand.length }, { seat: actor });
        }
      } else {
        const discards = (choices.discardCardIds ?? []) as string[];
        if (discards.length !== count) return { ok: false, error: `Choose exactly ${count} cards to discard.` };
        const copy = [...state.players[actor].hand];
        for (const id of discards) {
          const index = copy.indexOf(id);
          if (index < 0) return { ok: false, error: 'Discard from your hand only.' };
          copy.splice(index, 1);
        }
        state.players[actor].hand = copy;
        state.players[actor].discard.push(...discards);
        emit(state, events, 'CardsDiscarded', { seat: actor, count });
      }
    } else if (p.type === 'reveal') {
      const ids = Array.isArray(choices.targetIds) ? (choices.targetIds as string[]) : [String(choices.targetId ?? '')];
      const wanted = Math.min(Number(p.count ?? 1), ids.length);
      const revealed: string[] = [];
      for (const targetId of ids.slice(0, Math.max(wanted, 1))) {
        let item: PermanentRef | undefined;
        for (const s of state.situations) {
          item = s.zone.support.find((r) => r.id === targetId && r.face === 'down') ?? (s.zone.powerSlot?.id === targetId && s.zone.powerSlot.face === 'down' ? s.zone.powerSlot : undefined);
          if (item) break;
        }
        const plan = findPreparedPlan(state.players.troupe, targetId);
        const worldPlan = findPreparedPlan(state.players.world, targetId);
        if (item) { item.face = 'up'; revealed.push(item.id); emit(state, events, 'ItemRevealed', { itemId: item.id, rulesName: item.rulesName }); }
        else if (plan) { plan.knownIdentity = true; revealed.push(plan.cardId); emit(state, events, 'ItemRevealed', { planId: plan.instanceId ?? plan.cardId }); }
        else if (worldPlan) { worldPlan.knownIdentity = true; revealed.push(worldPlan.cardId); emit(state, events, 'ItemRevealed', { planId: worldPlan.instanceId ?? worldPlan.cardId }); }
        else return { ok: false, error: 'Choose a face-down creature or prepared Plan.' };
      }
      if (revealed.length < Number(p.count ?? 1)) return { ok: false, error: `Choose ${p.count} face-down items.` };
    } else if (p.type === 'adjustSupplies') {
      const amount = Number(p.amount ?? 0);
      const side: Seat = p.side ?? actor;
      const cap = Number(p.cap ?? 12);
      const player = state.players[side];
      if (amount < 0) {
        const loss = Math.min(player.resources.supplies, -amount);
        player.resources.supplies -= loss;
        emit(state, events, 'SuppliesSpent', { seat: side, amount: loss });
      } else {
        const before = player.resources.supplies;
        player.resources.supplies = Math.min(cap, before + amount);
        emit(state, events, 'SuppliesGained', { seat: side, amount: player.resources.supplies - before, capped: player.resources.supplies === cap });
      }
    } else if (p.type === 'movePower') {
      const powerId = String(choices.powerId ?? '');
      const destination = zoneOf(state, String(choices.situationId ?? ''));
      if (!destination) return { ok: false, error: 'Choose a live destination.' };
      let power: PermanentRef | undefined;
      let source: { kind: 'zone' | 'reserve'; situationId?: string } | undefined;
      for (const s of state.situations) if (s.zone.powerSlot?.id === powerId) { power = s.zone.powerSlot; source = { kind: 'zone', situationId: s.id }; }
      if (!power) { power = state.reserve.find((r) => r.id === powerId && r.kind === 'power'); if (power) source = { kind: 'reserve' }; }
      if (!power || !source) return { ok: false, error: 'Choose a power in play.' };
      if (destination.zone.powerSlot) return { ok: false, error: 'Destination power slot is occupied.' };
      if (source.kind === 'zone') { const s = state.situations.find((x) => x.id === source!.situationId)!; s.zone.powerSlot = null; }
      else state.reserve = state.reserve.filter((r) => r.id !== power!.id);
      power.assignedTo = destination.id; destination.zone.powerSlot = power;
      emit(state, events, 'PowerRelocated', { powerId: power.id, situationId: destination.id });
    } else if (p.type === 'movePreparedPlan') {
      // Transfer Preparations: "any prepared Plan placed at a live Situation" (either owner).
      // An opponent's Plan is named by its public instance handle; a hidden card id must
      // not act as an identity oracle. The Plan is revealed, then moved face down.
      const planId = String(choices.planId ?? '');
      let owner: Seat | undefined; let plan: PreparedPlan | undefined;
      for (const seat of ['troupe', 'world'] as Seat[]) {
        const found = state.players[seat].preparedPlans.find((x) => x.instanceId === planId)
          ?? (seat === actor ? findPreparedPlan(state.players[seat], planId) : state.players[seat].preparedPlans.find((x) => x.knownIdentity && x.cardId === planId));
        if (found) { owner = seat; plan = found; break; }
      }
      if (!plan || !owner || plan.mode !== 'placed' || !zoneOf(state, plan.situationId ?? '')) return { ok: false, error: 'Choose a prepared Plan placed at a live Situation.' };
      const destination = zoneOf(state, String(choices.situationId ?? ''));
      if (!destination) return { ok: false, error: 'Choose a live destination.' };
      if (destination.id === plan.situationId) return { ok: false, error: 'Choose a different live Situation.' };
      const handle = plan.instanceId ?? plan.cardId;
      if (!plan.knownIdentity) {
        plan.knownIdentity = true;
        emit(state, events, 'ItemRevealed', { situationId: plan.situationId, planId: handle, seat: owner, definitionId: plan.cardId });
      }
      plan.situationId = destination.id;
      emit(state, events, 'PlanReplaced', { planId: handle, seat: owner, definitionId: plan.cardId, situationId: destination.id });
    }
    // Primitive types that only make sense in Night windows are ignored here.
  }
  return { ok: true };
}
