/**
 * `legalCommands` (C3-6): coarse, truthful command descriptors for one seat.
 *
 * For every command type the seat could issue in the current phase/step, candidate payloads are
 * built from information the seat already has (its own hand and Plans, public pieces and Plan
 * handles, never an opponent's hidden identity) and probed through `reduce` on a log-less copy of
 * the state. A descriptor is `enabled` exactly when some candidate is accepted; that candidate is
 * returned as `input.example`. Otherwise `reason` carries the engine's own rejection message
 * (e.g. "Distil costs 2 Supplies.") or a short explanation when no candidate exists.
 *
 * Grouped types (one card, source or Plan per group) also list `input.options`: every group with an
 * accepted payload and its example, so a client can enable individual cards/sources.
 *
 * Parameterised types (a creature, Situation, stage/route, destination, profile, leader, capability
 * …) are additionally *enumerated* (`Spec.dims`): every candidate is probed and the descriptor lists
 * `input.dims` (the parameter keys a client picks), `input.payloads` (every accepted payload, as the
 * command's parameters without its `type`/`kind` wrapper) and `input.rejected` (`{ payload, reason }`
 * with the engine's own message). A client may then offer only legal values per picker and explain
 * a rejected combination before sending it. `input.payloadsComplete` is false when the probe budget
 * cut the enumeration short (a client must then not treat a missing value as illegal). Legality per
 * value comes from `reduce` alone — nothing here duplicates a rule. The probes are pure; nothing here
 * mutates `state`.
 */
import { reduce } from './reduce.ts';
import { effectFromCard } from './challenge.ts';
import type {
  Command, DayAction, EngineContext, GameState, LegalCommandDescriptor, PermanentRef, PhaseKind, PreparedPlan, ReduceResult, Seat, SituationState,
} from './types.ts';

const CAPS = ['lockwork', 'stealth', 'influence', 'force', 'lore', 'magic'];
const STAGES = ['approach', 'undertaking', 'securing'] as const;
const POS: Record<string, number> = { I: 1, II: 2, III: 3, IV: 4, V: 5 };
const PER_GROUP_LIMIT = 80;
/** Probe budget for one enumerated (`dims`) descriptor. */
const ENUM_LIMIT = 240;

interface Group { key: string; candidates: Command[] }
interface Spec {
  commandType: string;
  groups: Group[];
  /** Static, viewer-safe hints for the client (choices, counts, decision inputs). */
  input?: Record<string, unknown>;
  /** Reason when no candidate payload exists at all. */
  emptyReason?: string;
  rule?: string;
  /** Report the per-group options list. */
  listOptions?: boolean;
  /** Enumerate every candidate and report accepted/rejected payloads; these are the parameter keys a client picks. */
  dims?: string[];
}

const one = (key: string, candidates: Command[]): Group[] => [{ key, candidates }];
const uniq = <T>(xs: T[]): T[] => [...new Set(xs)];
const day = (action: DayAction): Command => ({ type: 'DayAction', action });
const live = (s: GameState) => s.situations.filter((x) => x.live);
const cardOf = (ctx: EngineContext, id: string) => ctx.data.findCard((c) => c.id === id);
const windowKind = (ctx: EngineContext, id: string) => String(((cardOf(ctx, id)?.window ?? {}) as any).kind ?? '');
const capsOf = (ctx: EngineContext, ref: PermanentRef) => ((cardOf(ctx, ref.definitionId)?.capabilities ?? []) as { capability: string; level: number }[]);
const planHandle = (p: PreparedPlan) => p.instanceId ?? p.cardId;

function zonePieces(sit: SituationState): PermanentRef[] {
  return [...(sit.zone.powerSlot ? [sit.zone.powerSlot] : []), ...sit.zone.support];
}
function worldPowers(s: GameState): PermanentRef[] {
  return [...s.situations.flatMap((x) => x.zone.powerSlot ? [x.zone.powerSlot] : []), ...s.reserve.filter((r) => r.kind === 'power')];
}
/** Face-down creatures and not-yet-known Plans placed at a Situation, by public handle. */
function hiddenItemsAt(s: GameState, sit: SituationState): string[] {
  const pieces = zonePieces(sit).filter((r) => r.face === 'down').map((r) => r.id);
  const plans = (['world', 'troupe'] as Seat[]).flatMap((seat) => s.players[seat].preparedPlans.filter((p) => p.mode === 'placed' && p.situationId === sit.id && !p.knownIdentity).map(planHandle));
  return [...pieces, ...plans];
}
function party(s: GameState): PermanentRef[] {
  return (s.night?.party ?? []).map((id) => s.players.troupe.creatures.find((c) => c.id === id)).filter((c): c is PermanentRef => Boolean(c));
}
function cross<T extends Record<string, unknown>>(dims: Record<string, unknown[]>): T[] {
  let out: Record<string, unknown>[] = [{}];
  for (const [key, values] of Object.entries(dims)) {
    if (!values.length) continue;
    const next: Record<string, unknown>[] = [];
    for (const base of out) for (const v of values) next.push(v === undefined ? { ...base } : { ...base, [key]: v });
    out = next;
  }
  return out as T[];
}

// ------------------------------------------------------------------ choice builders

