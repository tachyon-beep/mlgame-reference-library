import type { CardDatabase, SituationDefinition } from '@rc1/data';
import { makeRng, shuffle } from './rng.ts';
import type {
  AftermathChoice, Command, DayAction, EngineContext, GameEvent, GameState, PermanentRef,
  PlayerState, PreparedPlan, ReduceResult, Seat, SituationState,
} from './types.ts';
import { runCompulsoryChain } from './compulsory.ts';
import { executeDayPlan } from './effects.ts';
import { dropRevealedCopies, findPreparedPlan, moveHostAttachments, revealEventType, takeFromHand, takeFromHandPublicly } from './cards.ts';
import { applyAftermathStep4Panels, globalPanelState } from './panelEffects.ts';

const POS: Record<string, number> = { I: 1, II: 2, III: 3, IV: 4, V: 5 };
const STAGES = ['approach', 'undertaking', 'securing'] as const;

const clone = <T>(v: T): T => structuredClone(v);
type Ev = Omit<GameEvent, 'seq'>;

function emit(state: GameState, events: GameEvent[], type: string, payload: Record<string, unknown> = {}, visibility: GameEvent['visibility'] = 'public'): void {
  events.push({ type, payload: structuredClone(payload), visibility, seq: state.log.seq + events.length });
}

function commitEvents(state: GameState, events: GameEvent[]): ReduceResult {
  state.log.seq += events.length;
  state.log.events.push(...events);
  return { ok: true, state, events };
}

function fail(state: GameState, code: 'ILLEGAL_COMMAND' | 'WRONG_PHASE' | 'NOT_YOUR_TURN' | 'ILLEGAL_TARGET', message: string, rule?: string): ReduceResult {
  return { ok: false, error: { code, message, ...(rule ? { rule } : {}) }, state, events: [] };
}

export const liveSituations = (state: GameState): SituationState[] => state.situations.filter((s) => s.live);
export const dueSituations = (ctx: EngineContext, state: GameState): SituationState[] =>
  liveSituations(state).filter((s) => s.position >= (POS[ctx.data.getSituation(s.definitionId).finalPosition] ?? 4));

function paySupplies(state: GameState, seat: Seat, n: number): boolean {
  const p = state.players[seat];
  if (p.resources.supplies < n) return false;
  p.resources.supplies -= n;
  return true;
}

function drawOne(state: GameState, seat: Seat, events: GameEvent[]): string | null {
  const p = state.players[seat];
  const card = p.deck.shift();
  if (!card) { emit(state, events, 'DeckEmpty', { seat }); return null; }
  p.hand.push(card);
  emit(state, events, 'CardDrawn', { seat, count: p.hand.length }, { seat });
  return card;
}

function findCreature(state: GameState, id: string): PermanentRef | undefined {
  return state.players.troupe.creatures.find((c) => c.id === id)
    ?? state.players.world.creatures.find((c) => c.id === id)
    ?? liveSituations(state).flatMap((s) => [...(s.zone.powerSlot ? [s.zone.powerSlot] : []), ...s.zone.support]).find((c) => c.id === id)
    ?? state.reserve.find((c) => c.id === id);
}

function findPowerAnywhere(state: GameState, id: string): PermanentRef | undefined {
  return state.situations.flatMap((s) => s.zone.powerSlot ? [s.zone.powerSlot] : []).find((p) => p.id === id)
    ?? state.reserve.find((p) => p.id === id);
}

/** Manual ch. 12 *Unique* (~:1025): another power with this rules name in a zone or the reserve, either face. */
function sameNamePowerElsewhere(state: GameState, rulesName: string, excludeId?: string): boolean {
  const powers = state.situations.flatMap((s2) => s2.zone.powerSlot ? [s2.zone.powerSlot] : []).concat(state.reserve.filter((r) => r.kind === 'power'));
  return powers.some((r) => r.rulesName === rulesName && r.id !== excludeId);
}
function removeOne(list: string[], id: string): string[] {
  const i = list.indexOf(id);
  return i < 0 ? list : [...list.slice(0, i), ...list.slice(i + 1)];
}
function findWorldZonePiece(state: GameState, id: string): { situation: SituationState; piece: PermanentRef } | undefined {
  for (const s of state.situations) {
    if (s.zone.holding?.id === id) return { situation: s, piece: s.zone.holding };
    const support = s.zone.support.find((r) => r.id === id);
    if (support) return { situation: s, piece: support };
    if (s.zone.powerSlot?.id === id) return { situation: s, piece: s.zone.powerSlot };
    const att = s.attached.find((r) => r.id === id);
    if (att) return { situation: s, piece: att };
  }
  const res = state.reserve.find((r) => r.id === id);
  return res ? ({ situation: null as unknown as SituationState, piece: res }) : undefined;
}

export function cleanupAttachments(state: GameState, hostId: string, events?: GameEvent[]): void {
  // Only the attachments on this host are discarded. Attachments on every other
  // host stay exactly where they are.
  for (const s of state.situations) {
    const kept: PermanentRef[] = [];
    for (const att of s.attached) {
      if (att.hostId !== hostId) { kept.push(att); continue; }
      if (!att.isToken) state.players[att.owner].discard.push(att.definitionId);
      if (events) events.push({ type: 'AttachmentDiscarded', payload: { attachmentId: att.id, definitionId: att.definitionId, reason: 'hostLeftPlay' }, visibility: 'public', seq: state.log.seq + events.length });
    }
    s.attached = kept;
  }
  const clear = (refs: PermanentRef[]) => {
    for (const ref of refs) if (ref.id === hostId) {
      for (const att of ref.attachmentsHeld ?? []) {
        if (!att.isToken) state.players[att.owner].discard.push(att.definitionId);
        if (events) events.push({ type: 'AttachmentDiscarded', payload: { attachmentId: att.id, definitionId: att.definitionId, reason: 'hostLeftPlay' }, visibility: 'public', seq: state.log.seq + events.length });
      }
      ref.attachmentsHeld = [];
      ref.attached = [];
    }
  };
  for (const s of state.situations) clear([...s.zone.support, ...(s.zone.powerSlot ? [s.zone.powerSlot] : [])]);
  for (const seat of ['troupe', 'world'] as Seat[]) clear(state.players[seat].creatures);
  clear(state.equipment); clear(state.reserve); clear(state.covenant.grogs); clear(state.covenant.holdings);
}

export function removePiece(state: GameState, piece: PermanentRef, events?: GameEvent[]): void {
  // Manual ch. 9: a face-down creature is revealed when it leaves play.
  if (piece.face === 'down') {
    piece.face = 'up';
    if (events) emit(state, events, revealEventType(piece.kind), { permanentId: piece.id, definitionId: piece.definitionId, rulesName: piece.rulesName, reason: 'leftPlay' });
  }
  cleanupAttachments(state, piece.id, events);
  if (piece.kind === 'attachedPermanent' && piece.hostId) {
    for (const s of state.situations) for (const host of [...s.zone.support, ...(s.zone.powerSlot ? [s.zone.powerSlot] : []), ...s.attached]) host.attached = (host.attached ?? []).filter((id) => id !== piece.id);
  }
  for (const s of state.situations) {
    if (s.zone.powerSlot?.id === piece.id) s.zone.powerSlot = null;
    s.zone.support = s.zone.support.filter((r) => r.id !== piece.id);
    if (s.zone.holding?.id === piece.id) s.zone.holding = null;
    s.attached = s.attached.filter((r) => r.id !== piece.id);
  }
  state.reserve = state.reserve.filter((r) => r.id !== piece.id);
  state.equipment = state.equipment.filter((r) => r.id !== piece.id);
  state.covenant.grogs = state.covenant.grogs.filter((r) => r.id !== piece.id);
  state.covenant.holdings = state.covenant.holdings.filter((r) => r.id !== piece.id);
  for (const seat of ['troupe', 'world'] as Seat[]) state.players[seat].creatures = state.players[seat].creatures.filter((r) => r.id !== piece.id);
}

function discardCard(state: GameState, owner: Seat, definitionId: string, events: GameEvent[]): void {
  state.players[owner].discard.push(definitionId);
  emit(state, events, 'CardDiscarded', { seat: owner, definitionId });
}

function cardOf(ctx: EngineContext, id: string) { return ctx.data.findCard((c) => c.id === id); }

// ------------------------------------------------------------------ DAY

function spendAction(state: GameState, actor: Seat): void {
  const left = state.phase.actionsLeft ?? { troupe: 0, world: 0 };
  left[actor] = Math.max(0, (left[actor] ?? 0) - 1);
  state.phase.actionsLeft = left;
  const p = state.players[actor];
  p.resources.dayActions = Math.max(0, p.resources.dayActions - 1);
}

function switchTurn(state: GameState, resetPasses = true): void {
  state.activeSeat = state.activeSeat === 'troupe' ? 'world' : 'troupe';
  if (resetPasses) state.phase.passesInRow = 0;
}

function enterDusk(state: GameState, events: GameEvent[]): void {
  emit(state, events, 'DayEnded', { cycle: state.meta.cycle });
  state.phase = { kind: 'dusk', stage: 'discard' };
  const submitted: Record<Seat, boolean> = { troupe: state.players.troupe.hand.length <= 7, world: state.players.world.hand.length <= 7 };
  state.pending.dusk = { submitted };
  emit(state, events, 'DuskStarted', { submitted });
  if (submitted.troupe && submitted.world) { state.phase.stage = 'intel'; emit(state, events, 'DuskIntelOpened', {}); }
}

export function handlePass(ctx: EngineContext, state: GameState, actor: Seat): ReduceResult {
  if (state.phase.kind !== 'day') return fail(state, 'WRONG_PHASE', 'Pass is a Day command.');
  if (state.activeSeat !== actor) return fail(state, 'NOT_YOUR_TURN', 'Only the active player may pass.');
  const local = clone(state); const events: GameEvent[] = [];
  local.phase.passesInRow = (local.phase.passesInRow ?? 0) + 1;
  emit(local, events, 'Passed', { seat: actor, passesInRow: local.phase.passesInRow });
  if (local.phase.passesInRow >= 2) {
    enterDusk(local, events);
  } else {
    switchTurn(local, false);
    emit(local, events, 'TurnStarted', { seat: local.activeSeat, phase: 'day' });
  }
  return commitEvents(local, events);
}

function requireDayTurn(state: GameState, actor: Seat): ReduceResult | null {
  if (state.phase.kind !== 'day') return fail(state, 'WRONG_PHASE', 'Not the Day phase.');
  if (state.activeSeat !== actor) return fail(state, 'NOT_YOUR_TURN', 'Not your turn.');
  if ((state.phase.actionsLeft?.[actor] ?? 0) <= 0) return fail(state, 'ILLEGAL_COMMAND', 'No Day actions remain; you must pass.');
  return null;
}

