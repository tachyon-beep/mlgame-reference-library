import type {
  AttemptSource, AttemptState, Clause, Command, EngineContext, GameEvent, GameState,
  PermanentRef, ReduceResult, Seat, SituationState,
} from './types.ts';
import { enterAftermath } from './phases.ts';
import { runCompulsoryChain } from './compulsory.ts';
import { applyReveal, cleanupAttachments, resolveArrivals, revealTargetAt } from './phases.ts';
import { globalPanelState, panelBarredTools, situationKeywords } from './panelEffects.ts';
import { HAND_PLAY_SURCHARGE, price } from './price.ts';

/** A Troupe Reply from hand pays its printed price under the live global Plan modifiers (no surcharge). */
function troupeHandReplyPrice(ctx: EngineContext, state: GameState, card: { cost?: unknown } | undefined): number {
  const panels = globalPanelState(ctx, state);
  return price(Number(card?.cost ?? 0), { cheap: [panels.planCheap], costly: [panels.planCostly] });
}
import { findPreparedPlan, revealEventType, takeFromHandPublicly } from './cards.ts';
import { nightActionWindowMatches, windowProblem, type WindowEnv } from './windows.ts';

const POS: Record<string, number> = { I: 1, II: 2, III: 3, IV: 4, V: 5 };
const clone = <T>(v: T): T => structuredClone(v);

function emit(state: GameState, events: GameEvent[], type: string, payload: Record<string, unknown> = {}, visibility: GameEvent['visibility'] = 'public'): void {
  events.push({ type, payload: structuredClone(payload), visibility, seq: state.log.seq + events.length });
}
function commit(state: GameState, events: GameEvent[]): ReduceResult {
  state.log.seq += events.length; state.log.events.push(...events);
  return { ok: true, state, events };
}
function fail(state: GameState, code: 'ILLEGAL_COMMAND'|'WRONG_PHASE'|'NOT_YOUR_TURN'|'ILLEGAL_TARGET', message: string): ReduceResult {
  return { ok: false, error: { code, message }, state, events: [] };
}
function cardOf(ctx: EngineContext, id: string) { return ctx.data.findCard((c) => c.id === id); }

function isEthereal(ctx: EngineContext, piece: PermanentRef): boolean {
  const card = cardOf(ctx, piece.definitionId);
  const keywords = [...(card?.keywords ?? []), ...(card?.grogProfile?.keywords ?? [])];
  return keywords.includes('Ethereal');
}
function markEtherealConsumed(ctx: EngineContext, state: GameState, events: GameEvent[], piece: PermanentRef | undefined): void {
  if (!piece || !isEthereal(ctx, piece) || piece.etherealConsumed) return;
  piece.etherealConsumed = true;
  emit(state, events, 'EtherealPieceConsumed', { permanentId: piece.id, definitionId: piece.definitionId });
}
/** Manual ch. 9: a face-down World creature is revealed before it activates (before any payment). */
function revealBeforeActivation(state: GameState, events: GameEvent[], piece: PermanentRef): void {
  if (piece.face !== 'down') return;
  piece.face = 'up';
  emit(state, events, revealEventType(piece.kind), { permanentId: piece.id, definitionId: piece.definitionId, rulesName: piece.rulesName, reason: 'activated' });
}
function attachmentsOn(state: GameState, hostId: string): string[] {
  return state.situations.flatMap((s) => s.attached).filter((a) => a.hostId === hostId).map((a) => a.rulesName);
}
function zoneAttachmentNames(state: GameState, situationId: string): string[] {
  return state.situations.find((s) => s.id === situationId)?.attached.map((a) => a.rulesName) ?? [];
}
function committed(state: GameState): PermanentRef[] {
  if (!state.night) return [];
  return state.night.party.map((id) => state.players.troupe.creatures.find((c) => c.id === id)).filter((c): c is PermanentRef => Boolean(c));
}
function activeSituation(ctx: EngineContext, state: GameState): SituationState | undefined {
  return state.night ? state.situations.find((s) => s.id === state.night!.targetSituationId && s.live) : undefined;
}
function findTarget(state: GameState, id: string): PermanentRef | undefined {
  for (const s of state.situations) {
    if (s.zone.powerSlot?.id === id) return s.zone.powerSlot;
    const r = s.zone.support.find((x) => x.id === id);
    if (r) return r;
  }
  return state.reserve.find((r) => r.id === id);
}

function mergeClauses(clauses: Clause[]): Clause[] {
  const merged: Clause[] = [];
  for (const clause of clauses) {
    const existing = merged.find((c) => c.capability === clause.capability);
    if (existing) existing.level = Math.min(3, existing.level + Math.max(0, clause.level));
    else merged.push({ capability: clause.capability, level: Math.min(3, Math.max(1, clause.level)) });
  }
  return merged;
}

function addClause(clauses: Clause[], add: Clause): void {
  const existing = clauses.find((c) => c.capability === add.capability);
  if (existing) existing.level = Math.min(3, existing.level + Math.max(0, add.level));
  else clauses.push({ capability: add.capability, level: Math.min(3, Math.max(1, add.level)) });
}

function raiseClause(clauses: Clause[], capability: string, amount: number): void {
  const existing = clauses.find((c) => c.capability === capability);
  if (existing) existing.level = Math.max(1, Math.min(3, existing.level + amount));
}

function anchorClauses(ctx: EngineContext, state: GameState, attempt: AttemptState): Clause[] {
  if (attempt.kind === 'anchor' && attempt.anchorTargetId) {
    const target = findTarget(state, attempt.anchorTargetId);
    if (target?.kind === 'grog' && attempt.anchorPair) {
      return [{ capability: attempt.anchorPair.a, level: 1 }, { capability: attempt.anchorPair.b, level: 1 }];
    }
    return ((target ? cardOf(ctx, target.definitionId)?.anchor : undefined) as Clause[] | undefined)?.map((c) => ({ ...c })) ?? [];
  }
  const sit = state.situations.find((s) => s.id === attempt.situationId);
  if (!sit) return [];
  const panel = ctx.data.getSituation(sit.definitionId).positions[sit.position - 1];
  return panel ? panel.routes[attempt.stage][attempt.routeId ?? 'A'].capabilities.map((c) => ({ ...c })) : [];
}

function currentRequirements(ctx: EngineContext, state: GameState, attempt: AttemptState): Clause[] {
  const clauses = mergeClauses(anchorClauses(ctx, state, attempt));
  const iv = attempt.intervention;
  if (iv && !iv.cancelled) {
    for (const add of iv.addClauses) addClause(clauses, add);
    if (iv.raise) raiseClause(clauses, iv.raise.capability, iv.raise.amount);
    if (iv.addAndReduce) {
      addClause(clauses, iv.addAndReduce.add);
      const reduced = clauses.find((c) => c.capability === iv.addAndReduce!.reduce.capability);
      if (reduced) reduced.level = Math.max(iv.addAndReduce.reduce.min, reduced.level - iv.addAndReduce.reduce.amount);
    }
    if (iv.replace) {
      const existing = clauses.find((c) => c.capability === iv.namedCapability);
      if (existing) {
        existing.capability = iv.namedCapability2 ?? existing.capability;
        existing.level = Math.min(3, Math.max(1, iv.replace.newLevel));
      }
    }
    if (iv.exchangeLevels) {
      const first = clauses.find((c) => c.capability === iv.namedCapability);
      const second = clauses.find((c) => c.capability === iv.namedCapability2);
      if (first && second) { const level = first.level; first.level = second.level; second.level = level; }
    }
    for (const e of chosenOptionEffects(iv)) {
      const mod = requirementEffect(e, iv.namedCapability, iv.potent);
      if (mod) raiseClause(clauses, mod.capability, mod.amount);
    }
  }
  return clauses;
}

type Intervention = NonNullable<AttemptState['intervention']>;
/** The printed effects of the forced option the Troupe chose (step 2b). */
function chosenOptionEffects(iv: Intervention): Record<string, any>[] {
  if (!iv.chosenOption) return [];
  const idx = (iv.forcedOptions ?? []).indexOf(iv.chosenOption);
  const option = iv.forcedEffects?.[idx] as Record<string, any> | undefined;
  if (!option) return [];
  return Array.isArray(option.effects) ? option.effects : [option];
}
/** Normalise a forced-option requirement change. The data uses both `{op|type: modifyRequirement,
 * operation, capability, amount}` and `{op: modifyRequirement, clause, raise}`; a named clause
 * falls back to the clause the World named at invocation. Returns a signed level change. */
function requirementEffect(e: Record<string, any>, named?: string, potent?: number): { capability: string; amount: number } | null {
  if ((e.op ?? e.type) !== 'modifyRequirement') return null;
  const capability = String(e.capability ?? e.clause ?? named ?? '');
  if (!capability) return null;
  const operation = e.operation ?? (e.raise != null ? 'raise' : e.reduce != null ? 'reduce' : 'raise');
  const amount = Math.abs(Number(e.amount ?? e.raise ?? e.reduce ?? 1));
  if (operation === 'raise') return { capability, amount: amount === 1 && potent && potent > 1 ? potent : amount };
  if (operation === 'reduce') return { capability, amount: -amount };
  return null;
}

interface ParsedEffect {
  addClauses: Clause[];
  raise?: { capability: string; amount: number };
  raiseChoices?: string[];
  addAndReduce?: { add: Clause; reduce: { capability: string; amount: number; min: number } };
  replace?: { newLevel: number; requireLevel1: boolean; newCapabilityAbsent: boolean };
  exchangeLevels?: boolean;
  prevented: boolean;
  negates: boolean;
  counterMagic: boolean;
  stun: boolean;
  cancel: boolean;
  satisfy: boolean;
  suppress?: { scope: 'person' | 'carriedToolOrGrog'; capability?: string; requiresRouteCapability?: boolean };
  restrictAssistant?: { capability?: string };
  contain?: { amount: number };
  suppliesAdjust?: { side: Seat; amount: number; cap?: number };
  forcedOptions: string[];
  forcedEffects: Record<string, unknown>[];
  forcedOptionMap: Record<string, Record<string, unknown>[]>;
  requiresRaiseChoice?: boolean;
}