/** Choice objects a Day-only Plan's printed primitives may need (Create/Enhance, reveals, moves). */
function dayPlanChoices(ctx: EngineContext, s: GameState, seat: Seat, cardId: string): Record<string, unknown>[] {
  const prims = ((cardOf(ctx, cardId)?.behaviour?.primitives ?? []) as any[]);
  const sits = live(s);
  const holdings = [...s.covenant.holdings, ...sits.flatMap((x) => x.zone.holding ? [x.zone.holding] : [])];
  const replacements = seat === 'troupe' && s.covenant.holdings.length >= 4
    ? s.covenant.holdings.filter((h) => h.controller === seat).map((h) => h.id) : [undefined];
  const out: Record<string, unknown>[] = [{}];
  for (const p of prims) {
    if (p.type === 'createHolding') {
      const names = Array.isArray(p.choice) ? p.choice : [undefined];
      const zones = p.destination === 'covenant' ? [undefined] : sits.filter((x) => !x.zone.holding).map((x) => x.id);
      out.push(...cross({ mode: ['create'], holdingName: names, situationId: zones, discardHoldingId: p.destination === 'covenant' ? replacements : [undefined] }));
    } else if (p.type === 'enhanceHolding') {
      out.push(...cross({ mode: ['enhance'], holdingId: holdings.map((h) => h.id), capability: [undefined, ...CAPS] }));
    } else if (p.type === 'gainHolding') {
      out.push(...cross({ holdingName: (p.choice ?? []) as string[], discardHoldingId: replacements }));
    } else if (p.type === 'discardCards') {
      const count = Number(p.count ?? 1);
      const hand = [...s.players[seat].hand];
      hand.splice(hand.indexOf(cardId), 1);
      if (hand.length >= count) out.push({ discardCardIds: hand.slice(0, count) });
    } else if (p.type === 'reveal') {
      const count = Number(p.count ?? 1);
      const bySit = sits.map((x) => hiddenItemsAt(s, x)).filter((xs) => xs.length);
      if (count === 1) out.push(...bySit.flat().map((id) => ({ targetIds: [id] })));
      else for (let i = 0; i < bySit.length; i++) for (let j = i + 1; j < bySit.length; j++) out.push({ targetIds: [bySit[i]![0], bySit[j]![0]] });
    } else if (p.type === 'movePower') {
      const powers = sits.flatMap((x) => x.zone.powerSlot ? [x.zone.powerSlot.id] : []);
      out.push(...cross({ powerId: powers, situationId: sits.filter((x) => !x.zone.powerSlot).map((x) => x.id) }));
    } else if (p.type === 'movePreparedPlan') {
      const plans = (['troupe', 'world'] as Seat[]).flatMap((x) => s.players[x].preparedPlans.filter((pl) => pl.mode === 'placed')).map(planHandle);
      out.push(...cross({ planId: plans, situationId: sits.map((x) => x.id) }));
    }
  }
  // Prefer an example that actually gains/enhances the holding; the empty choice may decline a full-covenant gain.
  return replacements[0] !== undefined && prims.some((p) => p.type === 'gainHolding' || (p.type === 'createHolding' && p.destination === 'covenant'))
    ? [...out.slice(1), out[0]!] : out;
}

/** Choice objects for one World intervention source, from its printed effect. */
function interventionChoices(ctx: EngineContext, s: GameState, kind: string, definitionId: string | undefined): Record<string, unknown>[] {
  const a = s.pending.attempt!;
  const sit = s.situations.find((x) => x.id === a.situationId);
  const reqCaps = uniq((a.requirements?.length ? a.requirements : declaredClauses(ctx, s)).map((c) => c.capability));
  const targets = [...(s.night?.party ?? []), ...(s.night?.carried ?? [])];
  if (kind === 'complicate' || kind === 'worldGrog') return reqCaps.map((capability) => ({ capability }));
  const eff = definitionId ? effectFromCard(ctx, definitionId) : undefined;
  if (!eff) return [{}];
  const dims: Record<string, unknown[]> = {};
  const needsCap = eff.requiresRaiseChoice || (eff.suppress && !eff.suppress.capability) || eff.restrictAssistant?.capability !== undefined;
  if (needsCap) dims.capability = uniq([...(eff.raiseChoices ?? []), ...reqCaps]);
  if (eff.stun || eff.suppress || (eff.restrictAssistant && !eff.restrictAssistant.capability)) dims.targetId = targets;
  if (eff.replace) { dims.replaceCapability = reqCaps; dims.newCapability = CAPS.filter((c) => !reqCaps.includes(c)); }
  if (eff.contain) dims.powerId = s.situations.filter((x) => x.live && x.id !== sit?.id && (x.zone.powerSlot?.strain ?? 0) > 0).map((x) => x.zone.powerSlot!.id);
  if (Object.values(eff.forcedOptionMap).some((list) => JSON.stringify(list).includes('advanceSituation'))) {
    dims.situationId = s.situations.filter((x) => x.live && x.id !== sit?.id && x.position < (POS[ctx.data.getSituation(x.definitionId).finalPosition] ?? 4)).map((x) => x.id);
  }
  let out = cross(dims);
  if (eff.exchangeLevels) {
    const pairs: Record<string, unknown>[] = [];
    for (const f of reqCaps) for (const g of reqCaps) if (f !== g) pairs.push({ firstCapability: f, secondCapability: g });
    out = out.flatMap((o) => pairs.map((p) => ({ ...o, ...p })));
  }
  if (kind === 'specialist') out = out.flatMap((o) => [o, { ...o, alternate: false }]);
  return out.length ? out : [{}];
}

/** The declared route (or anchor) of the pending attempt, before any modifier. */
function declaredClauses(ctx: EngineContext, s: GameState): { capability: string; level: number }[] {
  const a = s.pending.attempt!;
  if (a.kind === 'anchor') {
    if (a.anchorPair) return [{ capability: a.anchorPair.a, level: 1 }, { capability: a.anchorPair.b, level: 1 }];
    const target = s.situations.flatMap(zonePieces).find((r) => r.id === a.anchorTargetId);
    return ((target ? cardOf(ctx, target.definitionId)?.anchor : undefined) ?? []) as { capability: string; level: number }[];
  }
  const sit = s.situations.find((x) => x.id === a.situationId);
  const panel = sit ? ctx.data.getSituation(sit.definitionId).positions[sit.position - 1] : undefined;
  return panel ? panel.routes[a.stage][a.routeId ?? 'A'].capabilities : [];
}