export function handleDayAction(ctx: EngineContext, state: GameState, actor: Seat, action: DayAction): ReduceResult {
  const blocked = requireDayTurn(state, actor);
  if (blocked) return blocked;
  const local = clone(state); const events: GameEvent[] = [];
  const p = local.players[actor];
  const sitOf = (id: string) => liveSituations(local).find((s) => s.id === id);

  const daySurcharge = globalPanelState(ctx, local).daySupplySurcharge;
  const payDay = (n: number) => paySupplies(local, actor, n > 0 ? n + daySurcharge : n);
  switch (action.kind) {
    case 'GainSupplies': {
      spendAction(local, actor);
      const before = p.resources.supplies;
      const amount = globalPanelState(ctx, local).gainSupplies ?? 2;
      p.resources.supplies = Math.min(12, before + amount);
      emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
      emit(local, events, 'SuppliesGained', { seat: actor, amount: p.resources.supplies - before, capped: p.resources.supplies === 12 && before + amount > 12 });
      break;
    }
    case 'DrawCard': {
      spendAction(local, actor);
      emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
      const draws = globalPanelState(ctx, local).drawCards ?? 1;
      for (let i = 0; i < draws; i++) drawOne(local, actor, events);
      break;
    }
    case 'PreparePlan': {
      const card = p.hand.includes(action.cardId) ? cardOf(ctx, action.cardId) : undefined;
      if (!card) return fail(state, 'ILLEGAL_TARGET', 'That card is not in your hand.');
      if (card.family !== 'troupePlan' && card.family !== 'worldPlan') return fail(state, 'ILLEGAL_COMMAND', 'Only Plans can be prepared; powers, tools and attachments are deployed.');
      const windowKind = (card.window as any)?.kind;
      if (windowKind === 'dayAction' || windowKind === 'dayOnly') return fail(state, 'ILLEGAL_COMMAND', 'Day-only Plans cannot be prepared.');
      if (windowKind !== 'reply' && windowKind !== 'intervention') return fail(state, 'ILLEGAL_COMMAND', 'This Plan has no Night window.');
      if (p.preparedPlans.length >= 3) return fail(state, 'ILLEGAL_COMMAND', 'Prepared-Plan limit reached (3).');
      if (!sitOf(action.situationId)) return fail(state, 'ILLEGAL_TARGET', 'Unknown or departed Situation.');
      const cost = Math.max(0, Number(card.cost ?? 0) + globalPanelState(ctx, local).planPriceDelta);
      if (!payDay(cost)) return fail(state, 'ILLEGAL_COMMAND', 'Cannot afford the Plan.');
      spendAction(local, actor);
      // A copy whose identity is public (CORE-036) stays known when prepared; a hidden copy is used first.
      const hiddenCopies = p.hand.filter((c) => c === action.cardId).length - (p.revealedHand ?? []).filter((c) => c === action.cardId).length;
      const known = hiddenCopies <= 0;
      takeFromHand(p, action.cardId);
      if (known) p.revealedHand = removeOne(p.revealedHand ?? [], action.cardId);
      p.preparedPlans.push({ instanceId: `plan-${++local.tokenCounter}`, cardId: action.cardId, mode: 'placed', situationId: action.situationId, marker: p.preparedPlans.length + 1, prepaid: true, knownIdentity: known, preparedAt: action.situationId });
      emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
      emit(local, events, 'PlanPrepared', { seat: actor, situationId: action.situationId, marker: p.preparedPlans.length, paid: cost, ...(known ? { cardId: action.cardId } : {}) });
      break;
    }
    case 'PlayDayPlan': {
      const card = p.hand.includes(action.cardId) ? cardOf(ctx, action.cardId) : undefined;
      if (!card) return fail(state, 'ILLEGAL_TARGET', 'That card is not in your hand.');
      const windowKind = (card.window as any)?.kind;
      if (windowKind !== 'dayOnly' && windowKind !== 'dayAction') return fail(state, 'ILLEGAL_COMMAND', 'That card is not a Day-only Plan.');
      const cost = Math.max(0, Number(card.cost ?? 0) + globalPanelState(ctx, local).planPriceDelta);
      if (!payDay(cost)) return fail(state, 'ILLEGAL_COMMAND', 'Cannot afford this Plan.');
      spendAction(local, actor);
      takeFromHandPublicly(p, action.cardId);
      // CORE-037 order (ENG-17): DayPlanPlayed -> card-effect events -> CardDiscarded.
      emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
      emit(local, events, 'DayPlanPlayed', { seat: actor, cardId: action.cardId });
      const effect = executeDayPlan(ctx, local, events, actor, card, action.choices ?? {});
      if (!effect.ok) return fail(state, 'ILLEGAL_COMMAND', effect.error ?? 'Effect failed.');
      p.discard.push(action.cardId);
      emit(local, events, 'CardDiscarded', { seat: actor, definitionId: action.cardId });
      break;
    }
    case 'ReclaimPlan': {
      const plan = findPreparedPlan(p, action.planId);
      if (!plan) return fail(state, 'ILLEGAL_TARGET', 'No such prepared Plan.');
      spendAction(local, actor);
      p.preparedPlans = p.preparedPlans.filter((x) => x !== plan);
      p.hand.push(plan.cardId);
      // CORE-036 (ENG-16): a revealed Plan returns face up beside the hand — its identity stays public.
      if (plan.knownIdentity) p.revealedHand = [...(p.revealedHand ?? []), plan.cardId];
      emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
      emit(local, events, 'PlanReclaimed', { seat: actor, marker: plan.marker, planId: plan.instanceId, ...(plan.knownIdentity ? { definitionId: plan.cardId } : {}) });
      break;
    }
    case 'DeployCard': {
      const card = p.hand.includes(action.cardId) ? cardOf(ctx, action.cardId) : undefined;
      if (!card) return fail(state, 'ILLEGAL_TARGET', 'That card is not in your hand.');
      const cost = Number(card.cost ?? 0);
      const type: 'tool' | 'power' | 'permanent' | null = card.family === 'tool' ? 'tool' : card.family === 'worldPower' ? 'power' : card.family === 'attachedPermanent' ? 'permanent' : null;
      if (!type) return fail(state, 'ILLEGAL_COMMAND', 'That card cannot be deployed.');
      if (type === 'power') {
        if (actor !== 'world') return fail(state, 'ILLEGAL_COMMAND', 'Only the World deploys powers.');
        const sit = action.situationId ? sitOf(action.situationId) : undefined;
        if (!sit) return fail(state, 'ILLEGAL_TARGET', 'Deploy needs a live target Situation.');
        const occupying = sit.zone.powerSlot;
        const replaceCopy = Boolean(occupying && occupying.isToken && occupying.controller === actor && occupying.rulesName === card.rulesName);
        if (occupying && !replaceCopy) return fail(state, 'ILLEGAL_TARGET', 'Power slot is occupied.');
        if (!occupying && sameNamePowerElsewhere(local, card.rulesName)) return fail(state, 'ILLEGAL_COMMAND', 'A power with that name is already in play or reserve.');
        if (!payDay(cost)) return fail(state, 'ILLEGAL_COMMAND', 'Cannot afford this power.');
        spendAction(local, actor);
        takeFromHand(p, action.cardId);
        // Manual ch. 9 "Hidden World creatures": a power Deployed from hand may enter face down; its
        // card is not announced (C3-5). Replacing its own token copy keeps that copy's (public) face.
        // Replacing its own token copy keeps that piece's id, so attachments (hostId/attached) and
        // any pending reference still name the same host (DEC-ENGINE-25).
        const ref: PermanentRef = { kind: 'power', id: replaceCopy && occupying ? occupying.id : `pw-${++local.tokenCounter}`, definitionId: card.id, rulesName: card.rulesName, controller: actor, owner: actor, face: action.faceDown ? 'down' : 'up', isToken: false, assignedTo: sit.id, strain: 0, broken: false, used: false, driveFired: false, attached: [] };
        if (replaceCopy && occupying) {
          ref.strain = occupying.strain; ref.broken = occupying.broken; ref.used = occupying.used; ref.driveFired = occupying.driveFired; ref.face = occupying.face; ref.attached = occupying.attached ?? [];
          sit.zone.powerSlot = ref;
          // A face-down token copy stays face down: don't name the card in the public event.
          emit(local, events, 'PowerCopyReplaced', { situationId: sit.id, tokenId: occupying.id, ...(ref.face === 'up' ? { cardId: card.id } : {}) });
        } else sit.zone.powerSlot = ref;
        emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
        emit(local, events, 'PowerDeployed', { situationId: sit.id, powerId: ref.id, face: ref.face, ...(ref.face === 'up' ? { definitionId: card.id } : {}) });
      } else if (type === 'tool') {
        const workbench = local.equipment.some((e) => e.rulesName === 'Covenant Workbench');
        const toolCost = Math.max(0, cost - (workbench ? 1 : 0));
        if (!payDay(toolCost)) return fail(state, 'ILLEGAL_COMMAND', 'Cannot afford this tool.');
        spendAction(local, actor);
        takeFromHand(p, action.cardId);
        const ref: PermanentRef = { kind: 'tool', id: `tool-${++local.tokenCounter}`, definitionId: card.id, rulesName: card.rulesName, controller: actor, owner: actor, face: 'up', isToken: false };
        local.equipment.push(ref);
        emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
        emit(local, events, 'ToolDeployed', { definitionId: card.id });
      } else {
        // Attached permanent deployments (World deck).
        const hostText = String((card as any).host ?? '');
        let attachedHost: PermanentRef | null = null;
        let hostSituation: SituationState | null = null;
        if (hostText.includes('Situation')) {
          hostSituation = action.targetId ? sitOf(action.targetId) ?? null : action.situationId ? sitOf(action.situationId) ?? null : null;
          if (!hostSituation) return fail(state, 'ILLEGAL_TARGET', 'Choose a live host Situation.');
          if (card.rulesName === 'Standing Arrangements') {
            const failingMarketLive = liveSituations(local).some((s2) => ctx.data.getSituation(s2.definitionId).district.factionId === 'failing-market');
            const hostIsFailingMarket = ctx.data.getSituation(hostSituation.definitionId).district.factionId === 'failing-market';
            if (failingMarketLive && !hostIsFailingMarket) return fail(state, 'ILLEGAL_TARGET', 'Standing Arrangements must attach to a Failing Market Situation while one is live.');
          }
        } else {
          const targetId = action.targetId ?? action.situationId ?? '';
          const zone = local.situations.find((s2) => s2.zone.support.some((r) => r.id === targetId) || s2.zone.powerSlot?.id === targetId);
          if (!zone) return fail(state, 'ILLEGAL_TARGET', 'Choose a face-up creature in play as host.');
          attachedHost = zone.zone.support.find((r) => r.id === targetId) ?? zone.zone.powerSlot ?? null;
          if (!attachedHost || attachedHost.face !== 'up') return fail(state, 'ILLEGAL_TARGET', 'The host must be face up.');
          hostSituation = zone;
        }
        if (!payDay(cost)) return fail(state, 'ILLEGAL_COMMAND', 'Cannot afford this attachment.');
        spendAction(local, actor);
        takeFromHand(p, action.cardId);
        const ref: PermanentRef = { kind: 'attachedPermanent', id: `att-${++local.tokenCounter}`, definitionId: card.id, rulesName: card.rulesName, controller: actor, owner: actor, face: 'up', isToken: false };
        if (attachedHost) { ref.hostId = attachedHost.id; attachedHost.attached = [...(attachedHost.attached ?? []), ref.id]; }
        else if (hostSituation) ref.hostId = hostSituation.id;
        if (hostSituation) hostSituation.attached.push(ref);
        emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
        emit(local, events, 'PermanentAttached', { definitionId: card.id, hostId: ref.hostId });
      }
      break;
    }
    case 'HireGrog': {
      const holding = local.covenant.holdings.find((h) => h.id === action.holdingId)
        ?? local.situations.flatMap((s) => s.zone.holding ? [s.zone.holding] : []).find((h) => h.id === action.holdingId);
      if (!holding) return fail(state, 'ILLEGAL_TARGET', 'No such active holding.');
      if (holding.controller !== actor) return fail(state, 'ILLEGAL_TARGET', 'You may only hire from a holding you control.');
      const card = cardOf(ctx, holding.definitionId);
      const cost = Number(card?.hireCost ?? card?.cost ?? 0);
      if (!payDay(cost)) return fail(state, 'ILLEGAL_COMMAND', 'Cannot afford the Hire price.');
      const baseProfile = (card?.grogProfile as any) ?? {};
      const profileName = String(baseProfile.name ?? card?.rulesName ?? 'Grog');
      let capabilities: { capability: string; level: number }[] = (baseProfile.options ?? []).map((o: any) => ({ capability: String(o.capability), level: Number(o.level ?? 1) }));
      if (baseProfile.capabilityChoice) {
        const cap = action.choices?.capability ?? 'lore';
        if (!['lockwork','stealth','influence','force','lore','magic'].includes(cap)) return fail(state, 'ILLEGAL_TARGET', 'Choose a valid capability for the Willing Hand.');
        capabilities = [{ capability: cap, level: Number(baseProfile.capabilityChoice.level ?? 1) }];
      }
      const ref: PermanentRef = { kind: 'grog', id: `grog-${++local.tokenCounter}`, definitionId: holding.definitionId, rulesName: profileName, controller: actor, owner: actor, face: 'up', isToken: true, used: false, fragile: true, capabilities, sourceHoldingId: holding.id };
      if (actor === 'world') {
        const zoneSit = local.situations.find((s) => s.zone.holding?.id === holding.id);
        if (!zoneSit || zoneSit.zone.support.length >= 4) return fail(state, 'ILLEGAL_TARGET', 'No support place for the grog.');
        ref.boundTo = zoneSit.id; ref.assignedTo = zoneSit.id; zoneSit.zone.support.push(ref);
      } else {
        if (local.covenant.grogs.length >= 3) return fail(state, 'ILLEGAL_TARGET', 'No room at the covenant.');
        local.covenant.grogs.push(ref);
      }
      spendAction(local, actor);
      emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
      emit(local, events, 'GrogCreated', { seat: actor, tokenId: ref.id, profile: profileName });
      break;
    }
    case 'Reconnoitre': {
      if (actor !== 'troupe') return fail(state, 'ILLEGAL_COMMAND', 'Reconnoitre is a Troupe action.');
      const c = local.players.troupe.creatures.find((x) => x.id === action.creatureId);
      if (!c || (c.effort ?? 0) < 1) return fail(state, 'ILLEGAL_TARGET', 'No available effort on that creature.');
      const sit = sitOf(action.situationId);
      if (!sit) return fail(state, 'ILLEGAL_TARGET', 'Unknown or departed Situation.');
      if (action.mode === 'intel') {
        const count = local.players.troupe.resources.intelBySituation[sit.id] ?? 0;
        if (count >= 2) return fail(state, 'ILLEGAL_COMMAND', 'Intel cap reached (2).');
        local.players.troupe.resources.intelBySituation[sit.id] = count + 1;
        c.effort = (c.effort ?? 0) - 1;
        spendAction(local, actor);
        emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
        emit(local, events, 'EffortSpent', { creatureId: c.id, amount: 1 });
        emit(local, events, 'ReconnoitrePerformed', { personId: c.id, mode: 'intel' });
        runCompulsoryChain(ctx, local, events, sit.id, 'reconnoitre');
        emit(local, events, 'IntelGained', { situationId: sit.id, intel: count + 1 });
      } else {
        // Manual ch. 9: reveal one face-down item there of your choice: a creature or a prepared Plan (C3-4).
        const target = revealTargetAt(local, sit, action.itemId);
        if (!target) return fail(state, 'ILLEGAL_TARGET', 'No face-down item to reveal there.');
        c.effort = (c.effort ?? 0) - 1;
        spendAction(local, actor);
        emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
        emit(local, events, 'EffortSpent', { creatureId: c.id, amount: 1 });
        emit(local, events, 'ReconnoitrePerformed', { personId: c.id, mode: 'reveal' });
        // Drives resolve before the reveal; an item a Drive already revealed gives no further reveal.
        runCompulsoryChain(ctx, local, events, sit.id, 'reconnoitre');
        applyReveal(ctx, local, events, sit, target);
      }
      break;
    }
    case 'Distil': {
      if (actor !== 'troupe') return fail(state, 'ILLEGAL_COMMAND', 'Distil is a Troupe action.');
      const c = local.players.troupe.creatures.find((x) => x.id === action.creatureId);
      const card = c ? cardOf(ctx, c.definitionId) : undefined;
      const magic = (card?.capabilities ?? []).find((x) => x.capability === 'magic');
      if (!c || !magic || (c.effort ?? 0) < 1) return fail(state, 'ILLEGAL_TARGET', 'That creature cannot Distil.');
      if (!payDay(2)) return fail(state, 'ILLEGAL_COMMAND', 'Distil costs 2 Supplies.');
      c.effort = (c.effort ?? 0) - 1;
      const before = p.resources.vis; p.resources.vis = Math.min(3, before + 1);
      spendAction(local, actor);
      emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
      emit(local, events, 'SuppliesSpent', { seat: actor, amount: 2 });
      emit(local, events, 'EffortSpent', { creatureId: c.id, amount: 1 });
      emit(local, events, 'VisGained', { amount: p.resources.vis - before });
      break;
    }
    case 'Rest': {
      if (actor !== 'troupe') return fail(state, 'ILLEGAL_COMMAND', 'Rest is a Troupe action.');
      const c = local.players.troupe.creatures.find((x) => x.id === action.creatureId);
      if (!c) return fail(state, 'ILLEGAL_TARGET', 'Unknown creature.');
      if (!payDay(1)) return fail(state, 'ILLEGAL_COMMAND', 'Rest costs 1 Supply.');
      const hadFatigue = c.fatigue != null; c.fatigue = null;
      c.effort = Math.min(2, (c.effort ?? 0) + 1);
      spendAction(local, actor);
      emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
      emit(local, events, 'SuppliesSpent', { seat: actor, amount: 1 });
      if (hadFatigue) emit(local, events, 'FatigueRemoved', { creatureId: c.id });
      emit(local, events, 'EffortRestored', { creatureId: c.id, effort: c.effort });
      break;
    }
    case 'Disperse': {
      if (actor !== 'troupe') return fail(state, 'ILLEGAL_COMMAND', 'Disperse is a Troupe action.');
      const helper = local.players.troupe.creatures.find((x) => x.id === action.creatureId);
      if (!helper || (helper.effort ?? 0) < 1) return fail(state, 'ILLEGAL_TARGET', 'No available effort on that creature.');
      const found = findWorldZonePiece(local, action.targetId);
      if (!found) return fail(state, 'ILLEGAL_TARGET', 'No such World piece.');
      const piece = found.piece;
      if (piece.kind !== 'specialist' && piece.kind !== 'grog' && piece.kind !== 'attachedPermanent') return fail(state, 'ILLEGAL_TARGET', 'Disperse can only remove a specialist, grog or attached permanent.');
      if (!payDay(3)) return fail(state, 'ILLEGAL_COMMAND', 'Disperse costs 3 Supplies.');
      helper.effort = (helper.effort ?? 0) - 1;
      removePiece(local, piece, events);
      if (!piece.isToken) discardCard(local, piece.owner, piece.definitionId, events);
      emit(local, events, 'EffortSpent', { creatureId: helper.id, amount: 1 });
      emit(local, events, 'PieceDispersed', { targetId: piece.id, definitionId: piece.definitionId, face: piece.face });
      spendAction(local, actor);
      emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
      break;
    }
    case 'SteerSituation': {
      if (actor !== 'world') return fail(state, 'ILLEGAL_COMMAND', 'Only the World may Steer.');
      if (local.players.world.dailySteerUsed) return fail(state, 'ILLEGAL_COMMAND', 'Already Steered this Day.');
      const sit = sitOf(action.situationId);
      if (!sit || sit.position <= 1) return fail(state, 'ILLEGAL_TARGET', 'Steer requires a live Situation above I.');
      if (!payDay(1)) return fail(state, 'ILLEGAL_COMMAND', 'Steer costs 1 Supply.');
      local.players.world.dailySteerUsed = true;
      const from = sit.position; sit.position -= 1;
      spendAction(local, actor);
      emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
      emit(local, events, 'SteerUsed', { seat: actor });
      emit(local, events, 'SituationSteered', { situationId: sit.id, from, to: sit.position });
      break;
    }
    case 'IntroduceSituation': {
      if (actor !== 'world') return fail(state, 'ILLEGAL_COMMAND', 'Only the World may Introduce.');
      const nextTwo = local.queue.slice(0, 2);
      if (!nextTwo.includes(action.queueCardId)) return fail(state, 'ILLEGAL_TARGET', 'Choose one of the next two queue cards.');
      if (!payDay(1)) return fail(state, 'ILLEGAL_COMMAND', 'Introduce costs 1 Supply.');
      local.queue = local.queue.filter((id) => id !== action.queueCardId);
      const def = ctx.data.getSituation(action.queueCardId);
      const sit: SituationState = { id: `s-new-${++local.district.creationCounter}`, definitionId: def.id, position: 1, creationOrder: local.district.creationCounter, tier: def.tier, seals: [], holdMarker: 'unused', intel: 0, zone: { powerSlot: null, support: [], holding: null }, attached: [], live: true };
      local.situations.push(sit);
      spendAction(local, actor);
      emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
      emit(local, events, 'SituationIntroduced', { situationId: sit.id, definitionId: def.id });
      emit(local, events, 'SituationEntered', { situationId: sit.id, position: 1 });
      resolveArrivals(ctx, local, sit, 1, events);
      break;
    }
    case 'RelocatePiece': {
      if (actor !== 'world') return fail(state, 'ILLEGAL_COMMAND', 'Only the World relocates powers and specialists.');
      const destination = sitOf(action.destinationSituationId);
      if (!destination) return fail(state, 'ILLEGAL_TARGET', 'Choose a live destination Situation.');
      let piece: PermanentRef | undefined;
      let fromSituationId: string | undefined;
      for (const s2 of local.situations) {
        if (s2.zone.powerSlot?.id === action.pieceId) { piece = s2.zone.powerSlot; fromSituationId = s2.id; }
        const sup = s2.zone.support.find((r) => r.id === action.pieceId);
        if (sup) { piece = sup; fromSituationId = s2.id; }
      }
      if (!piece) { piece = local.reserve.find((r) => r.id === action.pieceId && (r.kind === 'power' || r.kind === 'specialist')); }
      if (!piece || (piece.kind !== 'power' && piece.kind !== 'specialist')) return fail(state, 'ILLEGAL_TARGET', 'Relocate a power or specialist.');
      if (piece.boundTo) return fail(state, 'ILLEGAL_TARGET', 'Bound grogs cannot relocate.');
      if (fromSituationId === destination.id) return fail(state, 'ILLEGAL_TARGET', 'Choose a different Situation.');
      const card = cardOf(ctx, piece.definitionId);
      const cost = Number((card as any)?.relocateCost ?? (piece.kind === 'power' ? 2 : 1));
      // Destination and Unique checks come before payment (manual: check eligibility, then pay).
      if (piece.kind === 'power') {
        if (destination.zone.powerSlot) return fail(state, 'ILLEGAL_TARGET', 'Destination power slot is occupied.');
        if (sameNamePowerElsewhere(local, piece.rulesName, piece.id)) return fail(state, 'ILLEGAL_COMMAND', 'Another power with that name is in play or reserve.');
      } else if (destination.zone.support.length >= 4) return fail(state, 'ILLEGAL_TARGET', 'Destination support places are full.');
      if (!payDay(cost)) return fail(state, 'ILLEGAL_COMMAND', 'Cannot afford the Relocate price.');
      if (piece.kind === 'power') {
        if (fromSituationId) { const from = local.situations.find((s2) => s2.id === fromSituationId)!; from.zone.powerSlot = null; }
        local.reserve = local.reserve.filter((r) => r.id !== piece!.id);
        piece.assignedTo = destination.id; destination.zone.powerSlot = piece;
      } else {
        if (fromSituationId) { const from = local.situations.find((s2) => s2.id === fromSituationId)!; from.zone.support = from.zone.support.filter((r) => r.id !== piece!.id); }
        local.reserve = local.reserve.filter((r) => r.id !== piece!.id);
        piece.assignedTo = destination.id; destination.zone.support.push(piece);
      }
      // Attachments follow the host, including from the reserve (C2-8).
      moveHostAttachments(local, piece.id, fromSituationId ? local.situations.find((s2) => s2.id === fromSituationId) ?? null : null, destination, events);
      spendAction(local, actor);
      emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
      emit(local, events, 'PieceRelocated', { pieceId: piece.id, ...(piece.face === 'up' ? { definitionId: piece.definitionId } : {}), situationId: destination.id });
      break;
    }
    case 'ContainPower': {
      if (actor !== 'world') return fail(state, 'ILLEGAL_COMMAND', 'Only the World may Contain.');
      const power = findPowerAnywhere(local, action.powerId);
      if (!power || typeof power.strain !== 'number' || power.strain <= 0) return fail(state, 'ILLEGAL_TARGET', 'That power has no Strain to contain.');
      if (!payDay(1)) return fail(state, 'ILLEGAL_COMMAND', 'Contain costs 1 Supply.');
      const before = power.strain; power.strain = Math.max(0, power.strain - 2) as 0 | 1 | 2 | 3; power.broken = power.strain >= 3;
      spendAction(local, actor);
      emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
      emit(local, events, 'PowerContained', { powerId: power.id, strainBefore: before, strainAfter: power.strain, source: 'dayAction' });
      break;
    }
    case 'DemobilisePower': {
      if (actor !== 'world') return fail(state, 'ILLEGAL_COMMAND', 'Only the World may Demobilise.');
      const power = findPowerAnywhere(local, action.powerId);
      if (!power || power.strain !== 0) return fail(state, 'ILLEGAL_TARGET', 'Only a power at Strain 0 can be Demobilised.');
      if (!payDay(1)) return fail(state, 'ILLEGAL_COMMAND', 'Demobilise costs 1 Supply.');
      removePiece(local, power, events);
      if (!power.isToken) discardCard(local, power.owner, power.definitionId, events);
      spendAction(local, actor);
      emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
      emit(local, events, 'PowerDemobilised', { definitionId: power.definitionId, face: power.face });
      break;
    }
    case 'RecruitSpecialist': {
      if (actor !== 'world') return fail(state, 'ILLEGAL_COMMAND', 'Only the World may Recruit.');
      const sit = sitOf(action.situationId);
      if (!sit || sit.zone.holding?.controller !== 'world') return fail(state, 'ILLEGAL_TARGET', 'Recruit needs a live Situation with a World holding.');
      if (sit.zone.support.length >= 4) return fail(state, 'ILLEGAL_TARGET', 'No free support place.');
      const spec = ctx.data.findCard((c) => c.family === 'specialist' && c.id === action.profileId);
      if (!spec) return fail(state, 'ILLEGAL_TARGET', 'Unknown specialist profile.');
      const loudAlderman = local.situations.flatMap((x) => x.zone.support).some((r) => r.kind === 'specialist' && r.controller === 'world' && r.rulesName === 'The Loud Alderman');
      const recruitCost = Math.max(0, 2 - (loudAlderman && ctx.data.getSituation(sit.definitionId).district.factionId === 'common-opinion' ? 1 : 0));
      if (!payDay(recruitCost)) return fail(state, 'ILLEGAL_COMMAND', `Recruit costs ${recruitCost} Supplies.`);
      const ref: PermanentRef = { kind: 'specialist', id: `spec-${++local.tokenCounter}`, definitionId: spec.id, rulesName: spec.rulesName, controller: 'world', owner: 'world', face: action.faceDown ? 'down' : 'up', isToken: true, assignedTo: sit.id, used: false };
      sit.zone.support.push(ref);
      spendAction(local, actor);
      emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
      emit(local, events, 'SpecialistRecruited', { situationId: sit.id, tokenId: ref.id, face: ref.face, ...(ref.face === 'up' ? { definitionId: ref.definitionId } : {}) });
      break;
    }
    case 'SealRoute': {
      if (actor !== 'world') return fail(state, 'ILLEGAL_COMMAND', 'Only the World may Seal.');
      const sit = sitOf(action.situationId);
      if (!sit) return fail(state, 'ILLEGAL_TARGET', 'Unknown or departed Situation.');
      if (sit.seals.some((s) => s.stage === action.stage)) return fail(state, 'ILLEGAL_COMMAND', 'That stage already has a seal.');
      const def = ctx.data.getSituation(sit.definitionId);
      const other = action.route === 'A' ? 'B' : 'A';
      const panel = def.positions[sit.position - 1];
      if (!panel || panel.routes[action.stage][other].closed) return fail(state, 'ILLEGAL_COMMAND', 'The other route is not open at this position.');
      sit.seals.push({ stage: action.stage, route: action.route });
      spendAction(local, actor);
      emit(local, events, 'DayActionTaken', { seat: actor, kind: action.kind });
      emit(local, events, 'SealPlaced', { situationId: sit.id, stage: action.stage, route: action.route, securedAwardDelta: 1 });
      break;
    }
    case 'SpendIntel': return fail(state, 'ILLEGAL_COMMAND', 'Use the SpendIntel command (not inside DayAction).');
    default: return fail(state, 'ILLEGAL_COMMAND', 'Unknown Day action.');
  }

  emit(local, events, 'TurnStarted', { seat: local.activeSeat === 'troupe' ? 'world' : 'troupe', phase: 'day' });
  switchTurn(local);
  return commitEvents(local, events);
}