export function effectFromCard(ctx: EngineContext, cardId: string): ParsedEffect {
  const card = cardOf(ctx, cardId);
  const addClauses: Clause[] = [];
  let raise: ParsedEffect['raise'];
  let raiseChoices: string[] | undefined;
  let addAndReduce: ParsedEffect['addAndReduce'];
  let replace: ParsedEffect['replace'];
  let exchangeLevels = false;
  let requiresRaiseChoice = false;
  const CAPS6 = ['lockwork','stealth','influence','force','lore','magic'];
  const choiceCaps = (raw: string) => raw.replace(/^choice/, '').replace(/Or/g, ',').split(',').map((x) => x.toLowerCase()).filter((x) => CAPS6.includes(x));
  let prevented = false, negates = false, counterMagic = false, stun = false, cancel = false, satisfy = false;
  let suppress: ParsedEffect['suppress'];
  let restrictAssistant: ParsedEffect['restrictAssistant'];
  let contain: ParsedEffect['contain'];
  let suppliesAdjust: ParsedEffect['suppliesAdjust'];
  const forcedOptions: string[] = [];
  const forcedEffects: Record<string, unknown>[] = [];
  const forcedOptionMap: Record<string, Record<string, unknown>[]> = {};
  const prims = (card?.behaviour?.primitives ?? []) as any[];
  const typed = new Set(prims.map((p) => String((p as any).type)));
  const hasTypedRequirement = typed.has('modifyRequirement');
  const hasTypedPrevent = typed.has('preventAttempt');
  const hasTypedNegate = typed.has('negateAttempt');
  const hasTypedCounterMagic = typed.has('counterMagic');
  const hasTypedForcedChoice = typed.has('forcedChoice');
  // A typed effect primitive (anything beyond the descriptive intervention/drive/anchor/price
  // entries) makes the data authoritative: the prose then only restates it, and parsing it again
  // would add phantom effects (e.g. The River Keeps Its Price's "raise a named Force clause"
  // becoming an unconditional raise on top of its forced choice).
  const DESCRIPTIVE = new Set(['powerIntervention', 'specialistIntervention', 'drive', 'anchor', 'priceModifier', 'recruitPriceModifier']);
  const hasTypedEffect = prims.some((p) => !DESCRIPTIVE.has(String(p.type)));
  for (const p of prims) {
    const type = String(p.type);
    if (type === 'modifyRequirement') {
      if (p.operation === 'raise') {
        const cap = String(p.capability ?? '');
        if (cap.startsWith('choice')) { requiresRaiseChoice = true; raiseChoices = choiceCaps(cap); }
        else if (cap) raise = { capability: cap, amount: Number(p.amount ?? 1) };
        else requiresRaiseChoice = true;
      } else if (p.operation === 'add') {
        if (p.capability) addClauses.push({ capability: String(p.capability), level: Number(p.level ?? 1) });
      } else if (p.operation === 'addAndReduce') {
        addAndReduce = {
          add: { capability: String(p.add?.capability ?? 'influence'), level: Number(p.add?.level ?? 1) },
          reduce: { capability: String(p.reduce?.capability ?? 'force'), amount: Number(p.reduce?.amount ?? 1), min: Number(p.reduce?.min ?? 1) },
        };
      } else if (p.operation === 'replace') {
        replace = { newLevel: Number(p.newLevel ?? 2), requireLevel1: Boolean(p.replaceLevel1Clause), newCapabilityAbsent: Boolean(p.withAbsentCapability) };
      } else if (p.operation === 'exchangeLevels') {
        exchangeLevels = true;
      } else if (p.capability) addClauses.push({ capability: String(p.capability), level: Number(p.level ?? 1) });
    }
    if (type === 'forcedChoice') {
      for (const o of (p.options ?? []) as any[]) {
        const optionCap = o.capability ?? o.clause;
        const name = String(o.name ?? (o.op === 'adjustSupplies' ? (o.side === 'world' ? 'world-supply' : 'lose-supply') : (optionCap ? `raise-${optionCap}` : 'raise-requirement')));
        forcedOptions.push(name);
        forcedOptionMap[name] = Array.isArray(o.effects) ? o.effects : [o];
        forcedEffects.push(o);
      }
    }
    if (type === 'stun') stun = true;
    if (type === 'cancelIntervention') cancel = true;
    if (type === 'satisfyClause') satisfy = true;
    if (type === 'counterMagic') counterMagic = true;
    if (type === 'preventAttempt') prevented = true;
    if (type === 'negateAttempt') negates = true;
    if (type === 'suppressContribution') suppress = { scope: (p.scope === 'carriedToolOrGrog' || p.scope === 'toolOrGrog' || p.target === 'source') ? 'carriedToolOrGrog' : 'person', ...(p.capability ? { capability: String(p.capability) } : {}), ...(p.requiresRouteCapability ? { requiresRouteCapability: true } : {}) };
    if (type === 'restrictRole') restrictAssistant = { ...(p.capability ? { capability: String(p.capability) } : {}) };
    if (type === 'containStrain') contain = { amount: Math.abs(Number(p.amount ?? 2)) };
    if (type === 'adjustSupplies') suppliesAdjust = { side: (p.side ?? 'troupe') as Seat, amount: Number(p.amount ?? 0), ...(p.cap ? { cap: Number(p.cap) } : {}) };
    // Text fallbacks only for prose-only definitions. When a typed primitive
    // exists, the typed branch above is authoritative and the prose would
    // otherwise apply the same effect twice.
    const text = hasTypedEffect ? '' : String(p.intervention ?? p.effect ?? '').toLowerCase();
    if (!hasTypedRequirement) {
      for (const cap of CAPS6) {
        const m = text.match(new RegExp(`add ${cap} (\\d)`));
        if (m) addClauses.push({ capability: cap, level: Number(m[1]) });
      }
      if (/raise/.test(text) && !raise && !requiresRaiseChoice) {
        const found = CAPS6.filter((cap) => new RegExp(`\\b${cap}\\b`).test(text));
        if (found.length === 1) raise = { capability: found[0]!, amount: 1 };
        else if (found.length > 1) { requiresRaiseChoice = true; raiseChoices = found; }
      }
    }
    if (!hasTypedPrevent && text.includes('prevent')) prevented = true;
    if (!hasTypedNegate && text.includes('negate')) negates = true;
    if (!hasTypedCounterMagic && (text.includes('counter-magic') || text.includes('counter magic'))) counterMagic = true;
    if (!hasTypedForcedChoice && text.includes('forced') && !forcedOptions.length) { forcedOptions.push('lose-supply','raise-force'); forcedOptionMap['lose-supply']=[{ op:'adjustSupplies', side:'troupe', amount:-1 }]; forcedOptionMap['raise-force']=[{ op:'modifyRequirement', operation:'raise', capability:'force', amount:1 }]; forcedEffects.push(forcedOptionMap['lose-supply'][0]!, forcedOptionMap['raise-force'][0]!); }
  }
  return { addClauses, ...(raise ? { raise } : {}), ...(raiseChoices ? { raiseChoices } : {}), ...(addAndReduce ? { addAndReduce } : {}), ...(replace ? { replace } : {}), ...(exchangeLevels ? { exchangeLevels } : {}), ...(requiresRaiseChoice ? { requiresRaiseChoice } : {}), prevented, negates, counterMagic, stun, cancel, satisfy, ...(suppress ? { suppress } : {}), ...(restrictAssistant ? { restrictAssistant } : {}), ...(contain ? { contain } : {}), ...(suppliesAdjust ? { suppliesAdjust } : {}), forcedOptions, forcedEffects, forcedOptionMap };
}

// keep external requirement helper accessible
export function requirementList(ctx: EngineContext, state: GameState, attempt: AttemptState): Clause[] {
  return currentRequirements(ctx, state, attempt);
}

/** Spend one beat; the public `phase.beatsLeft` always mirrors `night.beatsRemaining` (E2-05). */
function spendBeat(state: GameState, events: GameEvent[]): void {
  const night = state.night!;
  night.beatsRemaining -= 1;
  if (state.phase.kind === 'night') state.phase.beatsLeft = night.beatsRemaining;
  emit(state, events, 'BeatSpent', { beatsRemaining: night.beatsRemaining });
}

function startAttempt(ctx: EngineContext, state: GameState, events: GameEvent[], attempt: AttemptState): void {
  state.pending.attempt = attempt;
  state.activeSeat = 'troupe';
  state.phase = { kind: 'night', beatsLeft: state.night!.beatsRemaining, stage: attempt.stage };
  emit(state, events, 'AttemptDeclared', { kind: attempt.kind, stage: attempt.stage, routeId: attempt.routeId, leaderId: attempt.leaderId });
  emit(state, events, 'Step1bIntelOpened', {});
}

export function handleNightDeclaration(ctx: EngineContext, state: GameState, actor: Seat, action: Command & { type: 'NightAction' }): ReduceResult {
  if (state.phase.kind !== 'night' || !state.night) return fail(state, 'WRONG_PHASE', 'Not the Night phase.');
  if (actor !== 'troupe') return fail(state, 'NOT_YOUR_TURN', 'The Troupe acts in the Night.');
  if (state.pending.attempt) return fail(state, 'ILLEGAL_COMMAND', 'Finish the current attempt first.');
  if (state.pending.nightAction) return fail(state, 'ILLEGAL_COMMAND', 'Finish the current Night action first.');
  const local = clone(state); const events: GameEvent[] = [];
  const night = local.night!;
  const sit = activeSituation(ctx, local);
  if (!sit) return fail(state, 'ILLEGAL_TARGET', 'The committed Situation has departed.');
  const act = action.action;
  if (night.beatsRemaining <= 0) return fail(state, 'ILLEGAL_COMMAND', 'No beats remain.');
  if (act.kind === 'Withdraw') {
    const person = act.personId ? committed(local).find((c) => c.id === act.personId) : committed(local)[0];
    if (!person) return fail(state, 'ILLEGAL_TARGET', 'Choose a committed person.');
    person.fatigue = 'new';
    spendBeat(local, events); night.outcome = 'withdrawn';
    emit(local, events, 'FatigueGained', { creatureId: person.id });
    emit(local, events, 'EndeavourWithdrawn', { situationId: night.targetSituationId });
    emit(local, events, 'NightEnded', { outcome: 'withdrawn' });
    enterAftermath(ctx, local, events, false);
    return commit(local, events);
  }
  if (act.kind === 'Reconnoitre' || act.kind === 'Regroup') {
    let revealItemId: string | undefined;
    const person = local.players.troupe.creatures.find((c) => c.id === act.personId);
    if (!person) return fail(state, 'ILLEGAL_TARGET', 'Unknown person.');
    if (act.kind === 'Regroup' && !night.party.includes(person.id)) return fail(state, 'ILLEGAL_TARGET', 'Regroup targets a committed person.');
    if (act.kind === 'Reconnoitre') {
      if ((person.effort ?? 0) < 1) return fail(state, 'ILLEGAL_TARGET', 'No available effort.');
      if (person.stunned) return fail(state, 'ILLEGAL_TARGET', 'A Stunned person cannot spend effort.');
      if (act.mode === 'intel' && (local.players.troupe.resources.intelBySituation[sit.id] ?? 0) >= 2) return fail(state, 'ILLEGAL_COMMAND', 'Intel cap reached at that Situation.');
      if (act.mode === 'reveal') {
        const target = revealTargetAt(local, sit, act.itemId);
        if (!target) return fail(state, 'ILLEGAL_TARGET', 'No face-down item to reveal.');
        // Fix the declared item now (manual ch. 4: declare the target, mode and person).
        revealItemId = target.kind === 'piece' ? target.piece.id : (target.plan.instanceId ?? target.plan.cardId);
      }
    }
    spendBeat(local, events);
    local.pending.nightAction = { kind: act.kind === 'Regroup' ? 'regroup' : 'reconnoitre', personId: person.id, ...(act.kind === 'Reconnoitre' ? { mode: act.mode, ...(revealItemId ? { itemId: revealItemId } : {}) } : {}) };
    local.activeSeat = 'troupe';
    emit(local, events, act.kind === 'Regroup' ? 'RegroupDeclared' : 'ReconnoitreDeclared', { personId: person.id });
    emit(local, events, 'ReplyWindowOpened', { action: act.kind });
    return commit(local, events);
  }
  if (act.kind === 'Challenge') {
    const def = ctx.data.getSituation(sit.definitionId);
    const panel = def.positions[sit.position - 1];
    if (!panel) return fail(state, 'ILLEGAL_TARGET', 'No panel at that position.');
    const stage = night.stage;
    const seal = sit.seals.find((s) => s.stage === stage);
    const open = seal ? seal.route !== act.route : !panel.routes[stage][act.route].closed;
    if (!open) return fail(state, 'ILLEGAL_COMMAND', seal ? 'Route is sealed.' : 'Route is closed.');
    const leader = committed(local).find((c) => c.id === act.leaderId);
    if (!leader) return fail(state, 'ILLEGAL_TARGET', 'The leader must be a committed person.');
    if (leader.stunned) return fail(state, 'ILLEGAL_TARGET', 'A Stunned person cannot lead.');
    if ((leader.effort ?? 0) < 1) return fail(state, 'ILLEGAL_TARGET', 'The leader needs available effort.');
    leader.effort = (leader.effort ?? 0) - 1; // reserved then paid at allocation
    spendBeat(local, events);
    startAttempt(ctx, local, events, {
      id: `attempt-${local.tokenCounter++}`, kind: 'challenge', situationId: sit.id, stage, routeId: act.route,
      leaderId: leader.id, step: '1b', requirements: [],
    });
    return commit(local, events);
  }
  if (act.kind === 'WorkAnchor') {
    // The anchor target must be at the active Situation, not anywhere in play.
    const target = sit.zone.support.find((r) => r.id === act.targetId)
      ?? (sit.zone.powerSlot?.id === act.targetId ? sit.zone.powerSlot : undefined);
    if (!target || target.face !== 'up' || target.kind === 'holding') return fail(state, 'ILLEGAL_TARGET', 'Anchor target must be a face-up creature at the active Situation.');
    if (target.kind === 'power' && target.broken) return fail(state, 'ILLEGAL_TARGET', 'The power is already broken.');
    let anchorPair: { a: string; b: string } | undefined;
    if (target.kind === 'grog') {
      // Only a grog whose profile has an anchor (a World grog, manual ch. 11) uses the declared pair;
      // Troupe grogs have no anchor (C3-7).
      if (target.controller !== 'world') return fail(state, 'ILLEGAL_TARGET', 'That grog has no anchor.');
      const pair = act.grogPair;
      const caps = ['lockwork','stealth','influence','force','lore','magic'];
      if (!pair || pair.a === pair.b || !caps.includes(pair.a) || !caps.includes(pair.b)) return fail(state, 'ILLEGAL_TARGET', 'Declare two different capabilities at 1 for the grog anchor.');
      anchorPair = pair;
    } else if (!cardOf(ctx, target.definitionId)?.anchor) return fail(state, 'ILLEGAL_TARGET', 'That creature has no anchor.');
    const leader = committed(local).find((c) => c.id === act.leaderId);
    if (!leader || (leader.effort ?? 0) < 1) return fail(state, 'ILLEGAL_TARGET', 'Leader needs available effort.');
    if (leader.stunned) return fail(state, 'ILLEGAL_TARGET', 'A Stunned person cannot lead.');
    leader.effort = (leader.effort ?? 0) - 1;
    spendBeat(local, events);
    startAttempt(ctx, local, events, { id: `attempt-${local.tokenCounter++}`, kind: 'anchor', situationId: sit.id, stage: night.stage, anchorTargetId: target.id, ...(anchorPair ? { anchorPair } : {}), leaderId: leader.id, step: '1b', requirements: [] });
    return commit(local, events);
  }
  return fail(state, 'ILLEGAL_COMMAND', 'Unknown Night action.');
}