// ------------------------------------------------------------------ per-phase specs

function daySpecs(ctx: EngineContext, s: GameState, seat: Seat): Spec[] {
  const p = s.players[seat];
  const sits = live(s);
  const hand = uniq(p.hand);
  const specs: Spec[] = [{ commandType: 'Pass', groups: one('pass', [{ type: 'Pass' }]), rule: 'CORE-030' }];
  const d = (kind: DayAction['kind'], groups: Group[], extra: Partial<Spec> = {}) => specs.push({ commandType: `DayAction:${kind}`, groups, ...extra });
  d('GainSupplies', one('gain', [day({ kind: 'GainSupplies' })]));
  d('DrawCard', one('draw', [day({ kind: 'DrawCard' })]));
  const preparable = hand.filter((id) => ['reply', 'intervention'].includes(windowKind(ctx, id)));
  d('PreparePlan', preparable.map((cardId) => ({ key: cardId, candidates: sits.map((x) => day({ kind: 'PreparePlan', cardId, situationId: x.id })) })), { listOptions: true, dims: ['cardId', 'situationId'], input: { situations: sits.map((x) => x.id) }, emptyReason: 'No Plan in hand with a Night window.' });
  d('ReclaimPlan', p.preparedPlans.map((pl) => ({ key: planHandle(pl), candidates: [day({ kind: 'ReclaimPlan', planId: planHandle(pl) })] })), { listOptions: true, emptyReason: 'You have no prepared Plan.' });
  const dayPlans = hand.filter((id) => ['dayOnly', 'dayAction'].includes(windowKind(ctx, id)));
  d('PlayDayPlan', dayPlans.map((cardId) => ({ key: cardId, candidates: dayPlanChoices(ctx, s, seat, cardId).map((choices) => day({ kind: 'PlayDayPlan', cardId, choices })) })), { listOptions: true, emptyReason: 'No Day-only Plan in hand.' });
  const deployable = hand.filter((id) => ['tool', 'worldPower', 'attachedPermanent'].includes(String(cardOf(ctx, id)?.family)));
  d('DeployCard', deployable.map((cardId) => {
    const c = cardOf(ctx, cardId)!;
    let candidates: Command[];
    if (c.family === 'tool') candidates = [day({ kind: 'DeployCard', cardId })];
    else if (c.family === 'worldPower') candidates = sits.flatMap((x) => [day({ kind: 'DeployCard', cardId, situationId: x.id }), day({ kind: 'DeployCard', cardId, situationId: x.id, faceDown: true })]);
    else if (String((c as any).host ?? '').includes('Situation')) candidates = sits.map((x) => day({ kind: 'DeployCard', cardId, targetId: x.id }));
    else candidates = sits.flatMap(zonePieces).filter((r) => r.face === 'up').map((r) => day({ kind: 'DeployCard', cardId, targetId: r.id }));
    return { key: cardId, candidates };
  }), { listOptions: true, dims: ['cardId', 'situationId', 'targetId', 'faceDown'], emptyReason: 'No deployable card in hand.' });
  const ownHoldings = seat === 'troupe' ? s.covenant.holdings.filter((h) => h.controller === 'troupe') : sits.flatMap((x) => x.zone.holding && x.zone.holding.controller === 'world' ? [x.zone.holding] : []);
  d('HireGrog', ownHoldings.map((h) => ({ key: h.id, candidates: [day({ kind: 'HireGrog', holdingId: h.id })] })), { listOptions: true, emptyReason: 'You control no holding to Hire from.' });
  if (seat === 'troupe') {
    const creatures = p.creatures;
    const withEffort = creatures.filter((c) => (c.effort ?? 0) >= 1);
    const scout = withEffort[0];
    // Creatures with effort first; the rest are probed too so a spent pick carries the engine's reason.
    const byEffort = [...withEffort, ...creatures.filter((c) => !withEffort.includes(c))];
    d('Reconnoitre', one('reconnoitre', byEffort.flatMap((c) => sits.flatMap((x) => (['intel', 'reveal'] as const).map((mode) => day({ kind: 'Reconnoitre', creatureId: c.id, situationId: x.id, mode }))))), { dims: ['creatureId', 'situationId', 'mode'], emptyReason: 'No creature has available effort.' });
    // Every creature is probed (Magic holders first) so a non-Magic pick gets the engine's own reason.
    const distillers = withEffort.filter((c) => capsOf(ctx, c).some((x) => x.capability === 'magic'));
    const distilOrder = [...distillers, ...creatures.filter((c) => !distillers.includes(c))];
    d('Distil', one('distil', distilOrder.map((c) => day({ kind: 'Distil', creatureId: c.id }))), { dims: ['creatureId'], emptyReason: 'No creature with Magic has available effort.' });
    d('Rest', one('rest', creatures.map((c) => day({ kind: 'Rest', creatureId: c.id }))), { dims: ['creatureId'] });
    const dispersible = [...s.situations.flatMap((x) => [...x.zone.support, ...x.attached]), ...s.reserve].filter((r) => r.kind === 'specialist' || r.kind === 'grog' || r.kind === 'attachedPermanent');
    d('Disperse', one('disperse', dispersible.flatMap((r) => byEffort.map((c) => day({ kind: 'Disperse', targetId: r.id, creatureId: c.id })))), { dims: ['creatureId', 'targetId'], emptyReason: scout ? 'No World specialist, grog or attachment to Disperse.' : 'No creature has available effort.' });
  } else {
    d('SteerSituation', one('steer', sits.map((x) => day({ kind: 'SteerSituation', situationId: x.id }))), { dims: ['situationId'], emptyReason: 'No live Situation above I.' });
    d('IntroduceSituation', one('introduce', s.queue.slice(0, 2).map((q) => day({ kind: 'IntroduceSituation', queueCardId: q }))), { dims: ['queueCardId'], emptyReason: 'The queue is empty.' });
    const movable = [...s.situations.flatMap(zonePieces), ...s.reserve].filter((r) => (r.kind === 'power' || r.kind === 'specialist') && r.controller === 'world');
    d('RelocatePiece', movable.map((r) => ({ key: r.id, candidates: sits.map((x) => day({ kind: 'RelocatePiece', pieceId: r.id, destinationSituationId: x.id })) })), { listOptions: true, dims: ['pieceId', 'destinationSituationId'], emptyReason: 'No power or specialist to Relocate.' });
    d('ContainPower', one('contain', worldPowers(s).map((r) => day({ kind: 'ContainPower', powerId: r.id }))), { dims: ['powerId'], emptyReason: 'No power has Strain.' });
    d('DemobilisePower', one('demobilise', worldPowers(s).map((r) => day({ kind: 'DemobilisePower', powerId: r.id }))), { dims: ['powerId'], emptyReason: 'No power at Strain 0.' });
    const profiles = ctx.data.cardsByFamily('specialist').filter((c) => c.countsToward !== 'moduleOnly' && !(c as any).moduleOnly);
    d('RecruitSpecialist', one('recruit', sits.filter((x) => x.zone.holding?.controller === 'world').flatMap((x) => profiles.map((profile) => day({ kind: 'RecruitSpecialist', situationId: x.id, profileId: profile.id, faceDown: false })))), { dims: ['situationId', 'profileId'], emptyReason: 'No live Situation has a World holding.', input: { profiles: ctx.data.cardsByFamily('specialist').filter((c) => c.countsToward !== 'moduleOnly').map((c) => c.id) } });
    d('SealRoute', one('seal', sits.flatMap((x) => STAGES.flatMap((stage) => (['A', 'B'] as const).map((route) => day({ kind: 'SealRoute', situationId: x.id, stage, route }))))), { dims: ['situationId', 'stage', 'route'], emptyReason: 'No live Situation.' });
  }
  if (seat === 'troupe') specs.push(spendIntelSpec(s, sits));
  return specs;
}