export type RevealTarget = { kind: 'piece'; piece: PermanentRef } | { kind: 'plan'; plan: PreparedPlan; seat: Seat };

/** A face-down item at a Situation the Troupe may reveal: a face-down creature there, or a Plan
 * placed there whose identity is not yet known (either owner's; a World Plan is named by its
 * public instance handle). Without an id, the first face-down creature, then the first such Plan. */
export function revealTargetAt(state: GameState, sit: SituationState, itemId?: string): RevealTarget | undefined {
  const hiddenPlan = (seat: Seat, id?: string): PreparedPlan | undefined => {
    const p = state.players[seat];
    const plan = id ? findPreparedPlan(p, id, { viewer: 'troupe', situationId: sit.id }) : p.preparedPlans.find((x) => x.mode === 'placed' && x.situationId === sit.id && !x.knownIdentity);
    return plan && plan.mode === 'placed' && plan.situationId === sit.id && !plan.knownIdentity ? plan : undefined;
  };
  if (itemId) {
    const piece = findPieceAt(state, sit, itemId);
    if (piece) return piece.face === 'down' ? { kind: 'piece', piece } : undefined;
    for (const seat of ['world', 'troupe'] as Seat[]) { const plan = hiddenPlan(seat, itemId); if (plan) return { kind: 'plan', plan, seat }; }
    return undefined;
  }
  const piece = findFaceDownAt(sit);
  if (piece) return { kind: 'piece', piece };
  for (const seat of ['world', 'troupe'] as Seat[]) { const plan = hiddenPlan(seat); if (plan) return { kind: 'plan', plan, seat }; }
  return undefined;
}