export function handleFinishStep1b(ctx: EngineContext, state: GameState, actor: Seat): ReduceResult {
  const attempt = state.pending.attempt;
  if (state.phase.kind !== 'night' || !attempt) return fail(state, 'WRONG_PHASE', 'No attempt.');
  if (attempt.step !== '1b') return fail(state, 'ILLEGAL_COMMAND', 'Not at step 1b.');
  if (actor !== 'troupe') return fail(state, 'NOT_YOUR_TURN', 'Troupe closes its Intel window.');
  const local = clone(state); const events: GameEvent[] = [];
  const a = local.pending.attempt!;
  a.step = 2;
  local.activeSeat = 'world';
  emit(local, events, 'InterventionWindowOpened', {});
  return commit(local, events);
}

export function handleDeclineIntervention(ctx: EngineContext, state: GameState, actor: Seat): ReduceResult {
  if (state.phase.kind !== 'night' || !state.pending.attempt) return fail(state, 'WRONG_PHASE', 'No attempt.');
  if (actor !== 'world') return fail(state, 'NOT_YOUR_TURN', 'World holds the intervention window.');
  const local = clone(state); const events: GameEvent[] = [];
  const a = local.pending.attempt!;
  if (a.step !== 2) return fail(state, 'ILLEGAL_COMMAND', 'Not at intervention step.');
  a.step = 3; local.activeSeat = 'troupe';
  emit(local, events, 'InterventionDeclined', {});
  emit(local, events, 'ReplyWindowOpened', {});
  return commit(local, events);
}

const CAPS = ['lockwork','stealth','influence','force','lore','magic'];

/** Facts the printed windows test (see windows.ts). */
function windowEnv(ctx: EngineContext, state: GameState, attempt: AttemptState, requirements: Clause[]): WindowEnv {
  const reqCaps = new Set(requirements.map((c) => c.capability));
  const night = state.night;
  const carriedUnusedMatching = (night?.carried ?? []).some((id) => {
    const tool = state.equipment.find((t) => t.id === id);
    if (tool) return !tool.used && toolCapabilities(ctx, tool).some((c) => c.level > 0 && reqCaps.has(c.capability));
    const grog = state.covenant.grogs.find((g) => g.id === id);
    return Boolean(grog && !grog.used && grogCapabilities(ctx, state, grog).some((c) => c.level > 0 && reqCaps.has(c.capability)));
  });
  const nonleaderCouldContribute = committed(state).some((c) => c.id !== attempt.leaderId && (c.effort ?? 0) >= 1 && !c.stunned
    && ((cardOf(ctx, c.definitionId)?.capabilities ?? []) as Clause[]).some((cap) => cap.level > 0 && reqCaps.has(cap.capability)));
  const iv = attempt.intervention && !attempt.intervention.cancelled ? attempt.intervention : undefined;
  let pendingAddsOrRaises = false;
  if (iv) {
    const before = mergeClauses(anchorClauses(ctx, state, attempt));
    pendingAddsOrRaises = currentRequirements(ctx, state, attempt).some((c) => c.level > (before.find((b) => b.capability === c.capability)?.level ?? 0));
  }
  const live = state.situations.filter((s) => s.live);
  return {
    attempt, requirements,
    troupeSupplies: state.players.troupe.resources.supplies,
    worldSupplies: state.players.world.resources.supplies,
    remoteStrainedPower: live.some((s) => s.id !== attempt.situationId && (s.zone.powerSlot?.strain ?? 0) > 0),
    otherSituationBelowFinal: live.some((s) => s.id !== attempt.situationId && s.position < (POS[ctx.data.getSituation(s.definitionId).finalPosition] ?? 4)),
    carriedUnusedMatching, nonleaderCouldContribute, pendingAddsOrRaises,
    interventionSurvives: Boolean(iv),
  };
}

/** Largest printed Cheap N among keywords such as "Cheap 1" or "Cheap (its own intervention) 1". */
function printedCheap(keywords: unknown[]): number {
  return Math.max(0, ...keywords.map((k) => Number(String(k).match(/^Cheap(?: \([^)]*\))? (\d)$/)?.[1] ?? 0)));
}