function spendIntelSpec(s: GameState, sits: SituationState[]): Spec {
  const candidates: Command[] = [];
  for (const x of sits) {
    if ((s.players.troupe.resources.intelBySituation[x.id] ?? 0) < 1) continue;
    for (const itemId of hiddenItemsAt(s, x)) candidates.push({ type: 'SpendIntel', situationId: x.id, itemId });
  }
  return { commandType: 'SpendIntel', groups: one('intel', candidates), emptyReason: 'No Intel at a Situation with a face-down item.' };
}

function nightSpecs(ctx: EngineContext, s: GameState, seat: Seat): Spec[] {
  const a = s.pending.attempt;
  const sit = s.night ? s.situations.find((x) => x.id === s.night!.targetSituationId) : undefined;
  const crew = party(s);
  if (s.pending.nightAction) {
    if (seat !== 'troupe') return [];
    const handReplies = uniq(s.players.troupe.hand.filter((id) => windowKind(ctx, id) === 'reply'));
    const prepared = s.players.troupe.preparedPlans.filter((p) => p.mode === 'placed' && p.situationId === sit?.id).map(planHandle);
    const targets = [undefined, ...crew.map((c) => c.id), ...(sit ? hiddenItemsAt(s, sit) : [])];
    return [
      { commandType: 'InvokeReply', groups: [...handReplies, ...prepared].map((planId) => ({ key: planId, candidates: targets.map((targetId) => ({ type: 'InvokeReply', planId, ...(targetId ? { targetId } : {}) }) as Command) })), listOptions: true, emptyReason: 'No Plan can Reply to this action.' },
      { commandType: 'DeclineReply', groups: one('decline', [{ type: 'DeclineReply' }]) },
    ];
  }
  if (!a) {
    if (seat !== 'troupe' || !sit) return [];
    const leaders = crew.map((c) => c.id);
    const anchorTargets = zonePieces(sit).filter((r) => r.face === 'up');
    return [
      { commandType: 'NightAction:Challenge', groups: one('challenge', cross<{ route: 'A' | 'B'; leaderId: string }>({ route: ['A', 'B'], leaderId: leaders }).map((x) => ({ type: 'NightAction', action: { kind: 'Challenge', ...x } }) as Command)), dims: ['route', 'leaderId'], emptyReason: 'No open route or eligible leader.' },
      { commandType: 'NightAction:Reconnoitre', groups: one('reconnoitre', s.players.troupe.creatures.filter((c) => (c.effort ?? 0) >= 1).flatMap((c) => (['intel', 'reveal'] as const).map((mode) => ({ type: 'NightAction', action: { kind: 'Reconnoitre', personId: c.id, mode } }) as Command))), dims: ['personId', 'mode'], emptyReason: 'No person has available effort.' },
      { commandType: 'NightAction:Regroup', groups: one('regroup', leaders.map((personId) => ({ type: 'NightAction', action: { kind: 'Regroup', personId } }) as Command)), dims: ['personId'] },
      { commandType: 'NightAction:WorkAnchor', groups: anchorTargets.map((r) => ({ key: r.id, candidates: leaders.map((leaderId) => ({ type: 'NightAction', action: { kind: 'WorkAnchor', targetId: r.id, leaderId, ...(r.kind === 'grog' ? { grogPair: { a: 'lore', b: 'influence' } } : {}) } }) as Command) })), listOptions: true, dims: ['targetId', 'leaderId'], emptyReason: 'No face-up creature with an anchor here.' },
      { commandType: 'NightAction:Withdraw', groups: one('withdraw', [...leaders.map((personId) => ({ type: 'NightAction', action: { kind: 'Withdraw', personId } }) as Command), { type: 'NightAction', action: { kind: 'Withdraw' } } as Command]), dims: ['personId'] },
    ];
  }
  if (a.step === '1b') return seat === 'troupe' && sit ? [{ commandType: 'FinishStep1bIntel', groups: one('finish', [{ type: 'FinishStep1bIntel' }]) }, spendIntelSpec(s, [sit])] : [];
  if (a.step === 2) {
    if (seat !== 'world' || !sit) return [];
    const world = s.players.world;
    const sources: { kind: 'power' | 'specialist' | 'worldGrog' | 'preparedPlan' | 'handPlan' | 'complicate'; id: string; def?: string }[] = [];
    if (sit.zone.powerSlot) sources.push({ kind: 'power', id: sit.zone.powerSlot.id, def: sit.zone.powerSlot.definitionId });
    for (const r of sit.zone.support) if (r.kind === 'specialist' || r.kind === 'grog') sources.push({ kind: r.kind === 'grog' ? 'worldGrog' : 'specialist', id: r.id, def: r.definitionId });
    for (const p of world.preparedPlans.filter((x) => x.mode === 'placed' && x.situationId === sit.id)) sources.push({ kind: 'preparedPlan', id: planHandle(p), def: p.cardId });
    for (const id of uniq(world.hand.filter((c) => windowKind(ctx, c) === 'intervention'))) sources.push({ kind: 'handPlan', id, def: id });
    sources.push({ kind: 'complicate', id: 'complicate' });
    const groups = sources.map((src) => {
      const payments: ('safe' | 'overdrive' | undefined)[] = src.kind === 'power' ? ['safe', 'overdrive'] : [undefined];
      const choices = interventionChoices(ctx, s, src.kind, src.def);
      return { key: `${src.kind}:${src.id}`, candidates: payments.flatMap((payment) => choices.map((c) => ({ type: 'DeclareIntervention', sourceKind: src.kind, sourceId: src.id, ...(payment ? { payment } : {}), choices: c }) as Command)) };
    });
    // The Supply price of each hand Plan as the engine charges it right now (printed cost, hand-play
    // surcharge, live Plan Cheap/Costly — DEC-ENGINE-28), read from a dry run with ample Supplies so an
    // unaffordable Plan still shows its real price.
    const prices: Record<string, number> = {};
    for (const g of groups.filter((x) => x.key.startsWith('handPlan:'))) {
      const paid = dryRunSupplyPrice(ctx, s, 'world', g.candidates);
      if (paid !== undefined) prices[g.key] = paid;
    }
    return [
      { commandType: 'DeclineIntervention', groups: one('decline', [{ type: 'DeclineIntervention' }]) },
      { commandType: 'DeclareIntervention', listOptions: true, emptyReason: 'No intervention source.', groups, input: { prices } },
    ];
  }
  if (a.step === '2b') return seat === 'troupe' ? [{ commandType: 'ResolveForcedChoice', groups: (a.intervention?.forcedOptions ?? []).map((option) => ({ key: option, candidates: [{ type: 'ResolveForcedChoice', option }] })), listOptions: true }] : [];
  if (a.step === 3) {
    if (seat !== 'troupe') return [];
    const handReplies = uniq(s.players.troupe.hand.filter((id) => windowKind(ctx, id) === 'reply'));
    const prepared = s.players.troupe.preparedPlans.filter((p) => p.mode === 'placed' && p.situationId === a.situationId).map(planHandle);
    return [
      { commandType: 'InvokeReply', groups: [...handReplies, ...prepared].map((planId) => ({ key: planId, candidates: [{ type: 'InvokeReply', planId }] })), listOptions: true, emptyReason: 'No Plan can Reply to this attempt.' },
      { commandType: 'DeclineReply', groups: one('decline', [{ type: 'DeclineReply' }]) },
    ];
  }
  if (a.step === 5) {
    if (seat !== 'troupe') return [];
    const leader = s.players.troupe.creatures.find((c) => c.id === a.leaderId);
    // Only a capability matching a current clause may be contributed; the leader may also
    // contribute nothing (an omitted `leaderCapability`, DEC-ENGINE-26).
    const reqCaps = new Set((a.requirements ?? []).map((c) => c.capability));
    const leaderCaps = leader ? capsOf(ctx, leader).filter((c) => c.level > 0 && reqCaps.has(c.capability)).map((c) => c.capability) : [];
    const answerCaps = a.reply?.mode === 'satisfy' ? (a.requirements ?? []).map((c) => c.capability) : [];
    const answer = a.reply?.mode === 'satisfy' ? answerCaps : [undefined];
    // Hints list only sources with an allocation the engine accepts (a capability matching a
    // current clause, DEC-ENGINE-26): dry-run each with the leader contributing nothing; an
    // omitted source capability defaults to the first matching one.
    const allocates = (extra: Record<string, string>) => uniq(answer).some((ans) => probe(ctx, s, { type: 'AllocateSources', ...extra, ...(ans ? { clauseAnswerCapability: ans } : {}) } as Command, seat).ok);
    const assistants = crew.filter((c) => c.id !== a.leaderId && (c.effort ?? 0) >= 1 && !c.stunned).map((c) => c.id).filter((id) => allocates({ assistantId: id }));
    const replyHoldsSlot = Boolean(a.reply?.invoked && !a.reply.cancelled && (a.reply.mode === 'contribute' || a.reply.mode === 'satisfy'));
    const usable = (id: string) => { const piece = s.equipment.find((t) => t.id === id) ?? s.covenant.grogs.find((g) => g.id === id); return Boolean(piece && !piece.used && !piece.stunned); };
    // A contribution or clause-answer Reply occupies the one external slot.
    const externals = (replyHoldsSlot ? [a.reply!.planId] : (s.night?.carried ?? []).filter(usable)).filter((id) => allocates({ externalId: id }));
    // Assistant options: none, or each eligible assistant with each printed capability (reduce decides which match).
    const assistantOpts: Record<string, unknown>[] = [{}, ...assistants.flatMap((id) => {
      const ref = crew.find((c) => c.id === id);
      return (ref ? uniq(capsOf(ctx, ref).map((c) => c.capability)) : []).map((assistantCapability) => ({ assistantId: id, assistantCapability }));
    })];
    // Per-source capabilities the engine accepts (each dry-run with the leader contributing nothing):
    // pickers offer only these, never a capability that matches no current clause (DEC-ENGINE-26).
    const assistantCapabilities: Record<string, string[]> = {};
    for (const id of assistants) {
      const ref = crew.find((c) => c.id === id);
      assistantCapabilities[id] = (ref ? uniq(capsOf(ctx, ref).map((c) => c.capability)) : []).filter((assistantCapability) => allocates({ assistantId: id, assistantCapability }));
    }
    const externalCapabilities: Record<string, string[]> = {};
    for (const id of externals) externalCapabilities[id] = CAPS.filter((externalCapability) => allocates({ externalId: id, externalCapability }));
    // `leaderCapability: undefined` is the "leader contributes nothing" candidate (DEC-ENGINE-26).
    const base = cross<{ leaderCapability?: string; clauseAnswerCapability?: string }>({ leaderCapability: [...leaderCaps, undefined], clauseAnswerCapability: uniq(answer) });
    return [{
      commandType: 'AllocateSources',
      dims: ['leaderCapability', 'clauseAnswerCapability', 'assistantId', 'assistantCapability'],
      groups: one('allocate', base.flatMap((x) => assistantOpts.map((y) => ({ type: 'AllocateSources', ...x, ...y }) as Command))),
      input: { leaderId: a.leaderId, leaderCapabilities: leaderCaps, leaderMayContributeNothing: true, assistants, externals, assistantCapabilities, externalCapabilities, requirements: a.requirements, clauseAnswer: a.reply?.mode === 'satisfy', ...(a.reply?.mode === 'satisfy' ? { clauseAnswerCapabilities: answerCaps } : {}) },
    }];
  }
  if (a.step === 7) return seat === 'troupe' ? [{ commandType: 'ConcedeOrFail', groups: [{ key: 'concede', candidates: [{ type: 'ConcedeOrFail', choice: 'concede' }] }, { key: 'fail', candidates: [{ type: 'ConcedeOrFail', choice: 'fail' }] }], listOptions: true }] : [];
  return [];
}