/** Make a Troupe reveal of a chosen item, then resolve its Drives. An item already revealed (for
 * example by a Drive after the Reconnoitre was paid) gives no further reveal and no retarget. */
export function applyReveal(ctx: EngineContext, state: GameState, events: GameEvent[], sit: SituationState, target: RevealTarget): void {
  if (target.kind === 'piece') {
    if (target.piece.face !== 'down') return;
    target.piece.face = 'up';
    emit(state, events, 'ItemRevealed', { situationId: sit.id, itemId: target.piece.id, rulesName: target.piece.rulesName });
  } else {
    if (target.plan.knownIdentity) return;
    target.plan.knownIdentity = true;
    emit(state, events, 'ItemRevealed', { situationId: sit.id, planId: target.plan.instanceId ?? target.plan.cardId, seat: target.seat });
  }
  runCompulsoryChain(ctx, state, events, sit.id, 'troupeReveal');
}

function findPieceAt(state: GameState, sit: SituationState, id: string): PermanentRef | undefined {
  return sit.zone.support.find((r) => r.id === id) ?? (sit.zone.powerSlot?.id === id ? sit.zone.powerSlot : undefined);
}
function findFaceDownAt(sit: SituationState): PermanentRef | undefined {
  return sit.zone.support.find((r) => r.face === 'down') ?? (sit.zone.powerSlot?.face === 'down' ? sit.zone.powerSlot : undefined);
}

export function handleSpendIntel(ctx: EngineContext, state: GameState, actor: Seat, situationId: string, itemId: string): ReduceResult {
  if (actor !== 'troupe') return fail(state, 'ILLEGAL_COMMAND', 'Only the Troupe spends Intel.');
  const windowOk = (state.phase.kind === 'day' && state.activeSeat === 'troupe') || (state.phase.kind === 'dusk' && state.phase.stage === 'intel') || (state.phase.kind === 'night' && state.pending.attempt?.step === '1b' && state.activeSeat === 'troupe');
  if (!windowOk) return fail(state, 'WRONG_PHASE', 'No Intel window is open.');
  // NIGHT-012: the step-1b window spends Intel only at the active Situation (ENG-09).
  if (state.phase.kind === 'night' && situationId !== state.night?.targetSituationId) return fail(state, 'ILLEGAL_TARGET', 'During a Night, Intel is spent only at the active Situation.', 'NIGHT-012');
  const local = clone(state); const events: GameEvent[] = [];
  const sit = liveSituations(local).find((s) => s.id === situationId);
  if (!sit) return fail(state, 'ILLEGAL_TARGET', 'Unknown or departed Situation.');
  const count = local.players.troupe.resources.intelBySituation[sit.id] ?? 0;
  if (count < 1) return fail(state, 'ILLEGAL_COMMAND', 'No Intel at that Situation.');
  const item = findPieceAt(local, sit, itemId);
  const plan = findPreparedPlan(local.players.troupe, itemId, { viewer: 'troupe', situationId: sit.id });
  const planAtSit = plan && plan.mode === 'placed' && plan.situationId === sit.id && !plan.knownIdentity ? plan : undefined;
  // A World Plan is named by its public instance handle only (C2-11).
  const worldPlan = findPreparedPlan(local.players.world, itemId, { viewer: 'troupe', situationId: sit.id });
  const worldPlanAtSit = worldPlan && worldPlan.mode === 'placed' && worldPlan.situationId === sit.id && !worldPlan.knownIdentity ? worldPlan : undefined;
  if ((!item || item.face !== 'down') && !planAtSit && !worldPlanAtSit) return fail(state, 'ILLEGAL_TARGET', 'Choose a face-down item there.');
  local.players.troupe.resources.intelBySituation[sit.id] = count - 1;
  emit(local, events, 'IntelSpent', { situationId: sit.id, remaining: count - 1 });
  if (item && item.face === 'down') {
    item.face = 'up';
    emit(local, events, 'ItemRevealed', { situationId: sit.id, itemId: item.id, rulesName: item.rulesName });
  } else if (planAtSit) {
    planAtSit.knownIdentity = true;
    emit(local, events, 'ItemRevealed', { situationId: sit.id, planId: planAtSit.instanceId ?? planAtSit.cardId });
  } else if (worldPlanAtSit) {
    worldPlanAtSit.knownIdentity = true;
    emit(local, events, 'ItemRevealed', { situationId: sit.id, planId: worldPlanAtSit.instanceId ?? worldPlanAtSit.cardId });
  }
  runCompulsoryChain(ctx, local, events, sit.id, 'troupeReveal');
  return commitEvents(local, events);
}

// ------------------------------------------------------------------ DAWN

export function startDawn(ctx: EngineContext, state: GameState, events: GameEvent[]): void {
  const local = state;
  const cycle = local.meta.cycle;
  emit(local, events, 'DawnStarted', { cycle, first: cycle === 1 });
  if (cycle === 1) {
    local.phase = { kind: 'dawn', stage: 'reset' };
    finishDawn(ctx, local, events, [], []);
    return;
  }
  local.phase = { kind: 'dawn', stage: 'drift' };
  const advanced: string[] = [];
  for (const sit of liveSituations(local)) {
    const def = ctx.data.getSituation(sit.definitionId);
    const final = POS[def.finalPosition] ?? 4;
    const from = sit.position;
    if (from < final) { sit.position += 1; advanced.push(sit.id); emit(local, events, 'SituationDrifted', { situationId: sit.id, from, to: sit.position }); emit(local, events, 'PanelChanged', { situationId: sit.id, position: sit.position }); }
  }
  local.pending.dawn = { advanced, entered: [] };
  local.phase.stage = 'refill';
  local.activeSeat = 'world';
  if (liveSituations(local).length < 5 && local.queue.length > 0) {
    emit(local, events, 'RefillOffered', { choices: local.queue.slice(0, 2) });
    return;
  }
  finishDawn(ctx, local, events, advanced, []);
}

export function handleChooseDawnRefill(ctx: EngineContext, state: GameState, actor: Seat, queueCardId: string): ReduceResult {
  if (state.phase.kind !== 'dawn' || state.phase.stage !== 'refill') return fail(state, 'WRONG_PHASE', 'No refill window is open.');
  if (actor !== 'world') return fail(state, 'NOT_YOUR_TURN', 'The World chooses refills.');
  const local = clone(state); const events: GameEvent[] = [];
  const choices = local.queue.slice(0, 2);
  if (!choices.includes(queueCardId)) return fail(state, 'ILLEGAL_TARGET', 'Refill must be one of the next two queue cards.');
  local.queue = local.queue.filter((id) => id !== queueCardId);
  const def = ctx.data.getSituation(queueCardId);
  const sit: SituationState = { id: `s-new-${++local.district.creationCounter}`, definitionId: def.id, position: 1, creationOrder: local.district.creationCounter, tier: def.tier, seals: [], holdMarker: 'unused', intel: 0, zone: { powerSlot: null, support: [], holding: null }, attached: [], live: true };
  local.situations.push(sit);
  local.pending.dawn ??= { advanced: [], entered: [] };
  local.pending.dawn.entered.push(sit.id);
  emit(local, events, 'RefillChosen', { queueCardId, situationId: sit.id, creationOrder: sit.creationOrder });
  emit(local, events, 'SituationEntered', { situationId: sit.id, position: 1 });
  if (liveSituations(local).length < 5 && local.queue.length > 0) {
    emit(local, events, 'RefillOffered', { choices: local.queue.slice(0, 2) });
    return commitEvents(local, events);
  }
  const advanced = local.pending.dawn.advanced;
  const entered = local.pending.dawn.entered;
  finishDawn(ctx, local, events, advanced, entered);
  return commitEvents(local, events);
}