export function handleDeclareIntervention(ctx: EngineContext, state: GameState, actor: Seat, sourceKind: string, sourceId: string, payment?: 'safe' | 'overdrive', choices: Record<string, unknown> = {}): ReduceResult {
  if (state.phase.kind !== 'night' || !state.pending.attempt) return fail(state, 'WRONG_PHASE', 'No attempt.');
  if (actor !== 'world') return fail(state, 'NOT_YOUR_TURN', 'World holds the intervention window.');
  const local = clone(state); const events: GameEvent[] = [];
  const a = local.pending.attempt!;
  if (a.step !== 2) return fail(state, 'ILLEGAL_COMMAND', 'Not at intervention step.');
  const sit = local.situations.find((s) => s.id === a.situationId);
  if (!sit) return fail(state, 'ILLEGAL_TARGET', 'No active Situation.');
  const world = local.players.world;
  if (world.resources.responses < 1) return fail(state, 'ILLEGAL_COMMAND', 'No response available.');
  let source: PermanentRef | undefined;
  let cardId: string | undefined;
  /** Card whose printed keywords (Potent) apply to this intervention. */
  let keywordSource: { keywords: unknown[] } | undefined;
  let eff: ParsedEffect | undefined;
  let suppliesCost = 0;
  /** Largest applicable Cheap and Costly; neither kind stacks (manual ch. 12 "Payment order"). */
  let cheap = 0;
  let costly = 0;
  let strainGain = 0;
  let forcedOptions: string[] = [];
  let preparedHere = false;
  // An intervention reads the declared route (or anchor) before any modifier.
  const baseRequirements = attemptRequirementsStatic(ctx, sit, a);
  const env = windowEnv(ctx, local, a, baseRequirements);
  const closed = (id: string) => windowProblem(cardOf(ctx, id), env);
  const applyEffect = (id: string) => {
    cardId = id; eff = effectFromCard(ctx, id); forcedOptions = eff.forcedOptions;
    const card = cardOf(ctx, id);
    keywordSource = { keywords: [...(card?.keywords ?? []), ...(((card as any)?.grogProfile?.keywords ?? []) as string[])] };
  };
  const hasSupported = (e: ParsedEffect | undefined) => Boolean(e && (e.addClauses.length || e.raise || e.requiresRaiseChoice || e.addAndReduce || e.replace || e.exchangeLevels || e.forcedOptions.length || e.prevented || e.negates || e.counterMagic || e.stun || e.cancel || e.satisfy || e.suppress || e.restrictAssistant || e.contain || e.suppliesAdjust));

  if (sourceKind === 'power') {
    source = sit.zone.powerSlot?.id === sourceId ? sit.zone.powerSlot : undefined;
    if (!source || source.controller !== 'world' || source.broken || source.used) return fail(state, 'ILLEGAL_TARGET', 'Power is not legal.');
    applyEffect(source.definitionId);
    if (!hasSupported(eff)) return fail(state, 'ILLEGAL_COMMAND', 'This power has no supported effect in this build.');
    { const problem = closed(source.definitionId); if (problem) return fail(state, 'ILLEGAL_COMMAND', problem); }
    revealBeforeActivation(local, events, source);
    if (payment === 'overdrive') {
      if ((source.strain ?? 0) > 1) return fail(state, 'ILLEGAL_COMMAND', 'Overdrive needs Strain 0-1.');
      suppliesCost = 1; strainGain = 1;
    } else suppliesCost = 2;
    if (attachmentsOn(local, source.id).includes('Paid in Advance')) cheap = Math.max(cheap, 1);
    source.used = true;
    markEtherealConsumed(ctx, local, events, source);
    if (strainGain) { source.strain = ((source.strain ?? 0) + 1) as 0|1|2|3; emit(local, events, 'StrainChanged', { powerId: source.id, strain: source.strain }); }
  } else if (sourceKind === 'specialist') {
    source = sit.zone.support.find((r) => r.id === sourceId && r.kind === 'specialist');
    if (!source || source.controller !== 'world' || source.used) return fail(state, 'ILLEGAL_TARGET', 'Specialist is not legal.');
    applyEffect(source.definitionId);
    // Arcane alternate: the specialist may instead make its conditional alternate addition.
    const specCard = cardOf(ctx, source.definitionId);
    const alternate = ((specCard?.behaviour?.primitives ?? []) as any[]).find((p) => p.keywordAlternate?.requiresKeyword === 'Arcane');
    if (alternate && situationKeywords(ctx, sit).has('Arcane') && choices.alternate !== false) {
      eff!.addClauses = (alternate.keywordAlternate.add ?? []).map((c: any) => ({ capability: String(c.capability), level: Number(c.level ?? 1) }));
    }
    if (!hasSupported(eff)) return fail(state, 'ILLEGAL_COMMAND', 'This specialist has no supported effect in this build.');
    { const problem = closed(source.definitionId); if (problem) return fail(state, 'ILLEGAL_COMMAND', problem); }
    revealBeforeActivation(local, events, source);
    const paymentData = (specCard as any)?.payment ?? {};
    suppliesCost = Number(paymentData.supplies ?? 1);
    cheap = Math.max(cheap, Number(paymentData.cheapSupplies ?? 0), printedCheap(specCard?.keywords ?? []));
    if (attachmentsOn(local, source.id).includes('Paid in Advance')) cheap = Math.max(cheap, 1);
    source.used = true;
    markEtherealConsumed(ctx, local, events, source);
  } else if (sourceKind === 'worldGrog') {
    source = sit.zone.support.find((r) => r.id === sourceId && r.kind === 'grog');
    if (!source || source.used || source.controller !== 'world') return fail(state, 'ILLEGAL_TARGET', 'Grog is not legal.');
    // Manual ch. 11 "World grogs": raise one existing clause by 1 (more if Potent), to a maximum
    // of 3; it must change a requirement, cannot add a capability or affect an anchor.
    if (a.kind === 'anchor') return fail(state, 'ILLEGAL_COMMAND', 'A World grog intervention cannot affect an anchor attempt.');
    const profile = ((cardOf(ctx, source.definitionId) as any)?.grogProfile ?? {}) as { keywords?: string[]; interventionRestriction?: string };
    keywordSource = { keywords: profile.keywords ?? [] };
    const chosenCap = choices.capability ? String(choices.capability) : '';
    const targetClause = baseRequirements.find((c) => c.capability === chosenCap);
    if (!targetClause) return fail(state, 'ILLEGAL_TARGET', 'Choose an existing requirement for the grog to raise.');
    // A printed restriction such as "Influence/Lore only" narrows the eligible capabilities.
    const restricted = String(profile.interventionRestriction ?? '').toLowerCase().match(new RegExp(`^((?:${CAPS.join('|')})(?:/(?:${CAPS.join('|')}))*) only$`));
    if (restricted && !restricted[1]!.split('/').includes(chosenCap)) return fail(state, 'ILLEGAL_TARGET', `This grog may only raise ${restricted[1]!.split('/').join(' or ')}.`);
    if (targetClause.level >= 3) return fail(state, 'ILLEGAL_COMMAND', 'That requirement is already at its cap.');
    revealBeforeActivation(local, events, source);
    suppliesCost = 1;
    cheap = Math.max(cheap, printedCheap(profile.keywords ?? []));
    if (zoneAttachmentNames(local, sit.id).includes('Standing Arrangements')) cheap = Math.max(cheap, 1);
    if (attachmentsOn(local, source.id).includes('Paid in Advance')) cheap = Math.max(cheap, 1);
    source.used = true;
    markEtherealConsumed(ctx, local, events, source);
    eff = { addClauses: [], raise: { capability: targetClause.capability, amount: 1 }, prevented: false, negates: false, counterMagic: false, stun: false, cancel: false, satisfy: false, forcedOptions: [], forcedEffects: [], forcedOptionMap: {} };
  } else if (sourceKind === 'preparedPlan') {
    const plan = findPreparedPlan(world, sourceId, { viewer: 'world', situationId: sit.id });
    if (!plan) return fail(state, 'ILLEGAL_TARGET', 'No such prepared Plan.');
    if (plan.mode !== 'placed' || plan.situationId !== sit.id) return fail(state, 'ILLEGAL_TARGET', 'That prepared Plan is not at the active Situation.');
    if (String((cardOf(ctx, plan.cardId)?.window as any)?.kind) !== 'intervention') return fail(state, 'ILLEGAL_COMMAND', 'That Plan has no intervention window.');
    { const problem = closed(plan.cardId); if (problem) return fail(state, 'ILLEGAL_COMMAND', problem); }
    // Preparations at the Ford: only a Plan actually prepared by a Day Prepare at this Situation,
    // and never moved, unbound or recovered since (manual ch. 8 recovery step 5; Transfer Preparations).
    preparedHere = plan.preparedAt === sit.id;
    applyEffect(plan.cardId); suppliesCost = 0;
    if (!hasSupported(eff)) return fail(state, 'ILLEGAL_COMMAND', 'This Plan has no supported effect in this build.');
    world.preparedPlans = world.preparedPlans.filter((p) => p !== plan);
    world.discard.push(plan.cardId);
    emit(local, events, 'PlanInvoked', { planId: plan.cardId });
    runCompulsoryChain(ctx, local, events, sit.id, 'worldPlanInvoked');
  } else if (sourceKind === 'handPlan') {
    if (!world.hand.includes(sourceId)) return fail(state, 'ILLEGAL_TARGET', 'No such Plan in hand.');
    if (String((cardOf(ctx, sourceId)?.window as any)?.kind) !== 'intervention') return fail(state, 'ILLEGAL_COMMAND', 'That Plan has no intervention window.');
    { const problem = closed(sourceId); if (problem) return fail(state, 'ILLEGAL_COMMAND', problem); }
    if (local.night?.handPlanPlayed) return fail(state, 'ILLEGAL_COMMAND', 'Only one hand Plan per Night.');
    // Printed price, the hand-play surcharge (one Costly 1) and the live global Plan modifiers.
    applyEffect(sourceId); suppliesCost = Number(cardOf(ctx, sourceId)?.cost ?? 0);
    { const panels = globalPanelState(ctx, local); cheap = Math.max(cheap, panels.planCheap); costly = Math.max(HAND_PLAY_SURCHARGE, panels.planCostly); }
    if (!hasSupported(eff)) return fail(state, 'ILLEGAL_COMMAND', 'This Plan has no supported effect in this build.');
    local.night!.handPlanPlayed = true;
    takeFromHandPublicly(world, sourceId); world.discard.push(sourceId);
    emit(local, events, 'PlanInvoked', { planId: sourceId });
    runCompulsoryChain(ctx, local, events, sit.id, 'worldPlanInvoked');
  } else if (sourceKind === 'complicate') {
    suppliesCost = 2;
    eff = { addClauses: [], prevented: false, negates: false, counterMagic: false, stun: false, cancel: false, satisfy: false, forcedOptions: [], forcedEffects: [], forcedOptionMap: {} };
    // Manual ch. 4: raise one existing requirement of a Challenge or anchor attempt by 1 (max 3);
    // Example 4 Complicates a Hob's declared anchor pair. The World names the clause (C3-3).
    if (!choices.capability) return fail(state, 'ILLEGAL_TARGET', 'Name the existing requirement Complicate raises.');
    const chosen = baseRequirements.find((c) => c.capability === String(choices.capability));
    if (!chosen) return fail(state, 'ILLEGAL_TARGET', 'Complicate can only raise an existing requirement.');
    if (chosen.level >= 3) return fail(state, 'ILLEGAL_COMMAND', 'That requirement is already at 3; Complicate would not change it.');
    eff.raise = { capability: chosen.capability, amount: 1 };
  } else return fail(state, 'ILLEGAL_COMMAND', 'Unknown intervention source.');

  const e = eff!;
  const printedPrims = ((cardId ? cardOf(ctx, cardId)?.behaviour?.primitives : undefined) ?? []) as any[];
  if (a.kind === 'anchor' && printedPrims.some((p) => p.cannotAffectAnchors)) return fail(state, 'ILLEGAL_COMMAND', 'That intervention cannot affect anchors.');
  // Raise-type interventions name one existing clause: one of the printed capabilities when the
  // card lists them (Mourner, Notary), otherwise any existing clause (Guard the Weak Point).
  if (e.requiresRaiseChoice) {
    const chosen = choices.capability ? String(choices.capability) : '';
    const allowed = e.raiseChoices ?? baseRequirements.map((c) => c.capability);
    if (!chosen || !allowed.includes(chosen)) return fail(state, 'ILLEGAL_TARGET', 'Choose one of the printed capabilities to raise.');
    e.raise = { capability: chosen, amount: 1 };
  }
  // Potent N (manual ch. 12): a creature's printed +1 clause additions or raises become +N, using
  // the highest simultaneous rating (printed keyword or Trick Cane's Potent 2); never added.
  // Plans and Complicate are not Potent. A forced option's requirement increase is read later, so
  // the rating is kept on the intervention (River: "Potent changes the printed requirement increase").
  let potentN = 0;
  if (sourceKind === 'power' || sourceKind === 'specialist' || sourceKind === 'worldGrog') {
    potentN = Math.max(0, ...(keywordSource?.keywords ?? []).map((k) => Number(String(k).match(/^Potent (\d)$/)?.[1] ?? 0)));
    if (source && attachmentsOn(local, source.id).includes('Trick Cane')) potentN = Math.max(potentN, 2);
    potentN = Math.min(3, potentN);
  }
  const ef = e;
  if (potentN > 1 && !ef.replace && !ef.exchangeLevels) {
    for (const add of ef.addClauses) if (add.level === 1) add.level = potentN;
    if (ef.raise && ef.raise.amount === 1) ef.raise.amount = potentN;
    if (ef.addAndReduce?.add.level === 1) ef.addAndReduce.add.level = potentN;
  }
  if (preparedHere) {
    for (const prim of printedPrims) {
      const upgrade = prim.upgradeIf?.level;
      if (!upgrade || prim.operation !== 'add' || !prim.capability) continue;
      for (const add of ef.addClauses) if (add.capability === String(prim.capability)) add.level = Math.max(add.level, Number(upgrade));
    }
  }
  // "It must change a requirement" / "within the clause and level limits" (manual ch. 4: no
  // modifier that would have no effect). Every addition must change the route, cumulatively:
  // an addition to a clause already at 3, or a new capability beyond three clauses, is illegal.
  {
    const sim = baseRequirements.map((c) => ({ ...c }));
    for (const add of ef.addClauses) {
      const existing = sim.find((c) => c.capability === add.capability);
      if (existing) {
        if (existing.level >= 3) return fail(state, 'ILLEGAL_COMMAND', `${add.capability} is already at 3; the addition would not change the requirement.`);
        existing.level = Math.min(3, existing.level + add.level);
      } else {
        if (sim.length >= 3) return fail(state, 'ILLEGAL_COMMAND', 'A route can have at most three clauses.');
        sim.push({ ...add });
      }
    }
    if (ef.raise) {
      const existing = sim.find((c) => c.capability === ef.raise!.capability);
      if (!existing) return fail(state, 'ILLEGAL_COMMAND', 'Only an existing requirement can be raised.');
      if (existing.level >= 3) return fail(state, 'ILLEGAL_COMMAND', 'That requirement is already at its cap.');
    }
    if (ef.addAndReduce) {
      // Gossip With Two Voices: Force must be above its minimum (2 or 3) and Influence must be
      // able to increase legally; if either fails, neither change applies, so it is illegal.
      const reduced = sim.find((c) => c.capability === ef.addAndReduce!.reduce.capability);
      if (!reduced || reduced.level <= ef.addAndReduce.reduce.min) return fail(state, 'ILLEGAL_COMMAND', `${ef.addAndReduce.reduce.capability} must be at least ${ef.addAndReduce.reduce.min + 1}.`);
      const added = sim.find((c) => c.capability === ef.addAndReduce!.add.capability);
      if (added ? added.level >= 3 : sim.length >= 3) return fail(state, 'ILLEGAL_COMMAND', `${ef.addAndReduce.add.capability} cannot legally increase.`);
    }
  }
  if (ef.replace) {
    const from = choices.replaceCapability ? String(choices.replaceCapability) : '';
    const to = choices.newCapability ? String(choices.newCapability) : '';
    const existing = baseRequirements.find((c) => c.capability === from);
    if (!existing || !to || !CAPS.includes(to)) return fail(state, 'ILLEGAL_TARGET', 'Choose a level-1 clause and an absent capability.');
    if (ef.replace.requireLevel1 && existing.level !== 1) return fail(state, 'ILLEGAL_TARGET', 'That clause is not level 1.');
    if (baseRequirements.some((c) => c.capability === to)) return fail(state, 'ILLEGAL_TARGET', 'The new capability must be absent from the route.');
  }
  if (ef.exchangeLevels) {
    const first = choices.firstCapability ? String(choices.firstCapability) : '';
    const second = choices.secondCapability ? String(choices.secondCapability) : '';
    const a1 = baseRequirements.find((c) => c.capability === first);
    const b1 = baseRequirements.find((c) => c.capability === second);
    if (!a1 || !b1 || first === second || a1.level === b1.level) return fail(state, 'ILLEGAL_TARGET', 'Choose two existing clauses with different levels.');
  }
  if (ef.suppress?.requiresRouteCapability && ef.suppress.capability) {
    if (!baseRequirements.some((c) => c.capability === ef.suppress!.capability)) return fail(state, 'ILLEGAL_COMMAND', 'The route does not require that capability.');
  }
  // Named choices required by the printed effect.
  if (ef.stun) {
    // Manual ch. 5 "Stun": a committed non-leader crew member with available effort, or an unused
    // carried tool; either way offering a positive capability matching the declared route (C3-7).
    const targetId = choices.targetId ? String(choices.targetId) : '';
    if (targetId === a.leaderId) return fail(state, 'ILLEGAL_TARGET', 'The leader can never be Stunned.');
    const matches = (caps: Clause[]) => caps.some((c) => c.level > 0 && baseRequirements.some((r) => r.capability === c.capability));
    const person = local.night!.party.includes(targetId) ? local.players.troupe.creatures.find((c) => c.id === targetId) : undefined;
    // A carried Troupe grog "counts as a carried tool for every rule, including Stun" (manual ch. 11).
    const tool = local.night!.carried.includes(targetId) ? local.equipment.find((t) => t.id === targetId) : undefined;
    const grog = local.night!.carried.includes(targetId) ? local.covenant.grogs.find((g) => g.id === targetId) : undefined;
    if (person) {
      if ((person.effort ?? 0) < 1 || person.stunned) return fail(state, 'ILLEGAL_TARGET', 'The Stun target must have available effort.');
      if (!matches((cardOf(ctx, person.definitionId)?.capabilities ?? []) as Clause[])) return fail(state, 'ILLEGAL_TARGET', 'The Stun target must offer a capability matching the route.');
    } else if (tool) {
      if (tool.used || tool.stunned) return fail(state, 'ILLEGAL_TARGET', 'Stun an unused carried tool.');
      if (!matches(toolCapabilities(ctx, tool))) return fail(state, 'ILLEGAL_TARGET', 'The Stun target must offer a capability matching the route.');
    } else if (grog) {
      if (grog.used || grog.stunned) return fail(state, 'ILLEGAL_TARGET', 'Stun an unused carried grog.');
      if (!matches(grogCapabilities(ctx, local, grog))) return fail(state, 'ILLEGAL_TARGET', 'The Stun target must offer a capability matching the route.');
    } else return fail(state, 'ILLEGAL_TARGET', 'Name a committed non-leader or an unused carried tool to Stun.');
  }
  // A printed suppression capability is fixed; the World cannot retarget it (C2-5).
  const suppressCapability = ef.suppress ? (ef.suppress.capability ?? (choices.capability ? String(choices.capability) : undefined)) : undefined;
  if (ef.suppress) {
    const targetId = choices.targetId ? String(choices.targetId) : '';
    if (!targetId) return fail(state, 'ILLEGAL_TARGET', 'Name the suppression target.');
    if (ef.suppress.scope === 'person') {
      if (!local.night!.party.includes(targetId)) return fail(state, 'ILLEGAL_TARGET', 'Suppress a committed person.');
      const targetCreature = local.players.troupe.creatures.find((c) => c.id === targetId);
      const targetCaps = (cardOf(ctx, targetCreature?.definitionId ?? '')?.capabilities ?? []) as Clause[];
      if (!targetCreature || !targetCaps.some((c) => c.capability === suppressCapability && c.level > 0)) return fail(state, 'ILLEGAL_TARGET', 'That person has no positive capability there.');
    }
    if (ef.suppress.scope === 'carriedToolOrGrog') {
      if (!local.night!.carried.includes(targetId)) return fail(state, 'ILLEGAL_TARGET', 'Suppress a carried tool or grog.');
      const tool = local.equipment.find((t) => t.id === targetId);
      const grog = local.covenant.grogs.find((g) => g.id === targetId);
      const piece = tool ?? grog;
      const caps = tool ? toolCapabilities(ctx, tool) : grog ? grogCapabilities(ctx, local, grog) : [];
      if (!piece || piece.used || !caps.some((c) => c.level > 0 && baseRequirements.some((r) => r.capability === c.capability))) return fail(state, 'ILLEGAL_TARGET', 'Name a carried, unused tool or grog with a capability matching the route.');
    }
  }
  if (ef.restrictAssistant) {
    if (ef.restrictAssistant.capability) {
      // Official Spectator: one requirement capability an eligible committed nonleader could supply.
      const chosen = choices.capability ? String(choices.capability) : '';
      if (!chosen) return fail(state, 'ILLEGAL_TARGET', 'Choose the restricted requirement capability.');
      const sub = windowEnv(ctx, local, a, baseRequirements.filter((c) => c.capability === chosen));
      if (!sub.requirements.length || !sub.nonleaderCouldContribute) return fail(state, 'ILLEGAL_TARGET', 'Choose a requirement capability an eligible nonleader could contribute.');
    } else {
      // Crowded Threshold: a named committed nonleader with effort and a matching positive capability.
      const targetId = choices.targetId ? String(choices.targetId) : '';
      const person = committed(local).find((c) => c.id === targetId);
      const caps = (cardOf(ctx, person?.definitionId ?? '')?.capabilities ?? []) as Clause[];
      if (!person || targetId === a.leaderId || (person.effort ?? 0) < 1 || !caps.some((c) => c.level > 0 && baseRequirements.some((r) => r.capability === c.capability))) {
        return fail(state, 'ILLEGAL_TARGET', 'Name a committed nonleader with available effort and a capability matching the route.');
      }
    }
  }
  if (ef.contain) {
    const powerId = choices.powerId ? String(choices.powerId) : '';
    const remote = local.situations.flatMap((s2) => s2.zone.powerSlot && s2.live ? [{ s2, p: s2.zone.powerSlot }] : []).find((x) => x.p.id === powerId && x.s2.id !== sit.id && (x.p.strain ?? 0) > 0);
    if (!remote) return fail(state, 'ILLEGAL_TARGET', 'Choose a strained power at another Situation.');
  }
  if (Object.values(ef.forcedOptionMap).some((list) => JSON.stringify(list).includes('advanceSituation'))) {
    const named = local.situations.find((s2) => s2.id === String(choices.situationId ?? '') && s2.live);
    if (!named || named.id === sit.id || named.position >= (POS[ctx.data.getSituation(named.definitionId).finalPosition] ?? 4)) {
      return fail(state, 'ILLEGAL_TARGET', 'Name another live Situation below its final position.');
    }
  }
  suppliesCost = price(suppliesCost, { cheap: [cheap], costly: [costly] });
  if (world.resources.supplies < suppliesCost) return fail(state, 'ILLEGAL_COMMAND', 'Cannot afford the intervention.');
  world.resources.supplies -= suppliesCost;
  world.resources.responses -= 1;
  if (suppliesCost) emit(local, events, 'SuppliesSpent', { seat: 'world', amount: suppliesCost });
  emit(local, events, 'ResponseSpent', { seat: 'world', remaining: world.resources.responses });
  const intervention: Intervention = {
    sourceKind, sourceId, ...(cardId ? { definitionId: cardId } : {}), addClauses: ef.addClauses, ...(ef.raise ? { raise: ef.raise } : {}),
    ...(ef.raiseChoices ? { raiseChoices: ef.raiseChoices } : {}), ...(ef.addAndReduce ? { addAndReduce: ef.addAndReduce } : {}),
    ...(ef.replace ? { replace: ef.replace } : {}), ...(ef.exchangeLevels ? { exchangeLevels: true } : {}),
    ...(choices.capability ? { namedCapability: String(choices.capability) } : {}),
    ...(choices.replaceCapability ? { namedCapability: String(choices.replaceCapability) } : {}),
    ...(choices.newCapability ? { namedCapability2: String(choices.newCapability) } : {}),
    ...(choices.firstCapability ? { namedCapability: String(choices.firstCapability) } : {}),
    ...(choices.secondCapability ? { namedCapability2: String(choices.secondCapability) } : {}),
    forcedOptions: forcedOptions.length ? forcedOptions : undefined, prevents: ef.prevented, negates: ef.negates, counterMagic: ef.counterMagic,
    ...(ef.stun ? { stunTargetId: String(choices.targetId) } : {}),
    ...(ef.suppress ? { suppress: { scope: ef.suppress.scope, targetId: choices.targetId ? String(choices.targetId) : undefined, ...(suppressCapability ? { capability: suppressCapability } : {}) } } : {}),
    ...(ef.restrictAssistant ? { restrictAssistant: { targetId: choices.targetId ? String(choices.targetId) : undefined, capability: ef.restrictAssistant.capability && choices.capability ? String(choices.capability) : undefined } } : {}),
    ...(ef.contain ? { contain: { powerId: String(choices.powerId), amount: ef.contain.amount } } : {}),
    ...(ef.suppliesAdjust ? { suppliesAdjust: ef.suppliesAdjust } : {}),
    ...(forcedOptions.length ? { forcedEffects: ef.forcedEffects } : {}),
    ...(forcedOptions.length && potentN > 1 ? { potent: potentN } : {}),
    ...(choices.situationId ? { namedSituationId: String(choices.situationId) } : {}),
  };
  a.intervention = intervention;
  emit(local, events, 'InterventionInvoked', { sourceKind, sourceId, definitionId: cardId, price: { supplies: suppliesCost, responses: 1 }, choices });
  if (forcedOptions.length) {
    // The Troupe owns the forced choice (ENG-13): hand it the turn, as handleForcedChoice expects.
    a.step = '2b'; local.activeSeat = 'troupe';
    emit(local, events, 'ForcedChoiceOpened', { options: forcedOptions });
  } else {
    a.step = 3; local.activeSeat = 'troupe';
    emit(local, events, 'ReplyWindowOpened', {});
  }
  return commit(local, events);
}