function aftermathSpecs(ctx: EngineContext, s: GameState, seat: Seat): Spec[] {
  const am = s.aftermath;
  if (!am) return [];
  const decision = am.decision;
  if (!decision) {
    if (am.step !== 1 || seat !== 'world') return [];
    return [
      { commandType: 'AftermathChoice:discharge', groups: one('discharge', worldPowers(s).filter((r) => (r.strain ?? 0) > 0).map((r) => ({ type: 'AftermathChoice', choice: { kind: 'discharge', powerId: r.id } }) as Command)), emptyReason: 'No power has Strain.', input: { responses: s.players.world.resources.responses } },
      { commandType: 'AftermathChoice:endStep1', groups: one('end', [{ type: 'AftermathChoice', choice: { kind: 'endStep1' } }]) },
    ];
  }
  const owner: Seat = decision.kind === 'troupeReward' ? 'troupe' : 'world';
  if (seat !== owner) return [];
  if (decision.kind === 'troupeReward') {
    return [{ commandType: 'AftermathChoice:troupeReward', groups: one('reward', [...decision.holdingIds.map((discardHoldingId) => ({ type: 'AftermathChoice', choice: { kind: 'troupeReward', discardHoldingId } }) as Command), { type: 'AftermathChoice', choice: { kind: 'troupeReward' } }]), input: { rewardDefinitionId: decision.rewardDefinitionId, holdingIds: decision.holdingIds, mayDecline: true } }];
  }
  if (decision.kind === 'worldRewards') {
    const free = live(s).filter((x) => !x.zone.holding).map((x) => x.id);
    const placements = decision.rewards.map((definitionId, i) => ({ definitionId, situationId: free[i] ?? null }));
    return [{ commandType: 'AftermathChoice:worldRewards', groups: one('rewards', [{ type: 'AftermathChoice', choice: { kind: 'worldRewards', placements } }]), input: { rewards: decision.rewards, freeSituations: free, reserveAllowed: Math.max(0, decision.rewards.length - free.length) } }];
  }
  if (decision.kind === 'cap') {
    const all = decision.candidates;
    let best = 0; let bestMask = 0;
    for (let mask = 0; mask < 1 << all.length; mask++) {
      let sum = 0;
      for (let i = 0; i < all.length; i++) if (mask & (1 << i)) sum += all[i]!.amount;
      if (sum <= decision.cap && sum > best) { best = sum; bestMask = mask; }
    }
    const pointIds = all.filter((_, i) => bestMask & (1 << i)).map((c) => c.id);
    return [{ commandType: 'AftermathChoice:cap', groups: one('cap', [{ type: 'AftermathChoice', choice: { kind: 'cap', pointIds } }]), input: { candidates: all, cap: decision.cap, requiredTotal: best } }];
  }
  return [{ commandType: 'AftermathChoice:sacrifice', groups: one('sacrifice', [{ type: 'AftermathChoice', choice: { kind: 'sacrifice', situationIds: decision.situations.slice(0, decision.count) } }]), input: { count: decision.count, situations: decision.situations } }];
}