function finishDawn(ctx: EngineContext, state: GameState, events: GameEvent[], advanced: string[], entered: string[]): void {
  // Manual ch. 11: one shared arrival step for every Situation that advanced or entered, in creation
  // order; when several arrivals in that step name the same Unique power, the first in creation
  // order summons it and later ones do nothing (C3-2).
  const arriving = [...advanced.map((id) => ({ id, entered: false })), ...entered.map((id) => ({ id, entered: true }))]
    .map((x) => ({ ...x, sit: state.situations.find((s) => s.id === x.id) }))
    .filter((x): x is { id: string; entered: boolean; sit: SituationState } => Boolean(x.sit))
    .sort((a, b) => a.sit.creationOrder - b.sit.creationOrder);
  const stepPowers = new Set<string>();
  for (const x of arriving) resolveArrivals(ctx, state, x.sit, x.entered ? 1 : x.sit.position, events, stepPowers);
  state.pending.dawn = undefined;
  if (state.recoveryDue) {
    const unbound = (seat: Seat) => state.players[seat].preparedPlans.filter((p) => p.mode === 'unbound');
    state.phase = { kind: 'dawn', stage: 'recovery' };
    state.activeSeat = 'world';
    state.pending.recovery = {
      placed: state.reserve.length === 0,
      plans: {
        troupe: unbound('troupe').length === 0 ? [] : null,
        world: unbound('world').length === 0 ? [] : null,
      },
      revealed: false,
    };
    emit(state, events, 'RecoveryWindowOpened', {
      reserved: state.reserve.map((r) => ({ permanentId: r.id, definitionId: r.definitionId, kind: r.kind })),
      plans: { troupe: unbound('troupe').length, world: unbound('world').length },
    });
    if (state.pending.recovery.placed && state.pending.recovery.plans.troupe !== null && state.pending.recovery.plans.world !== null) {
      finalizeRecovery(ctx, state, events);
    }
    return;
  }
  completeDawn(ctx, state, events);
}

function completeDawn(ctx: EngineContext, state: GameState, events: GameEvent[]): void {
  state.recoveryDue = false;
  state.pending.recovery = null;
  emit(state, events, 'MarkersReset', {});
  emit(state, events, 'StunCleared', {});
  for (const seat of ['troupe', 'world'] as Seat[]) {
    const p = state.players[seat];
    for (const c of p.creatures) {
      if (c.fatigue === 'new') c.fatigue = 'old';
      else if (c.fatigue === 'old') c.fatigue = null;
      const printed = Number((cardOf(ctx, c.definitionId)?.effort) ?? 2);
      const target = c.fatigue ? 1 : 2;
      if (c.effort == null || c.effort < target) c.effort = Math.min(printed, target);
    }
    p.dailySteerUsed = false;
    for (const c of p.creatures) { c.used = false; c.stunned = false; }
    for (const t2 of state.equipment) { t2.used = false; t2.stunned = false; }
    for (const s2 of state.situations) {
      for (const r of s2.zone.support) { r.used = false; r.stunned = false; }
      if (s2.zone.powerSlot) { s2.zone.powerSlot.used = false; s2.zone.powerSlot.driveFired = false; s2.zone.powerSlot.stunned = false; }
      if (s2.zone.holding) s2.zone.holding.used = false;
    }
    for (const g of state.covenant.grogs) { g.used = false; g.stunned = false; }
    const before = p.resources.supplies;
    p.resources.supplies = Math.min(12, before + 3);
    p.resources.dayActions = 4;
    drawOne(state, seat, events);
  }
  state.phase = { kind: 'day', actionsLeft: { troupe: 4, world: 4 }, passesInRow: 0 };
  state.activeSeat = state.meta.cycle % 2 === 1 ? 'world' : 'troupe';
  state.pending.dusk = undefined;
  emit(state, events, 'DawnResolved', { cycle: state.meta.cycle, firstDawn: false });
  emit(state, events, 'PhaseChanged', { phase: 'day', activeSeat: state.activeSeat });
}

/** An unbound Plan of the owner's, by instance id or by a card id naming exactly one unbound copy. */
function unboundPlan(player: GameState['players'][Seat], id: string) {
  const unbound = player.preparedPlans.filter((p) => p.mode === 'unbound');
  const byInstance = unbound.find((p) => p.instanceId === id);
  if (byInstance) return byInstance;
  const byCard = unbound.filter((p) => p.cardId === id);
  return byCard.length === 1 ? byCard[0] : undefined;
}

function finalizeRecovery(ctx: EngineContext, state: GameState, events: GameEvent[]): void {
  const rec = state.pending.recovery;
  if (!rec) return;
  for (const seat of ['troupe', 'world'] as Seat[]) {
    const assignments = rec.plans[seat] ?? [];
    for (const a of assignments) {
      const plan = unboundPlan(state.players[seat], a.planId);
      if (!plan) continue;
      // A recovered Plan was not prepared at its new Situation (manual ch. 8 recovery step 5).
      delete plan.preparedAt;
      if (a.situationId && state.situations.some((s) => s.id === a.situationId && s.live)) {
        plan.mode = 'placed'; plan.situationId = a.situationId;
        emit(state, events, 'PlanReplaced', { seat, planId: plan.cardId, situationId: a.situationId }, { seat });
      } else {
        plan.mode = 'unbound'; plan.situationId = null;
      }
    }
  }
  state.recoveryDue = false;
  state.pending.recovery = null;
  emit(state, events, 'PlanDestinationsRevealed', {});
  emit(state, events, 'RecoveryCompleted', {});
  completeDawn(ctx, state, events);
}

export function handlePlaceReserved(ctx: EngineContext, state: GameState, actor: Seat, assignments: { permanentId: string; situationId: string | null }[]): ReduceResult {
  if (state.phase.kind !== 'dawn' || state.phase.stage !== 'recovery' || !state.pending.recovery) return fail(state, 'WRONG_PHASE', 'No recovery window is open.');
  if (actor !== 'world') return fail(state, 'NOT_YOUR_TURN', 'The World places reserved permanents.');
  if (state.pending.recovery.placed) return fail(state, 'ILLEGAL_COMMAND', 'Reserved permanents were already placed.');
  const local = clone(state); const events: GameEvent[] = [];
  const rec = local.pending.recovery!;
  for (const a of assignments) {
    const piece = local.reserve.find((r) => r.id === a.permanentId);
    if (!piece) return fail(state, 'ILLEGAL_TARGET', 'Not a reserved permanent.');
    if (!a.situationId) continue;
    const sit = liveSituations(local).find((s) => s.id === a.situationId);
    if (!sit) return fail(state, 'ILLEGAL_TARGET', 'Destination is not live.');
    if (piece.kind === 'power') {
      if (sit.zone.powerSlot) return fail(state, 'ILLEGAL_TARGET', 'Power slot is occupied.');
      if (sameNamePowerElsewhere(local, piece.rulesName, piece.id)) return fail(state, 'ILLEGAL_COMMAND', 'Another power with that name is in play or reserve.');
      sit.zone.powerSlot = piece;
    } else if (piece.kind === 'specialist' || piece.kind === 'grog') {
      if (sit.zone.support.length >= 4) return fail(state, 'ILLEGAL_TARGET', 'Support places are full.');
      sit.zone.support.push(piece);
    } else if (piece.kind === 'holding') {
      if (sit.zone.holding) return fail(state, 'ILLEGAL_TARGET', 'Holding slot is occupied.');
      sit.zone.holding = piece;
    } else return fail(state, 'ILLEGAL_TARGET', 'That permanent cannot be placed by recovery.');
    piece.assignedTo = sit.id;
    for (const att of piece.attachmentsHeld ?? []) {
      att.hostId = piece.id;
      sit.attached.push(att);
      emit(local, events, 'AttachmentRecovered', { attachmentId: att.id, hostId: piece.id });
    }
    piece.attachmentsHeld = [];
    local.reserve = local.reserve.filter((r) => r.id !== piece.id);
    emit(local, events, 'ReservedPermanentPlaced', { permanentId: piece.id, definitionId: piece.definitionId, situationId: sit.id });
  }
  rec.placed = true;
  emit(local, events, 'ReservedPermanentsPlaced', { assignments });
  if (rec.plans.troupe !== null && rec.plans.world !== null) finalizeRecovery(ctx, local, events);
  else emit(local, events, 'RecoveryPlanWindowOpened', {});
  return commitEvents(local, events);
}

export function handleRecoveryPlans(ctx: EngineContext, state: GameState, actor: Seat, assignments: { planId: string; situationId: string | null }[]): ReduceResult {
  if (state.phase.kind !== 'dawn' || state.phase.stage !== 'recovery' || !state.pending.recovery) return fail(state, 'WRONG_PHASE', 'No recovery window is open.');
  if (!state.pending.recovery.placed) return fail(state, 'ILLEGAL_COMMAND', 'The World must place reserved permanents first.');
  const local = clone(state); const events: GameEvent[] = [];
  const rec = local.pending.recovery!;
  if (rec.plans[actor] !== null) return fail(state, 'ILLEGAL_COMMAND', 'Destinations already submitted.');
  const named = new Set<unknown>();
  for (const a of assignments) {
    const plan = unboundPlan(local.players[actor], a.planId);
    if (!plan || named.has(plan)) return fail(state, 'ILLEGAL_TARGET', 'Not one of your unbound Plans (name a copy by its instance id).');
    named.add(plan);
    if (a.situationId && !liveSituations(local).some((s) => s.id === a.situationId)) return fail(state, 'ILLEGAL_TARGET', 'Destination is not live.');
  }
  rec.plans[actor] = assignments;
  emit(local, events, 'RecoveryDestinationSubmitted', { seat: actor }, 'server');
  if (rec.plans.troupe !== null && rec.plans.world !== null) finalizeRecovery(ctx, local, events);
  return commitEvents(local, events);
}

// ------------------------------------------------------------------ ARRIVALS

/** Resolve a Situation's printed arrivals at `position`. `powersResolved` collects the Unique power
 * names already named in the current arrival step; pass one shared set for the whole Dawn step. */