function attemptRequirementsStatic(ctx: EngineContext, sit: SituationState, attempt: AttemptState): Clause[] {
  const def = ctx.data.getSituation(sit.definitionId);
  const panel = def.positions[sit.position - 1];
  if (attempt.kind === 'anchor' && attempt.anchorTargetId) {
    if (attempt.anchorPair) return [{ capability: attempt.anchorPair.a, level: 1 }, { capability: attempt.anchorPair.b, level: 1 }];
    const target = findTarget({ situations: [sit] } as unknown as GameState, attempt.anchorTargetId);
    return ((target ? cardOf(ctx, target.definitionId)?.anchor : undefined) as Clause[] | undefined)?.map((c) => ({ ...c })) ?? [];
  }
  return panel ? mergeClauses(panel.routes[attempt.stage][attempt.routeId ?? 'A'].capabilities.map((c) => ({ ...c }))) : [];
}

export function handleForcedChoice(ctx: EngineContext, state: GameState, actor: Seat, option: string): ReduceResult {
  const attempt = state.pending.attempt;
  if (state.phase.kind !== 'night' || !attempt || attempt.step !== '2b') return fail(state, 'WRONG_PHASE', 'No forced choice.');
  if (actor !== 'troupe') return fail(state, 'NOT_YOUR_TURN', 'Troupe chooses forced effects.');
  const local = clone(state); const events: GameEvent[] = [];
  const a = local.pending.attempt!;
  const options = a.intervention?.forcedOptions ?? [];
  if (!options.includes(option)) return fail(state, 'ILLEGAL_COMMAND', 'Not a printed option.');
  a.intervention!.chosenOption = option;
  emit(local, events, 'ForcedChoiceResolved', { option });
  a.step = 3; local.activeSeat = 'troupe';
  emit(local, events, 'ReplyWindowOpened', {});
  return commit(local, events);
}

export function handleDeclineReply(ctx: EngineContext, state: GameState, actor: Seat): ReduceResult {
  if (actor !== 'troupe') return fail(state, 'NOT_YOUR_TURN', 'Troupe holds the Reply window.');
  if (state.phase.kind === 'night' && state.pending.nightAction && !state.pending.attempt) {
    const local = clone(state); const events: GameEvent[] = [];
    emit(local, events, 'ReplyDeclined', {});
    resolveNightAction(ctx, local, events);
    return commit(local, events);
  }
  if (state.phase.kind !== 'night' || !state.pending.attempt || state.pending.attempt.step !== 3) return fail(state, 'WRONG_PHASE', 'No Reply window.');
  const local = clone(state); const events: GameEvent[] = [];
  const a = local.pending.attempt!;
  emit(local, events, 'ReplyDeclined', {});
  a.step = 4;
  applyStep4(ctx, local, events);
  return commit(local, events);
}

export function handleInvokeReply(ctx: EngineContext, state: GameState, actor: Seat, planId: string, capability?: string, targetId?: string): ReduceResult {
  if (actor !== 'troupe') return fail(state, 'NOT_YOUR_TURN', 'Troupe holds the Reply window.');
  if (state.phase.kind === 'night' && state.pending.nightAction && !state.pending.attempt) return handleNightActionReply(ctx, state, planId, targetId);
  if (state.phase.kind !== 'night' || !state.pending.attempt || state.pending.attempt.step !== 3) return fail(state, 'WRONG_PHASE', 'No Reply window.');
  const local = clone(state); const events: GameEvent[] = [];
  const a = local.pending.attempt!;
  const troupe = local.players.troupe;
  // A Reply reads the declared route including any pending World modifier (manual ch. 4).
  const replyRequirements = currentRequirements(ctx, local, a);
  const env = windowEnv(ctx, local, a, replyRequirements);
  const preparedPlan = findPreparedPlan(troupe, planId, { viewer: 'troupe', situationId: a.situationId }) ?? (troupe.hand.includes(planId) ? undefined : findPreparedPlan(troupe, planId, { viewer: 'troupe' }));
  let replyCardId: string;
  // An identity already public (a revealed prepared Plan, or a revealed copy beside the hand) is not revealed again (DEC-ENGINE-23).
  const revealsIdentity = preparedPlan ? !preparedPlan.knownIdentity : !(troupe.revealedHand ?? []).includes(planId);
  if (preparedPlan) {
    if (preparedPlan.mode !== 'placed' || preparedPlan.situationId !== a.situationId) return fail(state, 'ILLEGAL_TARGET', 'That prepared Plan is not at the active Situation.');
    { const problem = windowProblem(cardOf(ctx, preparedPlan.cardId), env); if (problem) return fail(state, 'ILLEGAL_COMMAND', problem); }
    replyCardId = preparedPlan.cardId;
  } else {
    // The Troupe may Reply from hand at the printed cost (no hand-play surcharge).
    if (!troupe.hand.includes(planId)) return fail(state, 'ILLEGAL_TARGET', 'No such prepared Plan or hand card.');
    const handCard = cardOf(ctx, planId);
    if (String((handCard?.window as any)?.kind) !== 'reply') return fail(state, 'ILLEGAL_COMMAND', 'That Plan has no Reply window.');
    { const problem = windowProblem(handCard, env); if (problem) return fail(state, 'ILLEGAL_COMMAND', problem); }
    const cost = troupeHandReplyPrice(ctx, local, handCard);
    if (troupe.resources.supplies < cost) return fail(state, 'ILLEGAL_COMMAND', 'Cannot afford that Reply.');
    troupe.resources.supplies -= cost;
    if (cost) emit(local, events, 'SuppliesSpent', { seat: 'troupe', amount: cost });
    takeFromHandPublicly(troupe, planId);
    replyCardId = planId;
  }
  const card = cardOf(ctx, replyCardId);
  const prims = (card?.behaviour?.primitives ?? []) as any[];
  // What the Rubble Revealed: "Invoke only if an earlier stage Challenge in this endeavour ended
  // without clearing a stage".
  if (prims.some((p) => /earlier stage challenge/i.test(String(p.requires ?? ''))) && !local.night?.unclearedStageChallenge) {
    return fail(state, 'ILLEGAL_COMMAND', 'No earlier stage Challenge in this endeavour ended without clearing a stage.');
  }
  const caps: Clause[] = [];
  for (const p of prims) {
    if (p.type === 'contribute') {
      for (const r of p.required ?? []) caps.push({ capability: String(r.capability), level: Number(r.level ?? 1) });
      for (const o of p.options ?? []) caps.push({ capability: String(o.capability), level: Number(o.level ?? 1) });
    }
  }
  const sit = local.situations.find((s) => s.id === a.situationId);
  const cancel = prims.some((p) => p.type === 'cancelIntervention');
  const satisfy = prims.some((p) => p.type === 'satisfyClause');
  if (cancel) {
    if (!a.intervention || a.intervention.cancelled) return fail(state, 'ILLEGAL_COMMAND', 'There is no surviving intervention to cancel.');
    if (preparedPlan) troupe.preparedPlans = troupe.preparedPlans.filter((p) => p !== preparedPlan);
    a.reply = { planId: replyCardId, invoked: true, mode: 'cancel', capabilities: [] };
    emit(local, events, 'PlanInvoked', { planId: replyCardId, external: true });
    emit(local, events, 'ReplyInvoked', { planId: replyCardId, mode: 'cancel' });
    // Manual ch. 5 step 3 / Timing: the invocation is a Troupe reveal; its Drives and breaks resolve
    // before the Reply does (a break may already have cancelled its own intervention).
    if (revealsIdentity) runCompulsoryChain(ctx, local, events, a.situationId, 'troupeReveal');
    if (!a.intervention.cancelled) {
      a.intervention.cancelled = true;
      emit(local, events, 'InterventionCancelled', { sourceId: a.intervention.sourceId, reason: 'reply' });
    }
    a.step = 4;
    applyStep4(ctx, local, events);
    return commit(local, events);
  }
  if (satisfy) {
    if (preparedPlan) troupe.preparedPlans = troupe.preparedPlans.filter((p) => p !== preparedPlan);
    a.reply = { planId: replyCardId, invoked: true, mode: 'satisfy', capabilities: [], reservesExternal: true };
    emit(local, events, 'PlanInvoked', { planId: replyCardId, external: true });
    emit(local, events, 'ReplyInvoked', { planId: replyCardId, mode: 'satisfy' });
    if (revealsIdentity) runCompulsoryChain(ctx, local, events, a.situationId, 'troupeReveal');
    a.step = 4;
    applyStep4(ctx, local, events);
    return commit(local, events);
  }
  if (!caps.length) return fail(state, 'ILLEGAL_COMMAND', 'This Reply has no supported contribution in this build.');
  // "A contribution Plan needs at least one offered capability that matches the declared route,
  // including any pending World modifier." (manual ch. 4)
  if (!caps.some((c) => replyRequirements.some((r) => r.capability === c.capability))) return fail(state, 'ILLEGAL_COMMAND', 'No offered capability matches the declared route.');
  if (preparedPlan) troupe.preparedPlans = troupe.preparedPlans.filter((p) => p !== preparedPlan);
  a.reply = { planId: replyCardId, invoked: true, mode: 'contribute', capabilities: caps };
  emit(local, events, 'PlanInvoked', { planId: replyCardId, external: true });
  emit(local, events, 'ReplyInvoked', { planId: replyCardId, mode: 'contribute' });
  // Record the invocation, its Troupe reveal and any Cast, then resolve Drives and breaks before
  // the Reply resolves (manual ch. 5 step 3; Timing "Plan invocation").
  const cast = Boolean(sit && (card?.spell || prims.some((p) => p.type === 'contribute' && p.castOnInvocation)));
  if (cast) emit(local, events, 'CastRecorded', { base: false, planId: replyCardId });
  if (revealsIdentity) runCompulsoryChain(ctx, local, events, a.situationId, 'troupeReveal');
  if (cast) runCompulsoryChain(ctx, local, events, a.situationId, 'troupeCast');
  a.step = 4;
  applyStep4(ctx, local, events);
  return commit(local, events);
}

