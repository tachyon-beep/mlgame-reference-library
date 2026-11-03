import { dropRevealedCopies, findPreparedPlan, movePieceTo } from './cards.ts';
import { runCompulsoryChain } from './compulsory.ts';
import type { CardDefinition } from '@rc1/data';
import type { Clause, EngineContext, GameEvent, GameState, PermanentRef, PreparedPlan, Seat } from './types.ts';

function emit(state: GameState, events: GameEvent[], type: string, payload: Record<string, unknown> = {}, visibility: GameEvent['visibility'] = 'public'): void {
  events.push({ type, payload: structuredClone(payload), visibility, seq: state.log.seq + events.length });
}
function holdingCardByName(ctx: EngineContext, name: string): CardDefinition | undefined {
  return ctx.data.findCard((c) => c.family === 'holding' && c.rulesName === name);
}
function zoneOf(state: GameState, id: string) { return state.situations.find((s) => s.id === id && s.live); }
function addHoldingToken(state: GameState, ctx: EngineContext, card: CardDefinition, controller: Seat, destination: 'covenant' | { situationId: string }, events: GameEvent[], discardHoldingId?: string): { ok: true; ref: PermanentRef | null } | { ok: false; error: string } {
  if (destination === 'covenant' && state.covenant.holdings.length >= 4) {
    // Manual ch. 11: replacing a holding is optional; declining still resolves the paid Plan.
    if (discardHoldingId === undefined) {
      emit(state, events, 'HoldingGainDeclined', { seat: controller, definitionId: card.id, reason: 'covenantFull' });
      return { ok: true, ref: null };
    }
    const dropped = state.covenant.holdings.find((h) => h.id === discardHoldingId && h.controller === controller);
    if (!dropped) return { ok: false, error: 'Choose one of your covenant holdings to discard.' };
    state.covenant.holdings = state.covenant.holdings.filter((h) => h.id !== dropped.id);
    if (!dropped.isToken) state.players[dropped.owner].discard.push(dropped.definitionId);
    emit(state, events, 'HoldingDiscarded', { holdingId: dropped.id, definitionId: dropped.definitionId });
  }
  const ref: PermanentRef = {
    kind: 'holding', id: `hold-${++state.tokenCounter}`, definitionId: card.id, rulesName: card.rulesName,
    controller, owner: controller, face: 'up', isToken: true, role: 'permanent',
  };
  if (destination === 'covenant') {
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
      const added = addHoldingToken(state, ctx, hc, actor, destination, events, choices.discardHoldingId as string | undefined);
      if (!added.ok) return { ok: false, error: added.error };
      if (added.ref) emit(state, events, 'HoldingGained', { seat: actor, definitionId: hc.id, rulesName: hc.rulesName, destination: destination === 'covenant' ? 'covenant' : 'zone' });
    } else if (p.type === 'enhanceHolding') {
      // Manual ch. 11 "Enhancing holdings": choose the target holding instance and a legal printed
      // option. The enhancement mode has no controller restriction, so an opponent's holding is
      // named by its instance id and never silently swapped for your own same-name holding (C2-6).
      const pool = [...state.covenant.holdings, ...state.situations.filter((s) => s.live).flatMap((s) => s.zone.holding ? [s.zone.holding] : [])];
      const requiredName = p.holdingName && p.holdingName !== 'anyHolding' ? String(p.holdingName) : undefined;
      const nameOk = (h: PermanentRef) => !requiredName || h.rulesName === requiredName;
      let target: PermanentRef | undefined;
      if (choices.holdingId) {
        target = pool.find((h) => h.id === String(choices.holdingId));
        if (!target || !nameOk(target)) return { ok: false, error: 'That holding cannot be enhanced by this card.' };
      } else {
        const own = pool.filter((h) => h.controller === actor && nameOk(h));
        if (own.length !== 1) return { ok: false, error: 'Choose the holding instance to enhance.' };
        target = own[0]!;
      }
      // The holding's current profile: printed fixed options plus earlier upgrades. A Hire-time
      // choice (Willing Hand) is not a fixed entry, so it lists nothing here.
      const holdingCard = ctx.data.findCard((c) => c.id === target!.definitionId);
      const profile = new Map<string, number>();
      for (const c of (((holdingCard?.grogProfile as any)?.options ?? []) as Clause[])) profile.set(String(c.capability), Number(c.level ?? 1));
      for (const u of target.upgrades ?? []) profile.set(u.capability, Math.max(profile.get(u.capability) ?? 0, u.level));
      const opts = (p.options ?? []) as any[];
      const choiceList = (cap: string) => cap.startsWith('choice') ? cap.replace(/^choice/, '').replace(/Or/g, ',').split(',').map((x) => x.toLowerCase()).filter(Boolean) : [cap];
      const wanted = choices.capability ? String(choices.capability) : undefined;
      const option = wanted ? opts.find((o) => choiceList(String(o.capability)).includes(wanted)) : opts[0];
      if (!option) return { ok: false, error: wanted ? 'That capability is not a printed option.' : 'No enhancement option.' };
      const allowed = choiceList(String(option.capability));
      const capability = wanted ?? (allowed.length === 1 ? allowed[0]! : '');
      if (!capability) return { ok: false, error: `Choose one of: ${allowed.join(', ')}` };
      const current = profile.get(capability);
      let nextLevel: number;
      if (option.op === 'addAlternative') {
        if (current !== undefined) return { ok: false, error: `The holding's profile already lists ${capability}.` };
        nextLevel = Math.min(3, Number(option.level ?? 1));
      } else {
        // Raise: the capability must be listed, at a printed eligible level (e.g. "from 1 or 2").
        const from = Array.isArray(option.from) ? (option.from as number[]) : undefined;
        if (current === undefined || (from && !from.includes(current))) return { ok: false, error: `The holding's profile does not list ${capability} at an eligible level.` };
        nextLevel = Math.min(Number(option.max ?? 3), current + (Number(option.by ?? 0) || 1));
      }
      target.upgrades = [...(target.upgrades ?? [])];
      const existing = target.upgrades.find((u) => u.capability === capability);
      if (existing) existing.level = Math.max(existing.level, nextLevel);
      else target.upgrades.push({ capability, level: nextLevel });
      emit(state, events, 'HoldingEnhanced', { seat: actor, holdingId: target.id, capability, level: nextLevel });
    } else if (p.type === 'gainHolding') {
      const names = (p.choice ?? []) as string[];
      const name = choices.holdingName ? String(choices.holdingName) : names[0]!;
      if (!names.includes(name)) return { ok: false, error: 'Choose one of the printed holding names.' };
      const hc = holdingCardByName(ctx, name);
      if (!hc) return { ok: false, error: `Unknown holding ${name}` };
      const added = addHoldingToken(state, ctx, hc, actor, 'covenant', events, choices.discardHoldingId as string | undefined);
      if (!added.ok) return { ok: false, error: added.error };
      if (added.ref) emit(state, events, 'HoldingGained', { seat: actor, definitionId: hc.id, rulesName: hc.rulesName, destination: 'covenant' });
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
        dropRevealedCopies(state.players[actor], discards);
        state.players[actor].discard.push(...discards);
        emit(state, events, 'CardsDiscarded', { seat: actor, count });
      }
    } else if (p.type === 'reveal') {
      // Word from Both Banks: name one face-down creature or prepared Plan at each of the printed
      // number of different live Situations. Opponent Plans are named by instance id only.
      const count = Number(p.count ?? 1);
      const ids = Array.isArray(choices.targetIds) ? (choices.targetIds as unknown[]).map(String) : choices.targetId ? [String(choices.targetId)] : [];
      if (ids.length !== count || new Set(ids).size !== ids.length) return { ok: false, error: `Choose ${count} face-down item${count === 1 ? '' : 's'}.` };
      type Located = { situationId: string; item?: PermanentRef; plan?: PreparedPlan };
      const located: Located[] = [];
      for (const targetId of ids) {
        let found: Located | undefined;
        for (const s of state.situations.filter((x) => x.live)) {
          const item = s.zone.support.find((r) => r.id === targetId && r.face === 'down') ?? (s.zone.powerSlot?.id === targetId && s.zone.powerSlot.face === 'down' ? s.zone.powerSlot : undefined);
          if (item) { found = { situationId: s.id, item }; break; }
        }
        if (!found) for (const seat of ['troupe', 'world'] as Seat[]) {
          const plan = findPreparedPlan(state.players[seat], targetId, { viewer: actor });
          if (plan && plan.mode === 'placed' && plan.situationId && zoneOf(state, plan.situationId) && !plan.knownIdentity) { found = { situationId: plan.situationId, plan }; break; }
        }
        if (!found) return { ok: false, error: 'Choose a face-down creature or prepared Plan at a live Situation.' };
        located.push(found);
      }
      if (Number(p.situations ?? 1) > 1 && new Set(located.map((l) => l.situationId)).size !== located.length) return { ok: false, error: 'Choose the items at different live Situations.' };
      // Each is a Troupe reveal: resolve its Drives and breaks before the next reveal; an item that
      // has meanwhile been revealed or left play is not replaced (manual: Word from Both Banks; Timing).
      for (const l of located) {
        if (l.item) {
          if (l.item.face !== 'down') continue;
          l.item.face = 'up'; emit(state, events, 'ItemRevealed', { itemId: l.item.id, rulesName: l.item.rulesName });
        } else if (l.plan) {
          if (l.plan.knownIdentity || !(['troupe', 'world'] as Seat[]).some((seat) => state.players[seat].preparedPlans.includes(l.plan!))) continue;
          l.plan.knownIdentity = true; emit(state, events, 'ItemRevealed', { planId: l.plan.instanceId ?? l.plan.cardId });
        }
        if (actor === 'troupe') runCompulsoryChain(ctx, state, events, l.situationId, 'troupeReveal');
      }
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
      let source: { kind: 'zone'; situationId: string } | undefined;
      // "Choose one power assigned to a live Situation … It cannot retrieve a power from the reserve."
      for (const s of state.situations) if (s.live && s.zone.powerSlot?.id === powerId) { power = s.zone.powerSlot; source = { kind: 'zone', situationId: s.id }; }
      if (!power || !source) return { ok: false, error: 'Choose a power assigned to a live Situation.' };
      if (destination.id === source.situationId) return { ok: false, error: 'Choose a different live Situation.' };
      if (destination.zone.powerSlot) return { ok: false, error: 'Destination power slot is occupied.' };
      // "its attached permanents stay attached" (C2-8).
      movePieceTo(state, power, destination, events);
      emit(state, events, 'PowerRelocated', { powerId: power.id, situationId: destination.id });
    } else if (p.type === 'movePreparedPlan') {
      // Transfer Preparations: "any prepared Plan placed at a live Situation" (either owner).
      // An opponent's Plan is named by its public instance handle; a hidden card id must
      // not act as an identity oracle. The Plan is revealed, then moved face down.
      const planId = String(choices.planId ?? '');
      let owner: Seat | undefined; let plan: PreparedPlan | undefined;
      for (const seat of ['troupe', 'world'] as Seat[]) {
        const found = findPreparedPlan(state.players[seat], planId, { viewer: actor });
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
      // "It was not prepared at its new destination: any continuous-same-Situation benefit,
      // including Preparations at the Ford, is cleared." (C2-12)
      delete plan.preparedAt;
      emit(state, events, 'PlanReplaced', { planId: handle, seat: owner, definitionId: plan.cardId, situationId: destination.id });
    }
    // Primitive types that only make sense in Night windows are ignored here.
  }
  return { ok: true };
}