export function resolveArrivals(ctx: EngineContext, state: GameState, sit: SituationState, position: number, events: GameEvent[], powersResolved: Set<string> = new Set()): void {
  const def = ctx.data.getSituation(sit.definitionId);
  const entries = def.escalation.filter((e) => (POS[e.position] ?? 0) === position);
  for (const entry of entries) {
    if (entry.type === 'musterPoint' && entry.holdingId) {
      if (sit.zone.holding) { emit(state, events, 'ArrivalSuppressed', { situationId: sit.id, reason: 'capacity', kind: 'holding' }); continue; }
      const holding = cardOf(ctx, entry.holdingId);
      if (!holding) continue;
      sit.zone.holding = { kind: 'holding', id: `hold-${++state.tokenCounter}`, definitionId: holding.id, rulesName: holding.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: true, assignedTo: sit.id, role: 'temporary' };
      emit(state, events, 'ArrivalResolved', { situationId: sit.id, position, kind: 'musterPoint', definitionId: holding.id, instanceId: sit.zone.holding.id });
    } else if (entry.type === 'grog') {
      if (sit.zone.support.length >= 4) { emit(state, events, 'ArrivalSuppressed', { situationId: sit.id, reason: 'capacity', kind: 'grog' }); continue; }
      const factionHolding = ctx.data.cardsByFamily('holding').find((c) => c.side === 'world' && c.factionId === entry.factionId && (c.roles ?? []).includes('musterPoint'));
      const profile = (factionHolding?.grogProfile as any)?.name ?? 'Grog';
      const ref: PermanentRef = { kind: 'grog', id: `grog-${++state.tokenCounter}`, definitionId: factionHolding?.id ?? 'grog', rulesName: profile, controller: 'world', owner: 'world', face: 'up', isToken: true, assignedTo: sit.id, boundTo: sit.id, fragile: false };
      sit.zone.support.push(ref);
      emit(state, events, 'ArrivalResolved', { situationId: sit.id, position, kind: 'grog', profile, instanceId: ref.id });
    } else if (entry.type === 'specialistToken') {
      if (sit.zone.support.length >= 4) { emit(state, events, 'ArrivalSuppressed', { situationId: sit.id, reason: 'capacity', kind: 'specialist' }); continue; }
      const spec = ctx.data.findCard((c) => c.family === 'specialist' && (c.id === entry.specialistId || c.rulesName === entry.name));
      if (!spec) continue;
      const ref: PermanentRef = { kind: 'specialist', id: `spec-${++state.tokenCounter}`, definitionId: spec.id, rulesName: spec.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: true, assignedTo: sit.id, used: false };
      sit.zone.support.push(ref);
      emit(state, events, 'ArrivalResolved', { situationId: sit.id, position, kind: 'specialist', definitionId: spec.id, instanceId: ref.id });
    } else if (entry.type === 'powerToken') {
      const power = ctx.data.findCard((c) => c.family === 'worldPower' && (c.id === entry.powerId || c.rulesName === entry.name));
      if (!power) continue;
      if (powersResolved.has(power.rulesName)) { emit(state, events, 'ArrivalSuppressed', { situationId: sit.id, reason: 'duplicatePower', kind: 'power' }); continue; }
      powersResolved.add(power.rulesName);
      if (sit.zone.powerSlot) { emit(state, events, 'ArrivalSuppressed', { situationId: sit.id, reason: 'capacity', kind: 'power' }); continue; }
      const inPlay = state.situations.flatMap((s2) => s2.zone.powerSlot ? [s2.zone.powerSlot] : []);
      const existing = [...inPlay, ...state.reserve.filter((r) => r.kind === 'power')].find((r) => r.rulesName === power.rulesName);
      if (existing) {
        // Unique summoning (CRE-090/091): move the named power, keeping its state, and reveal it.
        for (const s2 of state.situations) if (s2.zone.powerSlot?.id === existing.id) s2.zone.powerSlot = null;
        state.reserve = state.reserve.filter((r) => r.id !== existing.id);
        existing.assignedTo = sit.id;
        existing.face = 'up';
        sit.zone.powerSlot = existing;
        emit(state, events, 'PowerSummoned', { situationId: sit.id, powerId: existing.id, definitionId: existing.definitionId });
      } else {
        sit.zone.powerSlot = { kind: 'power', id: `pw-${++state.tokenCounter}`, definitionId: power.id, rulesName: power.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: true, assignedTo: sit.id, strain: 0, broken: false, used: false, driveFired: false, attached: [] };
      }
      emit(state, events, 'ArrivalResolved', { situationId: sit.id, position, kind: 'power', definitionId: power.id, instanceId: sit.zone.powerSlot.id });
    }
  }
}

// ------------------------------------------------------------------ DUSK

export function handleSubmitDiscards(ctx: EngineContext, state: GameState, actor: Seat, cardIds: string[]): ReduceResult {
  if (state.phase.kind !== 'dusk' || state.phase.stage !== 'discard') return fail(state, 'WRONG_PHASE', 'No discard window is open.');
  const local = clone(state); const events: GameEvent[] = [];
  const p = local.players[actor];
  local.pending.dusk ??= { submitted: { troupe: false, world: false } };
  local.pending.dusk.discarded ??= { troupe: [], world: [] };
  if (local.pending.dusk.submitted[actor]) return fail(state, 'ILLEGAL_COMMAND', 'You already submitted discards.');
  const need = p.hand.length - 7;
  if (need <= 0) return fail(state, 'ILLEGAL_COMMAND', 'You do not need to discard.');
  if (cardIds.length !== need) return fail(state, 'ILLEGAL_COMMAND', `Discard exactly ${need} cards.`);
  // cardIds may repeat when a hand has duplicate copies; each entry removes one copy.
  const hand = [...p.hand];
  for (const id of cardIds) {
    const index = hand.indexOf(id);
    if (index < 0) return fail(state, 'ILLEGAL_TARGET', 'Discard cards from your hand only.');
    hand.splice(index, 1);
  }
  // Discarding is a public exit, so a revealed copy (DEC-ENGINE-21) leaves before a hidden one —
  // but only once the discards are revealed together; until then `revealedHand` must not hint at
  // the hidden choice. Compute the post-reveal list now (from the pre-discard list) and apply it at
  // the reveal; `reduce` keeps `revealedHand` a sub-multiset of the hand in between.
  if (p.revealedHand?.length) {
    const after: PlayerState = { ...p, revealedHand: [...p.revealedHand] };
    dropRevealedCopies(after, cardIds);
    local.pending.dusk.revealedAfter ??= {};
    local.pending.dusk.revealedAfter[actor] = after.revealedHand ?? [];
  }
  p.hand = hand;
  // Discards stay hidden until both seats have submitted; then they are revealed together.
  local.pending.dusk.discarded![actor] = [...cardIds];
  local.pending.dusk.submitted[actor] = true;
  if (local.pending.dusk.submitted.troupe && local.pending.dusk.submitted.world) {
    for (const seat of ['troupe','world'] as Seat[]) {
      const discarded = local.pending.dusk.discarded![seat] ?? [];
      local.players[seat].discard.push(...discarded);
      const revealedAfter = local.pending.dusk.revealedAfter?.[seat];
      if (revealedAfter) local.players[seat].revealedHand = revealedAfter;
      emit(local, events, 'CardsDiscarded', { seat, count: discarded.length, cardIds: discarded });
    }
    delete local.pending.dusk.revealedAfter;
    local.phase.stage = 'intel';
    emit(local, events, 'DuskIntelOpened', {});
  }
  return commitEvents(local, events);
}

export function handleDecline(ctx: EngineContext, state: GameState, actor: Seat): ReduceResult {
  if (state.phase.kind !== 'dusk') return fail(state, 'WRONG_PHASE', 'Decline happens at Dusk.');
  const stage = state.phase.stage;
  const discardPending = state.pending.dusk && (!state.pending.dusk.submitted.troupe || !state.pending.dusk.submitted.world);
  if (stage === 'discard' && discardPending) return fail(state, 'ILLEGAL_COMMAND', 'Complete the discard step first.');
  if (actor !== 'troupe') return fail(state, 'NOT_YOUR_TURN', 'The Troupe chooses commit or decline.');
  const local = clone(state); const events: GameEvent[] = [];
  local.players.world.resources.responses = 3;
  emit(local, events, 'ResponsesGranted', { seat: 'world', count: 3 });
  emit(local, events, 'NightDeclined', {});
  emit(local, events, 'NightSkipped', {});
  enterAftermath(ctx, local, events, true);
  return commitEvents(local, events);
}

export function handleCommit(ctx: EngineContext, state: GameState, actor: Seat, situationId: string, party: string[], carried: string[]): ReduceResult {
  if (state.phase.kind !== 'dusk') return fail(state, 'WRONG_PHASE', 'Commit happens at Dusk.');
  const discardPending = state.pending.dusk && (!state.pending.dusk.submitted.troupe || !state.pending.dusk.submitted.world);
  if (state.phase.stage === 'discard' && discardPending) return fail(state, 'ILLEGAL_COMMAND', 'Complete the discard step first.');
  if (actor !== 'troupe') return fail(state, 'NOT_YOUR_TURN', 'The Troupe commits the endeavour.');
  const local = clone(state); const events: GameEvent[] = [];
  const sit = liveSituations(local).find((s) => s.id === situationId);
  if (!sit) return fail(state, 'ILLEGAL_TARGET', 'Commit to a live Situation.');
  if (party.length < 1 || party.length > 3) return fail(state, 'ILLEGAL_COMMAND', 'Party must be 1-3 creatures.');
  const seen = new Set<string>();
  for (const id of party) {
    const c = local.players.troupe.creatures.find((x) => x.id === id);
    if (!c || seen.has(id) || (c.effort ?? 0) < 1) return fail(state, 'ILLEGAL_TARGET', 'Each party creature needs available effort and must be distinct.');
    seen.add(id);
  }
  if (carried.length > 2) return fail(state, 'ILLEGAL_COMMAND', 'Carry at most two items.');
  for (const id of carried) {
    if (!local.equipment.some((t) => t.id === id) && !local.covenant.grogs.some((g) => g.id === id)) return fail(state, 'ILLEGAL_TARGET', 'Carried items must be deployed tools or covenant grogs.');
  }
  local.players.world.resources.responses = 3;
  local.night = { targetSituationId: situationId, party: [...party], carried: [...carried], beatsRemaining: 6, stage: 'approach', stageIndex: 0, outcome: null, started: true, salvaging: false, handPlanPlayed: false };
  local.phase = { kind: 'night', beatsLeft: 6, stage: 'approach' };
  local.activeSeat = 'troupe';
  local.pending.dusk = undefined;
  emit(local, events, 'CommitmentDeclared', { situationId, party, carried });
  emit(local, events, 'ResponsesGranted', { seat: 'world', count: 3 });
  emit(local, events, 'NightStarted', { situationId, beats: 6 });
  emit(local, events, 'PhaseChanged', { phase: 'night' });
  return commitEvents(local, events);
}

// ------------------------------------------------------------------ AFTERMATH

export function enterAftermath(ctx: EngineContext, state: GameState, events: GameEvent[], declined: boolean): void {
  state.phase = { kind: 'aftermath', stage: 'start' };
  state.aftermath = { step: 1, phase: 1, declined, targetOutcome: state.night?.outcome === 'secured' ? 'secured' : state.night?.outcome === 'salvaged' ? 'salvaged' : state.night?.outcome === 'overrun' ? 'overrun' : null, capturedWorldConcluded: [], provisionalHoldSituationIds: [], pendingTroupeRewards: [], pendingWorldRewards: [], sacrificed: [], decision: null };
  state.activeSeat = 'world';
  emit(state, events, 'AftermathStarted', { declined });
  emit(state, events, 'PhaseChanged', { phase: 'aftermath' });
  // If no discharge is possible, step 1 ends immediately and steps 2-8 run deterministically for M2.
  const dischargesPossible = state.players.world.resources.responses > 0 && state.players.world.resources.supplies >= 1 && anyStrain(state);
  if (!dischargesPossible) {
    state.players.world.resources.responses = 0;
    emit(state, events, 'AftermathStepCompleted', { step: 1 });
    advanceAftermath(ctx, state, events);
  }
}

function anyStrain(state: GameState): boolean {
  return state.situations.some((s) => (s.zone.powerSlot?.strain ?? 0) > 0) || state.reserve.some((p) => (p.strain ?? 0) > 0);
}