function dawnSpecs(ctx: EngineContext, s: GameState, seat: Seat): Spec[] {
  if (s.phase.stage === 'refill') {
    if (seat !== 'world') return [];
    return [{ commandType: 'ChooseDawnRefill', groups: one('refill', s.queue.slice(0, 2).map((queueCardId) => ({ type: 'ChooseDawnRefill', queueCardId }) as Command)), input: { choices: s.queue.slice(0, 2) } }];
  }
  const rec = s.pending.recovery;
  if (s.phase.stage !== 'recovery' || !rec) return [];
  const sits = live(s).map((x) => x.id);
  const specs: Spec[] = [];
  if (seat === 'world' && !rec.placed) {
    specs.push({ commandType: 'PlaceReservedPermanents', groups: one('place', [{ type: 'PlaceReservedPermanents', assignments: s.reserve.map((r) => ({ permanentId: r.id, situationId: null })) }]), input: { reserved: s.reserve.map((r) => ({ permanentId: r.id, kind: r.kind, ...(r.face === 'up' || r.controller === seat ? { definitionId: r.definitionId } : {}) })), situations: sits } });
  }
  if (rec.placed && rec.plans[seat] === null) {
    const unbound = s.players[seat].preparedPlans.filter((p) => p.mode === 'unbound').map(planHandle);
    specs.push({ commandType: 'RecoveryPlanDestinations', groups: one('plans', [{ type: 'RecoveryPlanDestinations', assignments: unbound.map((planId) => ({ planId, situationId: null })) }]), input: { plans: unbound, situations: sits } });
  }
  return specs;
}