function applyStep4(ctx: EngineContext, state: GameState, events: GameEvent[]): void {
  const a = state.pending.attempt!;
  const iv = a.intervention;
  if (iv && iv.cancelled) {
    a.step = 5;
    state.activeSeat = 'troupe';
    a.requirements = currentRequirements(ctx, state, a);
    emit(state, events, 'InterventionCancelledApplied', {});
    emit(state, events, 'SourcesAllocationOpened', { requirements: a.requirements });
    return;
  }
  emit(state, events, 'InterventionApplied', { ...(iv ?? {}) });
  if (iv) {
    if (iv.stunTargetId) {
      const target = state.players.troupe.creatures.find((c) => c.id === iv.stunTargetId) ?? state.equipment.find((t) => t.id === iv.stunTargetId) ?? state.covenant.grogs.find((g) => g.id === iv.stunTargetId);
      if (target) { target.stunned = true; emit(state, events, 'StunApplied', { targetId: target.id }); }
    }
    if (iv.contain) {
      const remote = state.situations.flatMap((s) => s.zone.powerSlot ? [s.zone.powerSlot] : []).find((p) => p.id === iv.contain!.powerId);
      if (remote) {
        const before = remote.strain ?? 0;
        remote.strain = Math.max(0, before - iv.contain.amount) as 0 | 1 | 2 | 3;
        if (remote.strain < 3) remote.broken = false;
        emit(state, events, 'PowerContained', { powerId: remote.id, strainBefore: before, strainAfter: remote.strain, source: 'nightPlan' });
      }
    }
    if (iv.suppliesAdjust) {
      const p = state.players[iv.suppliesAdjust.side];
      if (iv.suppliesAdjust.amount < 0) {
        const loss = iv.suppliesAdjust.loseAll ? Math.min(p.resources.supplies, -iv.suppliesAdjust.amount) : Math.min(p.resources.supplies, -iv.suppliesAdjust.amount);
        p.resources.supplies -= loss;
        emit(state, events, 'SuppliesSpent', { seat: iv.suppliesAdjust.side, amount: loss, source: 'nightPlan' });
      } else {
        const before = p.resources.supplies; p.resources.supplies = Math.min(iv.suppliesAdjust.cap ?? 12, before + iv.suppliesAdjust.amount);
        emit(state, events, 'SuppliesGained', { seat: iv.suppliesAdjust.side, amount: p.resources.supplies - before, source: 'nightPlan' });
      }
    }
    if (iv.chosenOption) {
      // Requirement changes from the chosen option are read by currentRequirements; only the
      // non-requirement effects resolve here.
      for (const e of chosenOptionEffects(iv)) {
        if (e.op === 'adjustSupplies' || e.type === 'adjustSupplies') {
          const side: Seat = e.side ?? 'world';
          const p = state.players[side];
          const amount = Number(e.amount ?? 0);
          if (amount < 0) { const loss = Math.min(p.resources.supplies, -amount); p.resources.supplies -= loss; emit(state, events, 'SuppliesSpent', { seat: side, amount: loss }); }
          else { const before = p.resources.supplies; p.resources.supplies = Math.min(Number(e.cap ?? 12), before + amount); emit(state, events, 'SuppliesGained', { seat: side, amount: p.resources.supplies - before }); }
        } else if ((e.op ?? e.type) === 'advanceSituation' && iv.namedSituationId) {
          const target = state.situations.find((s) => s.id === iv.namedSituationId && s.live);
          if (target) {
            const def = ctx.data.getSituation(target.definitionId);
            const final = POS[def.finalPosition] ?? 4;
            if (target.position < final) {
              const from = target.position; target.position += 1;
              emit(state, events, 'SituationMovedByEffect', { situationId: target.id, from, to: target.position, source: 'forcedChoice' });
              resolveArrivals(ctx, state, target, target.position, events);
            }
          }
        }
      }
    }
    if (iv.prevents) {
      a.outcome = 'prevented';
      const leader = state.players.troupe.creatures.find((c) => c.id === a.leaderId);
      if (leader) {
        leader.effort = Math.min(2, (leader.effort ?? 0) + 1);
        emit(state, events, 'EffortRestored', { creatureId: leader.id, effort: leader.effort });
      }
      emit(state, events, 'AttemptPrevented', {});
      finishAttempt(ctx, state, events);
      return;
    }
  }
  a.step = 5;
  state.activeSeat = 'troupe';
  a.requirements = currentRequirements(ctx, state, a);
  emit(state, events, 'SourcesAllocationOpened', { requirements: a.requirements });
}