export function handleAftermathChoice(ctx: EngineContext, state: GameState, actor: Seat, choice: AftermathChoice): ReduceResult {
  if (state.phase.kind !== 'aftermath' || !state.aftermath) return fail(state, 'WRONG_PHASE', 'Not the Aftermath.');
  const local = clone(state); const events: GameEvent[] = [];
  const am = local.aftermath!;
  if (choice.kind === 'discharge') {
    if (actor !== 'world') return fail(state, 'NOT_YOUR_TURN', 'The World discharges responses.');
    const power = findPowerAnywhere(local, choice.powerId);
    if (!power || (power.strain ?? 0) <= 0) return fail(state, 'ILLEGAL_TARGET', 'No Strain to discharge.');
    if (local.players.world.resources.responses < 1 || local.players.world.resources.supplies < 1) return fail(state, 'ILLEGAL_COMMAND', 'Need 1 response and 1 Supply.');
    local.players.world.resources.responses -= 1;
    local.players.world.resources.supplies -= 1;
    const before = power.strain!;
    power.strain = Math.max(0, power.strain! - 1) as 0 | 1 | 2 | 3;
    if (power.strain < 3) power.broken = false;
    emit(local, events, 'ContainmentDischarged', { powerId: power.id, strainBefore: before, strainAfter: power.strain });
    return commitEvents(local, events);
  }
  if (choice.kind === 'endStep1') {
    if (actor !== 'world') return fail(state, 'NOT_YOUR_TURN', 'The World ends its discharge step.');
    local.players.world.resources.responses = 0;
    emit(local, events, 'AftermathStepCompleted', { step: 1 });
    advanceAftermath(ctx, local, events);
    return commitEvents(local, events);
  }
  const decision = am.decision;
  if (!decision) return fail(state, 'ILLEGAL_COMMAND', 'No Aftermath decision is open.');
  if (actor !== (decision.kind === 'sacrifice' ? 'world' : decision.kind === 'troupeReward' ? 'troupe' : 'world')) return fail(state, 'NOT_YOUR_TURN', 'Not your Aftermath decision.');
  if (choice.kind === 'troupeReward') {
    if (decision.kind !== 'troupeReward') return fail(state, 'ILLEGAL_COMMAND', 'Not a reward-discard decision.');
    if (choice.discardHoldingId) {
      if (!local.covenant.holdings.some((h) => h.id === choice.discardHoldingId)) return fail(state, 'ILLEGAL_TARGET', 'No such covenant holding.');
      const dropped = local.covenant.holdings.find((h) => h.id === choice.discardHoldingId)!;
      local.covenant.holdings = local.covenant.holdings.filter((h) => h.id !== dropped.id);
      local.players.troupe.discard.push(dropped.definitionId);
      emit(local, events, 'HoldingDiscarded', { holdingId: dropped.id, definitionId: dropped.definitionId });
    }
    placeHoldingReward(ctx, local, decision.rewardDefinitionId, 'troupe', events);
    am.pendingTroupeRewards = am.pendingTroupeRewards.filter((r) => r !== decision.rewardDefinitionId);
    am.decision = null;
    advanceAftermath(ctx, local, events);
    return commitEvents(local, events);
  }
  if (choice.kind === 'worldRewards') {
    if (decision.kind !== 'worldRewards') return fail(state, 'ILLEGAL_COMMAND', 'Not a reward-placement decision.');
    if (choice.placements.length !== decision.rewards.length) return fail(state, 'ILLEGAL_COMMAND', 'Place every reward exactly once.');
    const freeZones = liveSituations(local).filter((s) => !s.zone.holding).length;
    const toReserve = choice.placements.filter((p) => !p.situationId).length;
    if (toReserve > Math.max(0, decision.rewards.length - freeZones)) return fail(state, 'ILLEGAL_TARGET', 'Rewards must use free live zones before the reserve.');
    const usedZones = new Set<string>();
    const rewardsLeft = [...decision.rewards];
    for (const p of choice.placements) {
      if (!rewardsLeft.includes(p.definitionId)) return fail(state, 'ILLEGAL_COMMAND', 'Invalid reward placement list.');
      rewardsLeft.splice(rewardsLeft.indexOf(p.definitionId), 1);
      const def = cardOf(ctx, p.definitionId);
      if (!def) return fail(state, 'ILLEGAL_TARGET', 'Unknown reward holding.');
      if (p.situationId) {
        const sit = local.situations.find((s) => s.id === p.situationId && s.live);
        if (!sit) return fail(state, 'ILLEGAL_TARGET', 'Reward destination must be a live Situation.');
        if (sit.zone.holding) return fail(state, 'ILLEGAL_TARGET', 'That zone already has a holding.');
        if (usedZones.has(sit.id)) return fail(state, 'ILLEGAL_TARGET', 'Two rewards cannot use the same zone.');
        usedZones.add(sit.id);
        const ref: PermanentRef = { kind: 'holding', id: `hold-${++local.tokenCounter}`, definitionId: def.id, rulesName: def.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: true, role: 'reward', assignedTo: sit.id };
        sit.zone.holding = ref;
        emit(local, events, 'RewardHoldingGained', { definitionId: def.id, controller: 'world', destination: 'zone', situationId: sit.id });
      } else {
        const ref: PermanentRef = { kind: 'holding', id: `hold-${++local.tokenCounter}`, definitionId: def.id, rulesName: def.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: true, role: 'reward' };
        local.reserve.push(ref);
        emit(local, events, 'RewardHoldingGained', { definitionId: def.id, controller: 'world', destination: 'reserve' });
      }
    }
    am.pendingWorldRewards = [];
    am.decision = null;
    advanceAftermath(ctx, local, events);
    return commitEvents(local, events);
  }
  if (choice.kind === 'cap') {
    if (decision.kind !== 'cap') return fail(state, 'ILLEGAL_COMMAND', 'Not a cap decision.');
    const chosen = decision.candidates.filter((c) => choice.pointIds.includes(c.id));
    if (chosen.length !== choice.pointIds.length) return fail(state, 'ILLEGAL_TARGET', 'Unknown point selection.');
    const total = chosen.reduce((n, c) => n + c.amount, 0);
    if (total > decision.cap) return fail(state, 'ILLEGAL_COMMAND', 'Selection exceeds the cap.');
    const all = decision.candidates;
    let best = 0;
    // maximal subset check (small sets: try all subsets)
    for (let mask = 0; mask < 1 << all.length; mask++) {
      let sum = 0;
      for (let i = 0; i < all.length; i++) if (mask & (1 << i)) sum += all[i]!.amount;
      if (sum <= decision.cap && sum > best) best = sum;
    }
    if (total < best) return fail(state, 'ILLEGAL_COMMAND', 'Choose a maximal whole-award selection.');
    const selectedIds = new Set(chosen.map((c) => c.id));
    for (const c of all) {
      if (c.source === 'conclusion' && !selectedIds.has(c.id)) local.players.world.recordedPoints = local.players.world.recordedPoints.filter((p) => p.id !== c.id);
      if (c.source === 'hold') {
        const sit = local.situations.find((s) => s.id === c.situationId);
        if (selectedIds.has(c.id)) {
          if (sit) sit.holdMarker = 'paid';
          local.players.world.recordedPoints.push({ id: c.id, source: 'hold', amount: 1, awarded: false, situationId: c.situationId });
          emit(local, events, 'HoldPaid', { situationId: c.situationId });
        }
      }
    }
    emit(local, events, 'SituationIncomeCapped', { offered: all.reduce((n, c) => n + c.amount, 0), selected: total, cap: decision.cap });
    emit(local, events, 'AftermathStepCompleted', { step: 5 });
    am.decision = null;
    advanceAftermath(ctx, local, events);
    return commitEvents(local, events);
  }
  if (choice.kind === 'sacrifice') {
    if (decision.kind !== 'sacrifice') return fail(state, 'ILLEGAL_COMMAND', 'Not a sacrifice decision.');
    if (choice.situationIds.length !== decision.count) return fail(state, 'ILLEGAL_COMMAND', `Choose exactly ${decision.count} Situations.`);
    const uniq = new Set(choice.situationIds);
    if (uniq.size !== choice.situationIds.length) return fail(state, 'ILLEGAL_COMMAND', 'Choose distinct Situations.');
    for (const id of choice.situationIds) {
      const sit = local.situations.find((s) => s.id === id && s.live);
      if (!sit) return fail(state, 'ILLEGAL_TARGET', 'Choose live Situations.');
      am.sacrificed.push(sit.id);
      departSituation(ctx, local, sit, 'sacrificed', events);
    }
    emit(local, events, 'SituationsSacrificed', { situationIds: am.sacrificed });
    emit(local, events, 'AftermathStepCompleted', { step: 6 });
    am.decision = null;
    advanceAftermath(ctx, local, events);
    return commitEvents(local, events);
  }
  return fail(state, 'ILLEGAL_COMMAND', 'Unknown Aftermath choice.');
}

function departSituation(ctx: EngineContext, state: GameState, sit: SituationState, reason: 'secured' | 'salvaged' | 'worldConcluded' | 'sacrificed', events: GameEvent[]): void {
  sit.live = false; sit.departedReason = reason;
  const def = ctx.data.getSituation(sit.definitionId);
  // Attachments follow a surviving host out of the zone; only attachments on the
  // Situation (or on hosts that cease/destroy) are discarded. Secure discards
  // attachments on assigned World creatures; visiting-party attachments survive.
  const hosts = new Map<string, PermanentRef>();
  for (const piece of [...sit.zone.support, ...(sit.zone.powerSlot ? [sit.zone.powerSlot] : [])]) {
    if (piece.kind === 'power' || piece.kind === 'specialist') hosts.set(piece.id, piece);
  }
  for (const id of state.night?.party ?? []) {
    const person = state.players.troupe.creatures.find((c) => c.id === id);
    if (person) hosts.set(person.id, person);
  }
  const assigned = new Set([...sit.zone.support, ...(sit.zone.powerSlot ? [sit.zone.powerSlot] : [])].map((p) => p.id));
  for (const att of sit.attached) {
    const host = att.hostId ? hosts.get(att.hostId) : undefined;
    const discard = !host || att.hostId === sit.id || (reason === 'secured' && att.hostId !== undefined && assigned.has(att.hostId));
    if (discard) {
      if (!att.isToken) state.players[att.owner].discard.push(att.definitionId);
      emit(state, events, 'AttachmentDiscarded', { attachmentId: att.id, reason: 'situationDeparted' });
    } else {
      host.attachmentsHeld = [...(host.attachmentsHeld ?? []), att];
      emit(state, events, 'AttachmentFollowedHost', { attachmentId: att.id, hostId: host.id });
    }
  }
  for (const piece of [...sit.zone.support, ...(sit.zone.powerSlot ? [sit.zone.powerSlot] : []), ...(sit.zone.holding ? [sit.zone.holding] : [])]) {
    if (piece.kind === 'power' || piece.kind === 'specialist') {
      if (piece.face === 'down') {
        piece.face = 'up';
        emit(state, events, piece.kind === 'power' ? 'PowerRevealed' : 'SpecialistRevealed', { permanentId: piece.id, definitionId: piece.definitionId });
      }
      piece.assignedTo = undefined;
      state.reserve.push(piece);
      emit(state, events, 'PermanentMovedToReserve', { pieceId: piece.id, definitionId: piece.definitionId });
    } else if (piece.kind === 'grog') {
      emit(state, events, 'TokenCeased', { pieceId: piece.id, definitionId: piece.definitionId });
    } else if (piece.kind === 'holding') {
      if (reason === 'secured' && piece.controller === 'world') {
        // Secure destroys World holdings outright.
        if (!piece.isToken) state.players[piece.owner].discard.push(piece.definitionId);
        emit(state, events, 'HoldingDestroyed', { holdingId: piece.id, definitionId: piece.definitionId, reason: 'secured' });
      } else if (piece.role === 'permanent' || piece.role === 'reward') {
        piece.assignedTo = undefined; state.reserve.push(piece);
        emit(state, events, 'PermanentMovedToReserve', { pieceId: piece.id, definitionId: piece.definitionId });
      } else {
        emit(state, events, 'TokenCeased', { pieceId: piece.id, definitionId: piece.definitionId });
      }
    }
  }
  sit.zone = { powerSlot: null, support: [], holding: null };
  sit.attached = [];
  for (const seat of ['troupe','world'] as Seat[]) for (const p of state.players[seat].preparedPlans) if (p.situationId === sit.id) { p.mode = 'unbound'; p.situationId = null; delete p.preparedAt; }
  state.players.troupe.resources.intelBySituation[sit.id] = 0;
  const wasRecoveryDue = state.recoveryDue;
  state.recoveryDue = true;
  state.resolvedPile.push({ situationId: sit.id, definitionId: def.id, reason });
  emit(state, events, 'SituationDeparted', { situationId: sit.id, reason });
  if (!wasRecoveryDue) emit(state, events, 'RecoveryDue', {});
}

function placeHoldingReward(ctx: EngineContext, state: GameState, definitionId: string, controller: Seat, events: GameEvent[]): void {
  const def = cardOf(ctx, definitionId);
  if (!def) { emit(state, events, 'RewardLost', { definitionId, reason: 'unknown' }); return; }
  const ref: PermanentRef = { kind: 'holding', id: `hold-${++state.tokenCounter}`, definitionId: def.id, rulesName: def.rulesName, controller, owner: controller, face: 'up', isToken: true, role: 'reward' };
  if (controller === 'troupe') {
    if (state.covenant.holdings.length >= 4) { emit(state, events, 'RewardLost', { definitionId, reason: 'covenantFull' }); return; }
    state.covenant.holdings.push(ref);
    emit(state, events, 'RewardHoldingGained', { definitionId, controller, destination: 'covenant' });
    return;
  }
  const zone = state.situations.find((s) => s.live && !s.zone.holding);
  if (zone) { ref.assignedTo = zone.id; zone.zone.holding = ref; emit(state, events, 'RewardHoldingGained', { definitionId, controller, destination: 'zone', situationId: zone.id }); }
  else { state.reserve.push(ref); emit(state, events, 'RewardHoldingGained', { definitionId, controller, destination: 'reserve' }); }
}