function setupSpecs(ctx: EngineContext, s: GameState, seat: Seat): Spec[] {
  if (seat !== 'world') return [];
  const left = s.pending.setup?.placementsLeft ?? 0;
  const profiles = ctx.data.cardsByFamily('specialist').filter((c) => c.countsToward !== 'moduleOnly' && !(c as any).moduleOnly).map((c) => c.id);
  return [
    { commandType: 'PlaceOpeningSpecialist', rule: 'CORE-002', groups: one('place', left > 0 && profiles[0] ? s.situations.map((x) => ({ type: 'PlaceOpeningSpecialist', situationId: x.id, profileId: profiles[0]!, face: 'up' }) as Command) : []), emptyReason: 'No opening placements remain.', input: { profiles, situations: s.situations.map((x) => x.id), placementsLeft: left } },
    { commandType: 'FinishOpeningPlacement', rule: 'CORE-003', groups: one('finish', [{ type: 'FinishOpeningPlacement' }]) },
  ];
}

// ------------------------------------------------------------------ evaluation

function probe(ctx: EngineContext, state: GameState, command: Command, seat: Seat): ReduceResult {
  // Probe on a shallow copy without the log: handlers clone their input, so this keeps each probe
  // cheap and never touches the caller's state.
  return reduce(ctx, { ...state, log: { seq: state.log.seq, events: [] } }, command, seat);
}

/** A command's parameters without its `type` / `kind` wrapper (the shape of `input.payloads`). */
export function payloadOf(command: Command): Record<string, unknown> {
  const c = command as any;
  const inner = c.type === 'DayAction' || c.type === 'NightAction' ? c.action : c.type === 'AftermathChoice' ? c.choice : c;
  const { type: _t, kind: _k, ...rest } = inner;
  return rest;
}

/** Inverse of `payloadOf` for a descriptor key (`DayAction:SealRoute` + payload → command). */
export function commandFromPayload(commandType: string, payload: Record<string, unknown>): Command {
  const [type, kind] = commandType.split(':');
  if (type === 'DayAction') return { type, action: { kind, ...payload } } as unknown as Command;
  if (type === 'NightAction') return { type, action: { kind, ...payload } } as unknown as Command;
  if (type === 'AftermathChoice') return { type, choice: { kind, ...payload } } as unknown as Command;
  return { type, ...payload } as unknown as Command;
}

/** Supplies the engine would charge `seat` for the first accepted candidate, probed with ample Supplies. */
function dryRunSupplyPrice(ctx: EngineContext, state: GameState, seat: Seat, candidates: Command[]): number | undefined {
  const p = state.players[seat];
  const rich: GameState = { ...state, players: { ...state.players, [seat]: { ...p, resources: { ...p.resources, supplies: p.resources.supplies + 99 } } } };
  for (const command of candidates.slice(0, PER_GROUP_LIMIT)) {
    const r = probe(ctx, rich, command, seat);
    if (r.ok) return r.events.filter((e) => e.type === 'SuppliesSpent' && (e.payload as any)?.seat === seat && !(e.payload as any)?.source).reduce((n, e) => n + Number((e.payload as any).amount ?? 0), 0);
  }
  return undefined;
}