export function handleAllocate(ctx: EngineContext, state: GameState, actor: Seat, cmd: Command & { type: 'AllocateSources' }): ReduceResult {
  if (state.phase.kind !== 'night' || !state.pending.attempt || state.pending.attempt.step !== 5) return fail(state, 'WRONG_PHASE', 'No allocation window.');
  if (actor !== 'troupe') return fail(state, 'NOT_YOUR_TURN', 'Troupe allocates.');
  const local = clone(state); const events: GameEvent[] = [];
  const a = local.pending.attempt!;
  const night = local.night!;
  const sit = local.situations.find((s) => s.id === a.situationId)!;
  const party = committed(local);
  const leader = party.find((c) => c.id === a.leaderId)!;
  const leaderCard = cardOf(ctx, leader.definitionId);
  const leaderCaps = (leaderCard?.capabilities ?? []) as Clause[];
  // Manual ch. 5 "Sources and boosts": every source contributes one positive capability to one
  // matching clause of the current requirements; the compulsory leader may contribute nothing
  // (omit `leaderCapability`). A non-matching contribution is refused, so it can never fire a
  // "committed X" Drive (E2-01, DEC-ENGINE-26).
  const reqs = a.requirements ?? [];
  const matching = (c: Clause) => c.level > 0 && reqs.some((r) => r.capability === c.capability);
  const pick = (caps: Clause[], named: string | undefined) => named ? caps.find((c) => c.capability === named) : caps.find(matching);
  const leaderCap = cmd.leaderCapability === undefined ? undefined : leaderCaps.find((c) => c.capability === cmd.leaderCapability);
  if (cmd.leaderCapability !== undefined) {
    if (!leaderCap) return fail(state, 'ILLEGAL_TARGET', 'Leader cannot contribute that capability.');
    if (leader.stunned) return fail(state, 'ILLEGAL_TARGET', 'The leader is Stunned.');
  }
  // The Last Contingency: "choose one capability clause in the current requirements" at final
  // allocation (a later break may still remove it; the choice then satisfies nothing).
  if (a.reply?.mode === 'satisfy') {
    const cap = cmd.clauseAnswerCapability;
    if (!cap || !(a.requirements ?? []).some((c) => c.capability === cap)) return fail(state, 'ILLEGAL_COMMAND', 'Choose a capability clause in the current requirements for the Reply.');
  }
  const active = a.intervention && !a.intervention.cancelled ? a.intervention : undefined;
  const suppress = active?.suppress;
  const sources: AttemptSource[] = [];
  if (leaderCap) {
    const leaderSuppressed = Boolean(suppress?.scope === 'person' && suppress.targetId === leader.id && (!suppress.capability || suppress.capability === leaderCap.capability));
    sources.push({ kind: 'leader', id: leader.id, capability: leaderCap.capability, level: leaderSuppressed ? 0 : leaderCap.level, label: leader.rulesName, ...(leaderSuppressed ? { baseLevel: leaderCap.level, suppressed: true, suppressionReason: 'suppress' as const } : {}) });
    if (leaderSuppressed) emit(local, events, 'ContributionSuppressed', { sourceId: leader.id, capability: leaderCap.capability, source: 'suppression' });
  }
  if (cmd.assistantId) {
    const assistant = party.find((c) => c.id === cmd.assistantId && c.id !== leader.id);
    if (!assistant || (assistant.effort ?? 0) < 1) return fail(state, 'ILLEGAL_TARGET', 'Assistant needs available effort.');
    const ac = cardOf(ctx, assistant.definitionId);
    const acaps = (ac?.capabilities ?? []) as Clause[];
    const chosen = pick(acaps, cmd.assistantCapability);
    if (!chosen) return fail(state, 'ILLEGAL_TARGET', 'Assistant cannot contribute that capability.');
    if (assistant.stunned) return fail(state, 'ILLEGAL_TARGET', 'The assistant is Stunned.');
    if (active?.restrictAssistant && ((active.restrictAssistant.targetId && active.restrictAssistant.targetId === assistant.id) || (active.restrictAssistant.capability && active.restrictAssistant.capability === chosen.capability))) return fail(state, 'ILLEGAL_TARGET', 'That assistant/source is restricted by the intervention.');
    if (!matching(chosen)) return fail(state, 'ILLEGAL_TARGET', 'The assistant must contribute a capability matching a current requirement.');
    const assistantSuppressed = Boolean(active?.suppress?.scope === 'person' && active.suppress.targetId === assistant.id && (!active.suppress.capability || active.suppress.capability === chosen.capability));
    assistant.effort = (assistant.effort ?? 0) - 1;
    sources.push({ kind: 'assistant', id: assistant.id, capability: chosen.capability, level: assistantSuppressed ? 0 : chosen.level, label: assistant.rulesName, ...(assistantSuppressed ? { baseLevel: chosen.level, suppressed: true, suppressionReason: 'suppress' as const } : {}) });
    if (assistantSuppressed) emit(local, events, 'ContributionSuppressed', { sourceId: assistant.id, capability: chosen.capability, source: 'suppression' });
    emit(local, events, 'EffortSpent', { creatureId: assistant.id, amount: 1 });
  }
  let carriedExternal = false;
  if (cmd.externalId) {
    if (a.reply?.reservesExternal && cmd.externalId !== a.reply.planId) return fail(state, 'ILLEGAL_TARGET', 'The Reply Plan reserves the external slot.');
    // A contribution Reply "uses the one external slot" (e.g. Hold the Result Together): no tool or grog may join (C3-7).
    if (a.reply?.mode === 'contribute' && cmd.externalId !== a.reply.planId) return fail(state, 'ILLEGAL_TARGET', 'The Reply Plan uses the external slot.');
    if (a.reply?.reservesExternal && cmd.externalId === a.reply.planId) {
      // Clause-answer Reply: the slot is reserved but contributes no capability.
    } else {
    const barred = a.kind === 'challenge' && ((a.stage === 'approach' && zoneAttachmentNames(local, sit.id).includes('Writ of Personal Attendance')) || panelBarredTools(ctx, local, sit.id, a.stage));
    const externalPiece = local.equipment.find((t2) => t2.id === cmd.externalId) ?? local.covenant.grogs.find((g) => g.id === cmd.externalId);
    if (barred && externalPiece) return fail(state, 'ILLEGAL_TARGET', 'Tools and carried grogs are barred at Approach here.');
    const externalSuppressed = Boolean(active?.suppress?.scope === 'carriedToolOrGrog' && active.suppress.targetId === cmd.externalId);
    const tool = local.equipment.find((t) => t.id === cmd.externalId);
    const grog = local.covenant.grogs.find((g) => g.id === cmd.externalId);
    if (tool) {
      if (!night.carried.includes(tool.id) || tool.used) return fail(state, 'ILLEGAL_TARGET', 'Carried unused tool required.');
      if (tool.stunned) return fail(state, 'ILLEGAL_TARGET', 'A Stunned tool cannot contribute.');
      const caps = (toolCapabilities(ctx, tool) ?? []);
      const chosen = pick(caps, cmd.externalCapability);
      if (!chosen) return fail(state, 'ILLEGAL_TARGET', 'Tool cannot contribute that capability.');
      if (!matching(chosen)) return fail(state, 'ILLEGAL_TARGET', 'The tool must contribute a capability matching a current requirement.');
      tool.used = true;
      markEtherealConsumed(ctx, local, events, tool);
      sources.push({ kind: 'external', id: tool.id, capability: chosen.capability, level: externalSuppressed ? 0 : chosen.level, label: tool.rulesName, ...(externalSuppressed ? { baseLevel: chosen.level, suppressed: true, suppressionReason: 'suppress' as const } : {}) });
      if (externalSuppressed) emit(local, events, 'ContributionSuppressed', { sourceId: tool.id, capability: chosen.capability, source: 'suppression' });
      carriedExternal = true;
    } else if (grog) {
      if (!night.carried.includes(grog.id) || grog.used) return fail(state, 'ILLEGAL_TARGET', 'Carried unused grog required.');
      if (grog.stunned) return fail(state, 'ILLEGAL_TARGET', 'A Stunned grog cannot contribute.');
      const caps = grogCapabilities(ctx, local, grog);
      const chosen = pick(caps, cmd.externalCapability);
      if (!chosen) return fail(state, 'ILLEGAL_TARGET', 'Grog cannot contribute that capability.');
      if (!matching(chosen)) return fail(state, 'ILLEGAL_TARGET', 'The grog must contribute a capability matching a current requirement.');
      grog.used = true;
      markEtherealConsumed(ctx, local, events, grog);
      sources.push({ kind: 'external', id: grog.id, capability: chosen.capability, level: externalSuppressed ? 0 : chosen.level, label: grog.rulesName, ...(externalSuppressed ? { baseLevel: chosen.level, suppressed: true, suppressionReason: 'suppress' as const } : {}) });
      if (externalSuppressed) emit(local, events, 'ContributionSuppressed', { sourceId: grog.id, capability: chosen.capability, source: 'suppression' });
      carriedExternal = true;
      if (grog.rulesName === 'Lucky Stranger' && !local.cardPointsUsed.includes('lucky-stranger')) {
        local.cardPointsUsed.push('lucky-stranger');
        local.players.world.recordedPoints.push({ id: `pt-card-lucky-${local.meta.cycle}`, source: 'card', amount: 1, awarded: false, note: 'Lucky Stranger' });
        emit(local, events, 'PointRecorded', { seat: 'world', source: 'card', amount: 1, note: 'Lucky Stranger' });
      }
    } else if (a.reply?.capabilities) {
      if (cmd.externalId !== a.reply.planId) return fail(state, 'ILLEGAL_TARGET', 'External source must be the Reply Plan.');
      const chosen = pick(a.reply.capabilities, cmd.externalCapability);
      if (!chosen) return fail(state, 'ILLEGAL_TARGET', 'Reply Plan cannot contribute that capability.');
      if (!matching(chosen)) return fail(state, 'ILLEGAL_TARGET', 'The Reply Plan must contribute a capability matching a current requirement.');
      sources.push({ kind: 'reply', id: cmd.externalId, capability: chosen.capability, level: chosen.level, label: 'Reply Plan' });
    } else if (!(a.reply?.reservesExternal && cmd.externalId === a.reply.planId)) return fail(state, 'ILLEGAL_TARGET', 'No such external source.');
    }
  }
  // Checked last so a more specific refusal (Stun, slot, restriction) is reported first.
  if (leaderCap && !matching(leaderCap)) return fail(state, 'ILLEGAL_TARGET', 'The leader must contribute a capability matching a current requirement, or nothing.');
  // Boost: push adds +1 to a person; vis adds +1 to a Magic contribution. A suppressed source keeps
  // its full (boosted) value in baseLevel and still counts 0 while the suppression survives.
  const boostSource = (s: AttemptSource) => { if (s.suppressed) s.baseLevel = (s.baseLevel ?? 0) + 1; else s.level += 1; };
  if (cmd.boost === 'push') {
    const target = cmd.boostTargetId ? sources.find((s) => s.id === cmd.boostTargetId) : sources.find((s) => s.kind === 'leader' || s.kind === 'assistant');
    if (!target) return fail(state, 'ILLEGAL_COMMAND', 'No person to push.');
    const person = party.find((c) => c.id === target.id);
    if (!person || person.fatigue) return fail(state, 'ILLEGAL_TARGET', 'Push requires an unfatigued person.');
    person.fatigue = 'new';
    boostSource(target);
    emit(local, events, 'FatigueGained', { creatureId: person.id, source: 'push' });
  } else if (cmd.boost === 'vis') {
    if (local.players.troupe.resources.vis < 1) return fail(state, 'ILLEGAL_COMMAND', 'No Vis to spend.');
    // Manual ch. 5 "Boost": Vis adds 1 to a person's Magic contribution (not a tool, grog or Plan) (C3-7).
    const personal = (s: AttemptSource) => (s.kind === 'leader' || s.kind === 'assistant') && s.capability === 'magic';
    const target = cmd.boostTargetId ? sources.find((s) => s.id === cmd.boostTargetId && personal(s)) : sources.find(personal);
    if (!target) return fail(state, 'ILLEGAL_TARGET', "Vis boost needs a person's Magic contribution.");
    local.players.troupe.resources.vis -= 1;
    boostSource(target);
    emit(local, events, 'VisSpent', { amount: 1 });
  }
  a.frozen = sources;
  // Manual ch. 5 step 5: pay and freeze, resolve commitment Drives and breaks (contributions
  // and the carried tool/grog alike), then — if a Negate survives them — end the attempt with no
  // base Cast and no concession (C2-7).
  if (carriedExternal) runCompulsoryChain(ctx, local, events, sit.id, 'carriedToolOrGrog');
  for (const s of sources) {
    if (s.kind === 'reply') continue;
    const ev = (`committed${s.capability.charAt(0).toUpperCase()}${s.capability.slice(1)}`) as any;
    runCompulsoryChain(ctx, local, events, sit.id, ev);
  }
  const negateNow = a.intervention && !a.intervention.cancelled ? a.intervention : undefined;
  if (negateNow?.negates) {
    a.outcome = 'negated';
    emit(local, events, 'AttemptNegated', {});
    finishAttempt(ctx, local, events);
    return commit(local, events);
  }
  const baseMagic = sources.some((s) => s.capability === 'magic' && s.kind !== 'reply');
  // Step 6: the base Cast resolves its own Drives and breaks before Counter-Magic, and before
  // surviving suppression is read again below.
  if (baseMagic) {
    emit(local, events, 'CastRecorded', { base: true });
    runCompulsoryChain(ctx, local, events, sit.id, 'troupeCast');
  }
  // A surviving Counter-Magic suppresses all Magic contributions (their full value is kept).
  const counterNow = a.intervention && !a.intervention.cancelled ? a.intervention : undefined;
  if (counterNow?.counterMagic) {
    for (const s of sources) if (s.capability === 'magic' && !s.suppressed) { s.baseLevel = s.level; s.level = 0; s.suppressed = true; s.suppressionReason = 'counterMagic'; }
    emit(local, events, 'ContributionsSuppressed', { reason: 'counterMagic' });
  }
  // A later break/cancel removes suppression; frozen sources count again at the final check.
  const activeNow = a.intervention && !a.intervention.cancelled ? a.intervention : undefined;
  for (const s of sources) {
    if (!s.suppressed) continue;
    const stillSuppressed = activeNow && ((s.suppressionReason === 'counterMagic' && activeNow.counterMagic) || (s.suppressionReason === 'suppress' && activeNow.suppress));
    if (!stillSuppressed) {
      s.level = s.baseLevel ?? s.level;
      s.suppressed = false;
      emit(local, events, 'ContributionRestored', { sourceId: s.id, capability: s.capability });
    }
  }
  emit(local, events, 'SourcesAllocated', { frozen: sources });
  // Step 6/7: evaluate requirements.
  const requirements = currentRequirements(ctx, local, a);
  a.requirements = requirements;
  if (a.reply?.mode === 'satisfy') a.reply.satisfiesCapability = cmd.clauseAnswerCapability;
  const unmet = unmetAfterAnswer(requirements, sources, a);
  emit(local, events, 'RequirementsRead', { requirements, unmet });
  if (a.kind === 'anchor') {
    const clean = unmet.length === 0;
    resolveAnchor(ctx, local, events, a, clean);
    return commit(local, events);
  }
  if (unmet.length === 0) {
    clearStage(ctx, local, events, a);
  } else {
    a.step = 7;
    local.activeSeat = 'troupe';
    emit(local, events, 'ConcedeOrFailOpened', { unmet });
  }
  return commit(local, events);
}

function toolCapabilities(ctx: EngineContext, tool: PermanentRef): Clause[] {
  const card = cardOf(ctx, tool.definitionId);
  const out: Clause[] = [];
  for (const p of (card?.behaviour?.primitives ?? []) as any[]) if (p.type === 'toolProfile') for (const c of p.contribution ?? []) out.push({ capability: String(c.capability), level: Number(c.level ?? 1) });
  return out;
}
function grogCapabilities(ctx: EngineContext, state: GameState, grog: PermanentRef): Clause[] {
  if (grog.capabilities?.length) {
    const caps = grog.capabilities.map((c) => ({ ...c }));
    // Enhancements on the source holding benefit its existing grogs.
    {
      const holdings = [...state.covenant.holdings, ...state.situations.flatMap((s) => s.zone.holding ? [s.zone.holding] : [])].filter((h) => h.controller === grog.controller && h.definitionId === grog.definitionId);
      const upgrades = holdings.flatMap((h) => h.upgrades ?? []);
      for (const up of upgrades) {
        const existing = caps.find((c) => c.capability === up.capability);
        if (existing) existing.level = Math.max(existing.level, up.level);
        else caps.push({ ...up });
      }
    }
    return caps;
  }
  const card = cardOf(ctx, grog.definitionId);
  const opts = (card?.grogProfile as any)?.options as Clause[] | undefined;
  return opts?.map((o) => ({ capability: String(o.capability), level: Number(o.level ?? 1) })) ?? [{ capability: 'lore', level: 1 }];
}

/** Unmet clauses at the final check, after a clause-answer Reply (The Last Contingency): a clause
 * of the chosen capability counts as satisfied at its current level; if that capability is absent
 * from the current requirements it satisfies nothing. Shared by step 6 and the step-7 concession so
 * a satisfied clause is never conceded (C3-1). */
function unmetAfterAnswer(requirements: Clause[], sources: AttemptSource[], a: AttemptState): Clause[] {
  const unmet = unmetClauses(requirements, sources);
  const cap = a.reply?.mode === 'satisfy' && !a.reply.cancelled ? a.reply.satisfiesCapability : undefined;
  return cap ? unmet.filter((c) => c.capability !== cap) : unmet;
}

function unmetClauses(requirements: Clause[], sources: AttemptSource[]): Clause[] {
  const remaining = sources.map((s) => ({ ...s }));
  const unmet: Clause[] = [];
  for (const req of requirements) {
    // Sources on the same clause add; a source is consumed once its clause is tested.
    const matching = remaining.filter((s) => s.capability === req.capability);
    const total = matching.reduce((n, s) => n + Math.max(0, s.level), 0);
    if (total >= req.level) {
      for (const m of matching) remaining.splice(remaining.indexOf(m), 1);
    } else unmet.push(req);
  }
  return unmet;
}

function clearStage(ctx: EngineContext, state: GameState, events: GameEvent[], attempt: AttemptState): void {
  const night = state.night!;
  emit(state, events, 'StageCleared', { stage: attempt.stage });
  if (attempt.stage === 'securing') {
    night.outcome = night.salvaging ? 'salvaged' : 'secured';
    emit(state, events, 'EndeavourEnded', { outcome: night.outcome });
    attempt.outcome = 'clear';
    finishAttempt(ctx, state, events);
    return;
  }
  night.stageIndex += 1;
  night.stage = (['approach','undertaking','securing'] as const)[night.stageIndex] ?? 'securing';
  attempt.outcome = 'clear';
  finishAttempt(ctx, state, events);
}

function resolveAnchor(ctx: EngineContext, state: GameState, events: GameEvent[], attempt: AttemptState, clean: boolean): void {
  if (!clean) { attempt.outcome = 'fail'; emit(state, events, 'AttemptFailed', { reason: 'anchor' }); finishAttempt(ctx, state, events); return; }
  const target = findTarget(state, attempt.anchorTargetId!);
  if (target) {
    if (target.kind === 'power') {
      const alreadyBroken = target.broken || (target.strain ?? 0) >= 3;
      target.strain = 3; target.broken = true; target.face = 'up';
      // Clean anchor: the Situation does NOT retreat (CRE-083); an already-broken target is not broken twice.
      if (!alreadyBroken) emit(state, events, 'PowerBroke', { powerId: target.id, definitionId: target.definitionId, cleanAnchor: true });
    } else {
      cleanupAttachments(state, target.id, events);
      for (const s of state.situations) s.zone.support = s.zone.support.filter((r) => r.id !== target.id);
      if (!target.isToken) state.players[target.owner].discard.push(target.definitionId);
      emit(state, events, 'CreatureRemoved', { targetId: target.id, definitionId: target.definitionId });
    }
  }
  attempt.outcome = 'clear';
  emit(state, events, 'AnchorSucceeded', { clean: true });
  finishAttempt(ctx, state, events);
}