function rewardId(reward: unknown): string {
  if (typeof reward === 'string') return reward;
  const anyReward = reward as any;
  return String(anyReward?.holdingId ?? anyReward?.definitionId ?? anyReward?.holdingName ?? '');
}

function settleRewards(ctx: EngineContext, state: GameState, events: GameEvent[], am: NonNullable<GameState['aftermath']>): boolean {
  while (am.pendingTroupeRewards.length) {
    if (state.covenant.holdings.length >= 4) {
      am.decision = { kind: 'troupeReward', rewardDefinitionId: am.pendingTroupeRewards[0]!, holdingIds: state.covenant.holdings.map((h) => h.id) };
      am.phase = 30;
      emit(state, events, 'AftermathDecisionOpened', { kind: 'troupeReward', rewardDefinitionId: am.pendingTroupeRewards[0] });
      return false;
    }
    const reward = am.pendingTroupeRewards.shift()!;
    placeHoldingReward(ctx, state, reward, 'troupe', events);
  }
  if (am.pendingWorldRewards.length) {
    am.decision = { kind: 'worldRewards', rewards: [...am.pendingWorldRewards], situations: liveSituations(state).map((s) => s.id) };
    am.phase = 31;
    emit(state, events, 'AftermathDecisionOpened', { kind: 'worldRewards', rewards: [...am.pendingWorldRewards] });
    return false;
  }
  emit(state, events, 'AftermathStepCompleted', { step: 3 });
  am.phase = 4;
  return true;
}

function capCandidates(ctx: EngineContext, state: GameState, am: NonNullable<GameState['aftermath']>): { id: string; amount: number; source: 'conclusion' | 'hold'; situationId: string }[] {
  const candidates: { id: string; amount: number; source: 'conclusion' | 'hold'; situationId: string }[] = [];
  for (const pt of state.players.world.recordedPoints.filter((p) => p.source === 'worldConclusion' && !p.awarded)) {
    candidates.push({ id: pt.id, amount: pt.amount, source: 'conclusion', situationId: pt.situationId ?? '' });
  }
  for (const id of am.provisionalHoldSituationIds) candidates.push({ id: `pt-hold-${id}`, amount: 1, source: 'hold', situationId: id });
  return candidates;
}

function maxSubsetSum(candidates: { amount: number }[], cap: number): number {
  let best = 0;
  for (let mask = 0; mask < 1 << candidates.length; mask++) {
    let sum = 0;
    for (let i = 0; i < candidates.length; i++) if (mask & (1 << i)) sum += candidates[i]!.amount;
    if (sum <= cap && sum > best) best = sum;
  }
  return best;
}

function applyCapSelection(state: GameState, events: GameEvent[], am: NonNullable<GameState['aftermath']>, candidates: { id: string; amount: number; source: 'conclusion' | 'hold'; situationId: string }[], selectedIds: Set<string>): void {
  for (const c of candidates) {
    if (c.source === 'conclusion' && !selectedIds.has(c.id)) {
      state.players.world.recordedPoints = state.players.world.recordedPoints.filter((p) => p.id !== c.id);
    }
    if (c.source === 'hold') {
      const sit = state.situations.find((s) => s.id === c.situationId);
      if (selectedIds.has(c.id)) {
        if (sit) sit.holdMarker = 'paid';
        state.players.world.recordedPoints.push({ id: c.id, source: 'hold', amount: 1, awarded: false, situationId: c.situationId });
        emit(state, events, 'HoldPaid', { situationId: c.situationId });
      }
    }
  }
  const total = candidates.filter((c) => selectedIds.has(c.id)).reduce((n, c) => n + c.amount, 0);
  emit(state, events, 'SituationIncomeCapped', { offered: candidates.reduce((n, c) => n + c.amount, 0), selected: total, cap: 4 });
  emit(state, events, 'AftermathStepCompleted', { step: 5 });
}

export function advanceAftermath(ctx: EngineContext, state: GameState, events: GameEvent[]): void {
  const am = state.aftermath;
  if (!am) return;
  let guard = 0;
  while (guard++ < 12) {
    if (am.decision) return;
    if (am.phase === 1) { am.phase = 2; am.step = 2; continue; }
    if (am.phase === 2) {
      const due = dueSituations(ctx, state);
      const target = state.night ? due.find((s) => s.id === state.night!.targetSituationId) : undefined;
      void target;
      const excluded = am.targetOutcome === 'secured' || am.targetOutcome === 'salvaged' ? new Set([state.night?.targetSituationId]) : new Set<string>();
      am.capturedWorldConcluded = due.filter((s) => !excluded.has(s.id)).sort((a, b) => a.creationOrder - b.creationOrder).map((s) => s.id);
      emit(state, events, 'CaptureRecorded', { targetOutcome: am.targetOutcome, worldConcluded: am.capturedWorldConcluded });
      emit(state, events, 'AftermathStepCompleted', { step: 2 });
      am.step = 3; am.phase = 3;
      continue;
    }
    if (am.phase === 3) {
      const due = dueSituations(ctx, state);
      const target = state.night ? state.situations.find((s) => s.id === state.night!.targetSituationId) : undefined;
      if (am.targetOutcome === 'secured' && target && target.live) {
        const def = ctx.data.getSituation(target.definitionId);
        if (def.securedAward > 0) {
          state.players.troupe.recordedPoints.push({ id: `pt-sec-${state.meta.cycle}`, source: 'securedAward', amount: def.securedAward, awarded: false, situationId: target.id });
          emit(state, events, 'PointRecorded', { seat: 'troupe', source: 'securedAward', amount: def.securedAward, situationId: target.id });
        }
        if (target.seals.length > 0) {
          state.players.troupe.recordedPoints.push({ id: `pt-seal-${state.meta.cycle}`, source: 'seals', amount: target.seals.length, awarded: false, situationId: target.id });
          emit(state, events, 'PointRecorded', { seat: 'troupe', source: 'seals', amount: target.seals.length, situationId: target.id });
        }
        if (def.securedReward) am.pendingTroupeRewards.push(rewardId(def.securedReward));
        departSituation(ctx, state, target, 'secured', events);
      } else if (am.targetOutcome === 'salvaged' && target && target.live) {
        departSituation(ctx, state, target, 'salvaged', events);
      }
      for (const id of am.capturedWorldConcluded) {
        const sit = state.situations.find((s) => s.id === id);
        if (!sit || !sit.live) continue;
        const def = ctx.data.getSituation(sit.definitionId);
        const amount = Math.max(0, def.worldAward - (sit.holdMarker === 'paid' ? 1 : 0));
        if (amount > 0) {
          state.players.world.recordedPoints.push({ id: `pt-wc-${id}`, source: 'worldConclusion', amount, awarded: false, situationId: id });
          emit(state, events, 'PointRecorded', { seat: 'world', source: 'worldConclusion', amount, situationId: id });
        }
        if (def.worldConcludedReward) am.pendingWorldRewards.push(rewardId(def.worldConcludedReward));
        departSituation(ctx, state, sit, 'worldConcluded', events);
      }
      am.phase = 30;
      continue;
    }
    if (am.phase === 30) {
      if (!settleRewards(ctx, state, events, am)) return;
      continue;
    }
    if (am.phase === 31) {
      // Handler places rewards; settle then step 3 completion.
      am.pendingWorldRewards = [];
      emit(state, events, 'AftermathStepCompleted', { step: 3 });
      am.phase = 4;
      continue;
    }
    if (am.phase === 4) {
      am.step = 4;
      for (const sit of liveSituations(state).sort((a, b) => a.creationOrder - b.creationOrder)) {
        const def = ctx.data.getSituation(sit.definitionId);
        const holdPos = POS[def.holdPosition ?? 'none'] ?? null;
        if (holdPos !== null && sit.position >= holdPos && sit.holdMarker === 'unused') {
          am.provisionalHoldSituationIds.push(sit.id);
          emit(state, events, 'HoldRecorded', { situationId: sit.id, provisional: true, amount: 1 });
        }
      }
      applyAftermathStep4Panels(ctx, state, events);
      emit(state, events, 'AftermathStepCompleted', { step: 4 });
      am.phase = 5;
      continue;
    }
    if (am.phase === 5) {
      am.step = 5;
      const candidates = capCandidates(ctx, state, am);
      const total = candidates.reduce((n, c) => n + c.amount, 0);
      if (total > 4) {
        am.decision = { kind: 'cap', candidates, cap: 4 };
        am.phase = 51;
        emit(state, events, 'AftermathDecisionOpened', { kind: 'cap', candidates, cap: 4 });
        return;
      }
      applyCapSelection(state, events, am, candidates, new Set(candidates.map((c) => c.id)));
      am.phase = 6;
      continue;
    }
    if (am.phase === 51) {
      am.phase = 6;
      continue;
    }
    if (am.phase === 6) {
      am.step = 6;
      const live = liveSituations(state).sort((a, b) => a.creationOrder - b.creationOrder);
      if (live.length > 5) {
        am.decision = { kind: 'sacrifice', count: live.length - 5, situations: live.map((s) => s.id) };
        am.phase = 61;
        emit(state, events, 'AftermathDecisionOpened', { kind: 'sacrifice', count: live.length - 5, situations: live.map((s) => s.id) });
        return;
      }
      emit(state, events, 'AftermathStepCompleted', { step: 6 });
      am.phase = 7;
      continue;
    }
    if (am.phase === 61) {
      am.phase = 7;
      continue;
    }
    if (am.phase === 7) {
      am.step = 7;
      for (const seat of ['troupe', 'world'] as Seat[]) {
        const player = state.players[seat];
        const awardable = player.recordedPoints.filter((p) => !p.awarded && p.amount > 0);
        const gained = awardable.reduce((n, p) => n + p.amount, 0);
        player.score += gained;
        for (const p of awardable) p.awarded = true;
        player.recordedPoints = player.recordedPoints.filter((p) => !p.awarded);
        emit(state, events, 'PointsAwarded', { seat, gained, score: player.score });
      }
      const troupeScore = state.players.troupe.score;
      const worldScore = state.players.world.score;
      const reached = troupeScore >= 10 || worldScore >= 10 || state.meta.cycle === 10;
      if (reached) {
        const winner = troupeScore > worldScore ? 'troupe' : worldScore > troupeScore ? 'world' : 'draw';
        state.meta.status = 'ended';
        state.phase = { kind: 'ended', result: { winner, reason: troupeScore >= 10 || worldScore >= 10 ? 'score' : 'cycles', troupeScore, worldScore } };
        emit(state, events, 'GameEnded', { winner, troupeScore, worldScore });
        return;
      }
      emit(state, events, 'AftermathStepCompleted', { step: 7 });
      am.phase = 8;
      continue;
    }
    if (am.phase === 8) {
      am.step = 8;
      for (const p of [...state.players.troupe.creatures, ...state.players.world.creatures]) if (p.fatigue === 'old') p.fatigue = null;
      state.night = null; state.aftermath = null;
      emit(state, events, 'AftermathStepCompleted', { step: 8 });
      emit(state, events, 'CycleClosed', { cycle: state.meta.cycle, nextCycle: state.meta.cycle + 1 });
      state.meta.cycle += 1;
      startDawn(ctx, state, events);
      return;
    }
    return;
  }
}

// ------------------------------------------------------------------ CONCESSION

export function handleConcede(state: GameState, actor: Seat): ReduceResult {
  if (state.meta.status === 'ended') return fail(state, 'ILLEGAL_COMMAND', 'The game has ended.');
  if (state.meta.status === 'setup') return fail(state, 'WRONG_PHASE', 'Cannot concede before the game starts.');
  const local = clone(state); const events: GameEvent[] = [];
  const winner = actor === 'troupe' ? 'world' : 'troupe';
  local.meta.status = 'ended';
  local.phase = { kind: 'ended', result: { winner, reason: 'concession', troupeScore: local.players.troupe.score, worldScore: local.players.world.score } };
  emit(local, events, 'MatchConceded', { seat: actor });
  emit(local, events, 'GameEnded', { winner, reason: 'concession' });
  return commitEvents(local, events);
}