function evaluate(ctx: EngineContext, state: GameState, seat: Seat, spec: Spec, phase: PhaseKind): LegalCommandDescriptor {
  const options: { key: string; example: Command }[] = [];
  const payloads: Record<string, unknown>[] = [];
  const rejected: { payload: Record<string, unknown>; reason: string }[] = [];
  const enumerate = Boolean(spec.dims);
  let probes = 0;
  let complete = true;
  let firstError: string | undefined;
  let ruleError: string | undefined;
  const record = (command: Command, r: ReduceResult) => {
    if (r.ok) { if (enumerate) payloads.push(payloadOf(command)); return; }
    firstError ??= r.error.message;
    if (r.error.code !== 'ILLEGAL_TARGET') ruleError ??= r.error.message;
    if (enumerate) rejected.push({ payload: payloadOf(command), reason: r.error.message });
  };
  // Phase 1 — options: every group is probed until its first accepted candidate (up to
  // PER_GROUP_LIMIT), outside the enumeration budget, so `options`/`enabled` never depend on it.
  const resumeAt: number[] = [];
  for (const group of spec.groups) {
    let next = 0;
    const head = group.candidates.slice(0, PER_GROUP_LIMIT);
    for (; next < head.length; next++) {
      const command = head[next]!;
      const r = probe(ctx, state, command, seat);
      record(command, r);
      if (r.ok) { options.push({ key: group.key, example: command }); next++; break; }
    }
    resumeAt.push(next);
    if (options.length && !spec.listOptions && !enumerate) break;
  }
  // Phase 2 — enumeration: the remaining candidates of every group, within ENUM_LIMIT probes.
  if (enumerate) {
    spec.groups.forEach((group, g) => {
      for (let i = resumeAt[g] ?? 0; i < group.candidates.length; i++) {
        if (probes >= ENUM_LIMIT) { complete = false; return; }
        probes++;
        const command = group.candidates[i]!;
        record(command, probe(ctx, state, command, seat));
      }
    });
  }
  const enabled = options.length > 0;
  const reason = enabled ? undefined : (ruleError ?? firstError ?? spec.emptyReason ?? 'No legal choice.');
  const input: Record<string, unknown> = { ...(spec.input ?? {}) };
  if (enabled) input.example = options[0]!.example;
  if (spec.listOptions) input.options = options;
  if (enumerate && enabled) Object.assign(input, { dims: spec.dims, payloads, rejected, payloadsComplete: complete });
  return {
    commandType: spec.commandType, phase, actor: seat, enabled,
    ...(reason ? { reason, disabledReason: reason } : {}),
    ...(spec.rule ? { rule: spec.rule } : {}),
    ...(Object.keys(input).length ? { input } : {}),
  };
}

const WAIT = 'Wait for your turn.';
const TROUPE_DAY = ['GainSupplies', 'DrawCard', 'PreparePlan', 'ReclaimPlan', 'PlayDayPlan', 'DeployCard', 'HireGrog', 'Reconnoitre', 'Distil', 'Rest', 'Disperse'];
const WORLD_DAY = ['GainSupplies', 'DrawCard', 'PreparePlan', 'ReclaimPlan', 'PlayDayPlan', 'DeployCard', 'HireGrog', 'SteerSituation', 'IntroduceSituation', 'RelocatePiece', 'ContainPower', 'DemobilisePower', 'RecruitSpecialist', 'SealRoute'];

/** Seat- and phase-correct command descriptors; see the module comment. */
export function legalCommands(ctx: EngineContext, state: GameState, seat: Seat): LegalCommandDescriptor[] {
  const phase = state.phase.kind;
  if (state.meta.status === 'ended' || phase === 'ended') return [];
  let specs: Spec[] = [];
  const list: LegalCommandDescriptor[] = [];
  if (phase === 'setup') specs = setupSpecs(ctx, state, seat);
  else if (phase === 'day') {
    if (state.activeSeat === seat) specs = daySpecs(ctx, state, seat);
    else {
      // The other seat's turn: show its controls disabled rather than hiding them.
      for (const kind of ['Pass', ...(seat === 'troupe' ? TROUPE_DAY : WORLD_DAY).map((k) => `DayAction:${k}`), ...(seat === 'troupe' ? ['SpendIntel'] : [])]) {
        list.push({ commandType: kind, phase, actor: seat, enabled: false, reason: WAIT, disabledReason: WAIT });
      }
    }
  } else if (phase === 'dusk') {
    if (state.phase.stage === 'discard') {
      const submitted = state.pending.dusk?.submitted[seat] ?? true;
      const need = state.players[seat].hand.length - 7;
      if (!submitted && need > 0) specs = [{ commandType: 'SubmitDiscards', groups: one('discard', [{ type: 'SubmitDiscards', cardIds: state.players[seat].hand.slice(0, need) }]), input: { count: need } }];
    } else if (seat === 'troupe') {
      const sits = live(state);
      const firstCrew = state.players.troupe.creatures.find((c) => (c.effort ?? 0) >= 1);
      specs = [
        spendIntelSpec(state, sits),
        { commandType: 'CommitEndeavour', dims: ['situationId'], groups: one('commit', firstCrew ? sits.map((x) => ({ type: 'CommitEndeavour', situationId: x.id, party: [firstCrew.id], carried: [] }) as Command) : []), emptyReason: 'No creature has available effort.', input: { situations: sits.map((x) => x.id), crew: state.players.troupe.creatures.filter((c) => (c.effort ?? 0) >= 1).map((c) => c.id), carriable: [...state.equipment.map((t) => t.id), ...state.covenant.grogs.map((g) => g.id)], maxParty: 3, maxCarried: 2 } },
        { commandType: 'DeclineEndeavour', groups: one('decline', [{ type: 'DeclineEndeavour' }]) },
      ];
    }
  } else if (phase === 'night') specs = nightSpecs(ctx, state, seat);
  else if (phase === 'aftermath') specs = aftermathSpecs(ctx, state, seat);
  else if (phase === 'dawn') specs = dawnSpecs(ctx, state, seat);
  for (const spec of specs) list.push(evaluate(ctx, state, seat, spec, phase));
  if (state.meta.status === 'playing') list.push({ commandType: 'ConcedeMatch', phase, actor: seat, enabled: true });
  else list.push({ commandType: 'ConcedeMatch', phase, actor: seat, enabled: false, reason: 'Cannot concede before the game starts.', disabledReason: 'Cannot concede before the game starts.' });
  return list;
}

/** The descriptor key a command is listed under (`DayAction:GainSupplies`, `NightAction:Challenge`, …). */
export function commandTypeKey(command: Command): string {
  if (command.type === 'DayAction') return `DayAction:${command.action.kind}`;
  if (command.type === 'NightAction') return `NightAction:${command.action.kind}`;
  if (command.type === 'AftermathChoice') return `AftermathChoice:${command.choice.kind}`;
  return command.type;
}