export function handleConcedeOrFail(ctx: EngineContext, state: GameState, actor: Seat, choice: 'concede' | 'fail'): ReduceResult {
  const attempt = state.pending.attempt;
  if (state.phase.kind !== 'night' || !attempt || attempt.step !== 7) return fail(state, 'WRONG_PHASE', 'No outcome decision.');
  if (actor !== 'troupe') return fail(state, 'NOT_YOUR_TURN', 'Troupe chooses.');
  const local = clone(state); const events: GameEvent[] = [];
  const a = local.pending.attempt!;
  const requirements = currentRequirements(ctx, local, a);
  const unmet = unmetAfterAnswer(requirements, a.frozen ?? [], a);
  if (choice === 'concede') {
    for (const clause of unmet) {
      local.players.world.recordedPoints.push({ id: `pt-conc-${local.tokenCounter++}`, source: 'concession', amount: 1, awarded: false, situationId: a.situationId, note: clause.capability });
    }
    emit(local, events, 'ClausesConceded', { unmet });
    emit(local, events, 'StageCleared', { stage: a.stage, conceded: true });
    local.night!.salvaging = true;
    if (a.stage === 'securing') {
      local.night!.outcome = 'salvaged';
      emit(local, events, 'EndeavourEnded', { outcome: 'salvaged' });
      a.outcome = 'clear';
      finishAttempt(ctx, local, events);
    } else {
      local.night!.stageIndex += 1;
      local.night!.stage = (['approach','undertaking','securing'] as const)[local.night!.stageIndex] ?? 'securing';
      a.outcome = 'clear';
      finishAttempt(ctx, local, events);
    }
  } else {
    emit(local, events, 'AttemptFailed', { reason: 'clauses' });
    a.outcome = 'fail';
    finishAttempt(ctx, local, events);
  }
  return commit(local, events);
}

function cleanupEthereal(ctx: EngineContext, state: GameState, events: GameEvent[]): void {
  const remove = (piece: PermanentRef): void => {
    for (const s of state.situations) {
      s.zone.support = s.zone.support.filter((r) => r.id !== piece.id);
      if (s.zone.powerSlot?.id === piece.id) s.zone.powerSlot = null;
    }
    state.equipment = state.equipment.filter((r) => r.id !== piece.id);
    state.covenant.grogs = state.covenant.grogs.filter((r) => r.id !== piece.id);
    state.reserve = state.reserve.filter((r) => r.id !== piece.id);
    cleanupAttachments(state, piece.id, events);
    if (!piece.isToken) state.players[piece.owner].discard.push(piece.definitionId);
    emit(state, events, 'EtherealPieceRemoved', { permanentId: piece.id, definitionId: piece.definitionId });
  };
  for (const s of state.situations) {
    for (const r of [...s.zone.support, ...(s.zone.powerSlot ? [s.zone.powerSlot] : [])]) if (r.etherealConsumed) remove(r);
  }
  for (const r of [...state.equipment, ...state.covenant.grogs, ...state.reserve]) if (r.etherealConsumed) remove(r);
}

function finishAttempt(ctx: EngineContext, state: GameState, events: GameEvent[]): void {
  const a = state.pending.attempt!;
  const night = state.night!;
  // Discard invoked Plans.
  if (a.reply?.invoked) state.players.troupe.discard.push(a.reply.planId);
  if (a.kind === 'challenge' && a.outcome !== 'clear') night.unclearedStageChallenge = true;
  cleanupEthereal(ctx, state, events);
  emit(state, events, 'AttemptClosed', { outcome: a.outcome });
  state.pending.attempt = null;
  state.phase = { kind: 'night', beatsLeft: night.beatsRemaining, stage: night.stage };
  if (night.outcome) { endNight(ctx, state, events); return; }
  if (night.beatsRemaining <= 0) { overrun(ctx, state, events); return; }
  state.activeSeat = 'troupe';
  emit(state, events, 'NightActionOpened', { beatsRemaining: night.beatsRemaining });
}

/** Close a resolved Night action: overrun when no beats remain, else reopen the Night action window. Callers commit. */
function finishOrContinue(ctx: EngineContext, state: GameState, events: GameEvent[], _attempt: AttemptState | null): void {
  const night = state.night!;
  if (night.beatsRemaining <= 0) { overrun(ctx, state, events); }
  else { state.activeSeat = 'troupe'; emit(state, events, 'NightActionOpened', { beatsRemaining: night.beatsRemaining }); }
}

export function overrun(ctx: EngineContext, state: GameState, events: GameEvent[]): void {
  const night = state.night!;
  for (const id of night.party) {
    const c = state.players.troupe.creatures.find((x) => x.id === id);
    if (c) { c.fatigue = 'new'; emit(state, events, 'FatigueGained', { creatureId: c.id, source: 'overrun' }); }
  }
  for (const id of night.carried) {
    const grog = state.covenant.grogs.find((g) => g.id === id);
    if (grog) { state.covenant.grogs = state.covenant.grogs.filter((g) => g.id !== id); emit(state, events, 'CarriedGrogDestroyed', { grogId: id }); }
  }
  state.players.world.recordedPoints.push({ id: `pt-overrun-${state.tokenCounter++}`, source: 'overrun', amount: 1, awarded: false });
  emit(state, events, 'PointRecorded', { seat: 'world', source: 'overrun', amount: 1 });
  night.outcome = 'overrun';
  emit(state, events, 'EndeavourEnded', { outcome: 'overrun' });
  endNight(ctx, state, events);
}

export function endNight(ctx: EngineContext, state: GameState, events: GameEvent[]): void {
  emit(state, events, 'NightEnded', { outcome: state.night?.outcome });
  enterAftermath(ctx, state, events, false);
}



function handleNightActionReply(ctx: EngineContext, state: GameState, planId: string, targetId?: string): ReduceResult {
  const na = state.pending.nightAction!;
  const local = clone(state); const events: GameEvent[] = [];
  const troupe = local.players.troupe;
  const sitId = local.night!.targetSituationId;
  const preparedPlan = findPreparedPlan(troupe, planId, { viewer: 'troupe', situationId: sitId }) ?? (troupe.hand.includes(planId) ? undefined : findPreparedPlan(troupe, planId, { viewer: 'troupe' }));
  let replyCardId: string;
  // An identity already public (a revealed prepared Plan, or a revealed copy beside the hand) is not revealed again (DEC-ENGINE-23).
  const revealsIdentity = preparedPlan ? !preparedPlan.knownIdentity : !(troupe.revealedHand ?? []).includes(planId);
  if (preparedPlan) {
    if (preparedPlan.mode !== 'placed' || preparedPlan.situationId !== sitId) return fail(state, 'ILLEGAL_TARGET', 'That prepared Plan is not at the active Situation.');
    replyCardId = preparedPlan.cardId;
  } else {
    if (!troupe.hand.includes(planId)) return fail(state, 'ILLEGAL_TARGET', 'No such prepared Plan or hand card.');
    const handCard = cardOf(ctx, planId);
    if (String((handCard?.window as any)?.kind) !== 'reply') return fail(state, 'ILLEGAL_COMMAND', 'That Plan has no Reply window.');
    const cost = troupeHandReplyPrice(ctx, local, handCard);
    if (troupe.resources.supplies < cost) return fail(state, 'ILLEGAL_COMMAND', 'Cannot afford that Reply.');
    troupe.resources.supplies -= cost;
    if (cost) emit(local, events, 'SuppliesSpent', { seat: 'troupe', amount: cost });
    takeFromHandPublicly(troupe, planId);
    replyCardId = planId;
  }
  const card = cardOf(ctx, replyCardId);
  if (!nightActionWindowMatches(card, { kind: na.kind, ...(na.mode ? { mode: na.mode } : {}) })) return fail(state, 'ILLEGAL_COMMAND', 'That Plan does not reply to this action.');
  // Printed invocation conditions of the Night-action Replies.
  const person = troupe.creatures.find((c) => c.id === na.personId);
  for (const p of (card?.behaviour?.primitives ?? []) as any[]) {
    if (p.type === 'removeFatigue' && p.requiresFatigued && !person?.fatigue) return fail(state, 'ILLEGAL_COMMAND', 'The Regroup target has no Fatigue.');
    if (p.type === 'restoreEffort' && p.target === 'secondCommittedCreature') {
      const second = troupe.creatures.find((c) => c.id === targetId);
      const printedEffort = Number(cardOf(ctx, second?.definitionId ?? '')?.effort ?? second?.printedEffort ?? 0);
      if (!second || second.id === na.personId || !local.night!.party.includes(second.id) || printedEffort < 1) return fail(state, 'ILLEGAL_TARGET', 'Name a second committed creature with positive printed effort.');
    }
    if (p.type === 'reveal' && p.target === 'preparedPlan') {
      // Names Written Before Nightfall: a Plan must remain prepared face down here; name it.
      // The invoked Reply itself leaves as it is invoked, so it is not a Plan that "remains".
      const hidden = (['troupe', 'world'] as Seat[]).flatMap((seat) => local.players[seat].preparedPlans.filter((x) => x !== preparedPlan && x.mode === 'placed' && x.situationId === sitId && !x.knownIdentity));
      if (!hidden.length) return fail(state, 'ILLEGAL_COMMAND', 'No Plan remains prepared face down at the active Situation.');
      // "Name one such Plan when invoking" (manual ch. 13): the name is required and fixed (E2-08).
      if (!targetId || !(['troupe', 'world'] as Seat[]).some((seat) => { const x = findPreparedPlan(local.players[seat], targetId, { viewer: 'troupe', situationId: sitId }); return x && hidden.includes(x); })) {
        return fail(state, 'ILLEGAL_TARGET', 'Name a Plan prepared face down at the active Situation.');
      }
    }
  }
  if (preparedPlan) troupe.preparedPlans = troupe.preparedPlans.filter((p) => p !== preparedPlan);
  troupe.discard.push(replyCardId);
  local.pending.nightAction!.reply = { planId: replyCardId, ...(targetId ? { targetId } : {}) };
  emit(local, events, 'PlanInvoked', { planId: replyCardId, external: true });
  emit(local, events, 'ReplyInvoked', { planId: replyCardId });
  // The invocation is a Troupe reveal: resolve its Drives before paying and resolving the action.
  if (revealsIdentity) runCompulsoryChain(ctx, local, events, sitId, 'troupeReveal');
  resolveNightAction(ctx, local, events);
  return commit(local, events);
}

function resolveNightAction(ctx: EngineContext, state: GameState, events: GameEvent[]): void {
  const na = state.pending.nightAction!;
  const night = state.night!;
  const sit = state.situations.find((s) => s.id === night.targetSituationId)!;
  const person = state.players.troupe.creatures.find((c) => c.id === na.personId)!;
  const replyCard = na.reply ? cardOf(ctx, na.reply.planId) : undefined;
  const replyName = replyCard?.rulesName ?? '';
  if (na.kind === 'reconnoitre') {
    person.effort = (person.effort ?? 0) - 1;
    emit(state, events, 'EffortSpent', { creatureId: person.id, amount: 1 });
    emit(state, events, 'ReconnoitrePerformed', { personId: person.id, mode: na.mode });
    runCompulsoryChain(ctx, state, events, sit.id, 'reconnoitre');
    if (na.mode === 'intel') {
      state.players.troupe.resources.intelBySituation[sit.id] = Math.min(2, (state.players.troupe.resources.intelBySituation[sit.id] ?? 0) + 1);
      emit(state, events, 'IntelGained', { situationId: sit.id, intel: state.players.troupe.resources.intelBySituation[sit.id] });
    } else {
      // The declared item is fixed: if a Drive already revealed it, nothing further is revealed.
      const target = na.itemId ? revealTargetAt(state, sit, na.itemId) : undefined;
      if (target) applyReveal(ctx, state, events, sit, target);
    }
    if (replyName === 'Names Written Before Nightfall') {
      // Reveal the named Plan only if it is still prepared face down here; nothing otherwise.
      if (na.reply?.targetId) {
        for (const seat of ['troupe','world'] as Seat[]) {
          const plan = findPreparedPlan(state.players[seat], na.reply.targetId, { viewer: 'troupe', situationId: sit.id });
          if (plan && plan.mode === 'placed' && plan.situationId === sit.id && !plan.knownIdentity) {
            plan.knownIdentity = true; emit(state, events, 'ItemRevealed', { planId: plan.instanceId ?? plan.cardId, seat }); runCompulsoryChain(ctx, state, events, sit.id, 'troupeReveal'); break;
          }
        }
      }
    }
  } else {
    if (replyName === 'A Rest Before Dawn') person.fatigue = null;
    if (replyName === 'Take My Place at the Winch') {
      const second = state.players.troupe.creatures.find((c) => c.id === na.reply?.targetId && night.party.includes(c.id) && c.id !== person.id);
      if (second) { const cap = second.fatigue ? 1 : 2; second.effort = Math.max(second.effort ?? 0, Math.min(cap, (second.effort ?? 0) + 1)); emit(state, events, 'EffortRestored', { creatureId: second.id, effort: second.effort }); }
    }
    { const cap = person.fatigue ? 1 : 2; person.effort = Math.max(person.effort ?? 0, Math.min(cap, (person.effort ?? 0) + 1)); }
    emit(state, events, 'RegroupPerformed', { personId: person.id, effort: person.effort });
  }
  emit(state, events, 'ReplyResolved', { action: na.kind });
  state.pending.nightAction = null;
  finishOrContinue(ctx, state, events, null);
}
