/**
 * State invariants for the RC1.0 engine, checked independently of the reducer.
 *
 * `checkInvariants(state, prevState, ctx)` returns a list of violations (empty when the state is
 * sound). It is vitest-free so `tsx` scripts can use it. Each bound cites the manual; bounds the
 * manual leaves ambiguous for this implementation are deliberately not checked:
 *
 * SKIPPED
 *  - score === Σ awarded points: awarded RecordedPoints are dropped from the list at Aftermath step 7,
 *    so the total is not derivable from state; only score ≥ 0 and non-decreasing are checked.
 *  - hand ≤ 7 outside the post-discard Dusk stages: cards may be drawn at Night/Dawn above the limit.
 *  - `SituationState.intel`: Intel is tracked in `resources.intelBySituation`; the field's meaning is unset.
 *  - per-Night once-only use of tools/grogs/powers (`used`): legality depends on window history the
 *    state does not record.
 *  - effort lower bounds for World creatures / grogs: they have no effort (checked as absent or 0).
 */
import type { CardDatabase } from '@rc1/data';
import { replayHash, type GameEvent, type GameState, type PermanentKind, type PermanentRef, type Seat } from '@rc1/engine';

export interface Violation { rule: string; detail: string }
export interface InvariantContext {
  db: CardDatabase;
  /** Events returned by the `reduce` call that produced `state` from `prevState`, when known. */
  events?: readonly GameEvent[];
}

const SEATS: Seat[] = ['troupe', 'world'];
const PERMANENT_KINDS = new Set<PermanentKind>(['power', 'specialist', 'grog', 'tool', 'holding', 'attachedPermanent']);
const CAPABILITIES = new Set(['lockwork', 'stealth', 'influence', 'force', 'lore', 'magic']);

const SUPPLIES_MAX = 12;   // manual "Resources at a glance": Supplies max 12
const VIS_MAX = 3;         // Vis max 3 (Troupe only)
const INTEL_MAX = 2;       // Intel max 2 per Situation
const EFFORT_MAX = 2;      // Effort max 2 (starting Troupe creatures)
const RESPONSES_MAX = 3;   // World: three responses each Dusk
const DAY_ACTIONS_MAX = 4; // four each Dawn
const PREPARED_MAX = 3;    // ch. 3: at most three prepared Plans
const SUPPORT_MAX = 4;     // ch. 6: at most four World support places
const COVENANT_HOLDINGS_MAX = 4;
const COVENANT_GROGS_MAX = 3;
const PARTY_MAX = 3;
const CARRIED_MAX = 2;
const HAND_LIMIT = 7;
const CLAUSE_LEVEL_MAX = 3; // ch. 4: requirements are at most 3
const CLAUSES_MAX = 3;      // a fourth different capability is illegal
const MAX_CYCLES = 10;
/** Event types a single command emits at most once (PhaseChanged per target phase; CardsDiscarded/PointsAwarded per seat). */
const SINGLETON_EVENTS = new Set([
  'PhaseChanged', 'TurnStarted', 'DayActionTaken', 'Passed', 'DayEnded', 'DuskStarted', 'DuskIntelOpened', 'CardsDiscarded',
  'CommitmentDeclared', 'NightStarted', 'NightSkipped', 'NightDeclined', 'NightEnded', 'EndeavourEnded',
  'AttemptDeclared', 'AttemptClosed', 'InterventionInvoked', 'InterventionDeclined', 'ReplyInvoked', 'ReplyDeclined',
  'SourcesAllocated', 'AftermathStarted', 'PointsAwarded', 'CycleClosed', 'DawnStarted', 'DawnResolved', 'MarkersReset',
  'ResponsesGranted', 'GameEnded', 'MatchConceded',
]);

function isPermanentRef(v: unknown): v is PermanentRef {
  if (!v || typeof v !== 'object' || Array.isArray(v)) return false;
  const o = v as Record<string, unknown>;
  return PERMANENT_KINDS.has(o.kind as PermanentKind) && typeof o.id === 'string' && typeof o.definitionId === 'string'
    && typeof o.isToken === 'boolean' && (o.owner === 'troupe' || o.owner === 'world');
}

/** Every permanent reachable from the state (excluding the event log), with the path where it sits. */
export function allPermanents(state: GameState): { ref: PermanentRef; path: string }[] {
  const out: { ref: PermanentRef; path: string }[] = [];
  const walk = (v: unknown, path: string): void => {
    if (Array.isArray(v)) { v.forEach((x, i) => walk(x, `${path}[${i}]`)); return; }
    if (!v || typeof v !== 'object') return;
    if (isPermanentRef(v)) out.push({ ref: v, path });
    for (const [k, x] of Object.entries(v)) walk(x, `${path}.${k}`);
  };
  for (const [k, v] of Object.entries(state)) if (k !== 'log') walk(v, k);
  return out;
}

function multiset(ids: Iterable<string>): Map<string, number> {
  const m = new Map<string, number>();
  for (const id of ids) m.set(id, (m.get(id) ?? 0) + 1);
  return m;
}
function multisetDiff(a: Map<string, number>, b: Map<string, number>): string[] {
  const out: string[] = [];
  for (const id of new Set([...a.keys(), ...b.keys()])) {
    const d = (a.get(id) ?? 0) - (b.get(id) ?? 0);
    if (d) out.push(`${id}${d > 0 ? '+' : ''}${d}`);
  }
  return out.sort();
}
function isSubMultiset(sub: readonly string[], sup: readonly string[]): boolean {
  const left = multiset(sup);
  for (const id of sub) { const n = left.get(id) ?? 0; if (n <= 0) return false; left.set(id, n - 1); }
  return true;
}
const isInt = (n: unknown): n is number => typeof n === 'number' && Number.isInteger(n);
const inRange = (n: unknown, lo: number, hi: number) => isInt(n) && n >= lo && n <= hi;

/**
 * Starting multiset per owner: the printed deck (dealt at FinishOpeningPlacement, so absent during
 * setup) plus the non-token permanents `createGame` puts in play — the six crew (Troupe) and the
 * seed power (World, manual setup step 3). Those can later go to their owner's discard pile.
 */
const startCache = new WeakMap<CardDatabase, Record<'setup' | 'dealt', Record<Seat, Map<string, number>>>>();
function startingCards(db: CardDatabase, dealt: boolean): Record<Seat, Map<string, number>> {
  let hit = startCache.get(db);
  if (!hit) {
    const build = (withDecks: boolean) => {
      const out = {} as Record<Seat, Map<string, number>>;
      for (const seat of SEATS) {
        const ids: string[] = [];
        if (withDecks) for (const e of db.deckEntries(seat)) for (let i = 0; i < e.copies; i++) ids.push(e.definitionId);
        if (seat === 'troupe') ids.push(...db.cardsByFamily('crew').map((c) => c.id));
        else { const seed = db.findCard((c) => c.family === 'worldPower' && c.seed === true); if (seed) ids.push(seed.id); }
        out[seat] = multiset(ids);
      }
      return out;
    };
    hit = { setup: build(false), dealt: build(true) };
    startCache.set(db, hit);
  }
  return dealt ? hit.dealt : hit.setup;
}

/**
 * Card identities currently held in every card zone of `seat`'s owner: deck, hand, discard,
 * prepared Plans, Dusk discards chosen but not yet revealed, the Troupe Reply resolving beside the
 * current attempt, and every non-token permanent it owns wherever it is (zones, reserve, equipment,
 * covenant, creatures, attachments and attachments held while the host is off-board).
 */
export function cardZones(state: GameState, seat: Seat): Map<string, string[]> {
  const p = state.players[seat];
  const zones = new Map<string, string[]>();
  zones.set('deck', [...p.deck]);
  zones.set('hand', [...p.hand]);
  zones.set('discard', [...p.discard]);
  zones.set('preparedPlans', p.preparedPlans.map((x) => x.cardId));
  const dusk = state.pending.dusk;
  // Chosen Dusk discards leave the hand at submission and join the discard pile at the joint reveal.
  if (dusk?.discarded && !(dusk.submitted.troupe && dusk.submitted.world)) zones.set('duskDiscarded', [...(dusk.discarded[seat] ?? [])]);
  // ch. 3: an invoked Plan resolves beside the current action and is discarded at its close.
  const reply = state.pending.attempt?.reply;
  if (seat === 'troupe' && reply?.invoked) zones.set('resolvingReply', [reply.planId]);
  zones.set('inPlay', allPermanents(state).filter(({ ref }) => !ref.isToken && ref.owner === seat).map(({ ref }) => ref.definitionId));
  return zones;
}

export function checkInvariants(state: GameState, prevState: GameState | undefined, ctx: InvariantContext): Violation[] {
  const v: Violation[] = [];
  const bad = (rule: string, detail: string) => v.push({ rule, detail });
  const perms = allPermanents(state);

  // ---- unique ids
  {
    const seen = new Map<string, string>();
    for (const { ref, path } of perms) {
      if (seen.has(ref.id)) bad('unique-ids', `permanent id ${ref.id} at ${path} and ${seen.get(ref.id)}`);
      else seen.set(ref.id, path);
    }
    for (const seat of SEATS) state.players[seat].preparedPlans.forEach((plan, i) => {
      const path = `players.${seat}.preparedPlans[${i}]`;
      if (!plan.instanceId) { bad('unique-ids', `${path} has no instanceId`); return; }
      if (seen.has(plan.instanceId)) bad('unique-ids', `instanceId ${plan.instanceId} at ${path} and ${seen.get(plan.instanceId)}`);
      else seen.set(plan.instanceId, path);
    });
    const sitIds = state.situations.map((s) => s.id);
    if (new Set(sitIds).size !== sitIds.length) bad('unique-ids', `duplicate Situation ids ${sitIds.join(',')}`);
  }

  // ---- card conservation per seat
  {
    const expected = startingCards(ctx.db, state.meta.status !== 'setup');
    for (const seat of SEATS) {
      const zones = cardZones(state, seat);
      const actual = multiset([...zones.values()].flat());
      const diff = multisetDiff(actual, expected[seat]);
      if (diff.length) bad('card-conservation', `${seat}: ${diff.join(' ')} (zones ${[...zones].map(([k, ids]) => `${k}=${ids.length}`).join(' ')})`);
    }
  }

  // ---- revealedHand ⊆ hand
  for (const seat of SEATS) {
    const p = state.players[seat];
    const after = state.pending.dusk?.revealedAfter?.[seat];
    if (after !== undefined) {
      // Hidden Dusk discards pending: the public list is frozen until the reveal; the list applied then must fit.
      if (!isSubMultiset(after, p.hand)) bad('revealed-hand', `${seat}: pending.dusk.revealedAfter ${JSON.stringify(after)} ⊄ hand`);
    } else if (p.revealedHand && !isSubMultiset(p.revealedHand, p.hand)) {
      bad('revealed-hand', `${seat}: revealedHand ${JSON.stringify(p.revealedHand)} ⊄ hand ${JSON.stringify(p.hand)}`);
    }
  }

  // ---- resources (manual "Resources at a glance": whole numbers, never below 0, capped)
  const live = new Set(state.situations.filter((s) => s.live).map((s) => s.id));
  const allSits = new Set(state.situations.map((s) => s.id));
  for (const seat of SEATS) {
    const r = state.players[seat].resources;
    if (!inRange(r.supplies, 0, SUPPLIES_MAX)) bad('resources', `${seat} supplies ${r.supplies}`);
    if (!inRange(r.vis, 0, seat === 'troupe' ? VIS_MAX : 0)) bad('resources', `${seat} vis ${r.vis}`);
    if (!inRange(r.responses, 0, seat === 'world' ? RESPONSES_MAX : 0)) bad('resources', `${seat} responses ${r.responses}`);
    if (!inRange(r.dayActions, 0, DAY_ACTIONS_MAX)) bad('resources', `${seat} dayActions ${r.dayActions}`);
    for (const [sit, n] of Object.entries(r.intelBySituation)) {
      if (!inRange(n, 0, seat === 'troupe' ? INTEL_MAX : 0)) bad('resources', `${seat} intel at ${sit} = ${n}`);
      if (!allSits.has(sit)) bad('resources', `${seat} intel keyed by unknown Situation ${sit}`);
      else if (!live.has(sit) && n !== 0) bad('resources', `${seat} keeps ${n} Intel at departed ${sit}`);
    }
    const score = state.players[seat].score;
    if (!isInt(score) || score < 0) bad('score', `${seat} score ${score}`);
    if (prevState && score < prevState.players[seat].score) bad('score', `${seat} score fell ${prevState.players[seat].score} -> ${score}`);
    for (const pt of state.players[seat].recordedPoints) if (!isInt(pt.amount) || pt.amount < 0) bad('score', `${seat} recorded point ${pt.id} amount ${pt.amount}`);
  }
  if (state.phase.kind === 'day') {
    for (const seat of SEATS) {
      const left = state.phase.actionsLeft?.[seat];
      if (left !== state.players[seat].resources.dayActions) bad('resources', `${seat} phase.actionsLeft ${left} ≠ resources.dayActions ${state.players[seat].resources.dayActions}`);
    }
  }

  // ---- creatures (ch. 7/8: effort 0..2 on printed-effort creatures only; Strain 0..3; one Fatigue)
  for (const { ref, path } of perms) {
    // Printed effort belongs to the profile (manual ch. 11): the ref's own `printedEffort` when the
    // engine records one, else the card definition's `effort`.
    const def = ctx.db.findCard((c) => c.id === ref.definitionId);
    const printedEffort = typeof ref.printedEffort === 'number' ? ref.printedEffort : typeof def?.effort === 'number' ? def.effort : undefined;
    if (printedEffort !== undefined) {
      if (!inRange(ref.effort, 0, Math.min(EFFORT_MAX, printedEffort))) bad('creature', `${path} ${ref.id} effort ${ref.effort}`);
    } else if (ref.effort !== undefined && ref.effort !== 0) {
      bad('creature', `${path} ${ref.id} has effort ${ref.effort} without printed effort`);
    }
    if (ref.fatigue !== undefined && ref.fatigue !== null && ref.fatigue !== 'new' && ref.fatigue !== 'old') bad('creature', `${path} ${ref.id} fatigue ${String(ref.fatigue)}`);
    if (ref.fatigue && printedEffort === undefined) bad('creature', `${path} ${ref.id} fatigued without printed effort`);
    if (ref.strain !== undefined) {
      if (!inRange(ref.strain, 0, 3)) bad('creature', `${path} ${ref.id} strain ${ref.strain}`);
      // Every power the engine creates carries an explicit `broken` flag (setup, arrivals, Deploy, summon).
      if (ref.kind === 'power' && ref.broken !== (ref.strain === 3)) bad('creature', `${path} ${ref.id} broken=${String(ref.broken)} at Strain ${ref.strain} (ch. 8: breaks at 3, unbroken below)`);
    }
  }

  // ---- zones / limits
  for (const s of state.situations) {
    if (s.zone.support.length > SUPPORT_MAX) bad('zones', `${s.id} has ${s.zone.support.length} support pieces`);
    if (s.seals.length > 3 || new Set(s.seals.map((x) => x.stage)).size !== s.seals.length) bad('zones', `${s.id} seals ${JSON.stringify(s.seals)}`);
  }
  // ---- attachment hosts (ch. 9 Attach): an attachment at a Situation names that Situation or a
  // piece in that Situation's zone; a host's `attached` list names attachments that point back at it.
  for (const s of state.situations) {
    const zonePieces = [...s.zone.support, ...(s.zone.powerSlot ? [s.zone.powerSlot] : []), ...(s.zone.holding ? [s.zone.holding] : [])];
    for (const att of s.attached) {
      if (att.hostId === s.id) continue;
      if (!att.hostId || !zonePieces.some((p) => p.id === att.hostId)) bad('attachment-hosts', `${att.id} at ${s.id} names host ${att.hostId}, not in that zone`);
    }
    for (const host of zonePieces) for (const id of host.attached ?? []) {
      const att = s.attached.find((x) => x.id === id);
      if (att && att.hostId !== host.id) bad('attachment-hosts', `${host.id} lists ${id}, whose hostId is ${att.hostId}`);
    }
  }
  if (state.covenant.holdings.length > COVENANT_HOLDINGS_MAX) bad('zones', `covenant holds ${state.covenant.holdings.length} holdings`);
  if (state.covenant.grogs.length > COVENANT_GROGS_MAX) bad('zones', `covenant holds ${state.covenant.grogs.length} grogs`);
  for (const r of state.reserve) if (r.face !== 'up') bad('zones', `reserve piece ${r.id} is face down (ch. 6: reserve is always face up)`);
  for (const seat of SEATS) {
    const plans = state.players[seat].preparedPlans;
    if (plans.length > PREPARED_MAX) bad('prepared-plans', `${seat} has ${plans.length} prepared Plans`);
    for (const plan of plans) {
      if (plan.mode === 'placed' && (!plan.situationId || !live.has(plan.situationId))) bad('prepared-plans', `${seat} ${plan.instanceId} placed at non-live ${plan.situationId}`);
      if (plan.mode === 'unbound' && plan.situationId !== null) bad('prepared-plans', `${seat} ${plan.instanceId} unbound but situationId ${plan.situationId}`);
    }
  }
  if (state.phase.kind === 'dusk' && state.phase.stage !== 'discard') {
    for (const seat of SEATS) if (state.players[seat].hand.length > HAND_LIMIT) bad('hand-limit', `${seat} holds ${state.players[seat].hand.length} cards after the Dusk discard`);
  }
  if (state.night) {
    if (state.night.party.length < 1 || state.night.party.length > PARTY_MAX) bad('night', `party size ${state.night.party.length}`);
    if (state.night.carried.length > CARRIED_MAX) bad('night', `carried ${state.night.carried.length} items`);
    // The public beat track mirrors the Night's own counter after every beat (E2-05).
    if (state.phase.kind === 'night' && state.phase.beatsLeft !== state.night.beatsRemaining) bad('beats', `phase.beatsLeft ${state.phase.beatsLeft} != night.beatsRemaining ${state.night.beatsRemaining}`);
  }
  // AFT-006.9: an ended game keeps no in-progress Night or Aftermath record (E2-07, DEC-ENGINE-31).
  if (state.meta.status === 'ended' || state.phase.kind === 'ended') {
    if (state.aftermath) bad('ended', `ended state retains aftermath step ${state.aftermath.step}`);
    if (state.night) bad('ended', 'ended state retains night');
    if (state.pending.attempt || state.pending.nightAction) bad('ended', 'ended state retains a pending attempt or Night action');
  }
  // replayHash is canonical: the live state and its persisted JSON round-trip hash equally (E2-06,
  // DEC-ENGINE-30). The log is left out here only for speed (the canonicalisation is generic; the
  // full-state round trip is pinned in r5-fixes.test.ts).
  {
    const rules = { ...state, log: { seq: state.log.seq, events: [] } } as GameState;
    if (replayHash(rules) !== replayHash(JSON.parse(JSON.stringify(rules)) as GameState)) bad('replay-hash', 'replayHash(state) differs from replayHash of its JSON round-trip');
  }

  // ---- requirements (ch. 4 "Requirements")
  const a = state.pending.attempt;
  if (a) {
    const reqs = a.requirements ?? [];
    if (reqs.length > CLAUSES_MAX) bad('requirements', `${reqs.length} clauses ${JSON.stringify(reqs)}`);
    const caps = reqs.map((c) => c.capability);
    if (new Set(caps).size !== caps.length) bad('requirements', `repeated capability ${JSON.stringify(reqs)} (demands combine into one clause)`);
    for (const c of reqs) {
      if (!CAPABILITIES.has(c.capability)) bad('requirements', `unknown capability ${c.capability}`);
      if (!inRange(c.level, 1, CLAUSE_LEVEL_MAX)) bad('requirements', `${c.capability} level ${c.level}`);
    }
  }

  // ---- phase / activeSeat consistency
  {
    const k = state.phase.kind;
    const st = state.meta.status;
    const wantStatus = k === 'setup' ? 'setup' : k === 'ended' ? 'ended' : 'playing';
    if (st !== wantStatus) bad('phase', `status ${st} in phase ${k}`);
    if (!inRange(state.meta.cycle, 1, MAX_CYCLES)) bad('phase', `cycle ${state.meta.cycle}`);
    if (prevState && state.meta.cycle < prevState.meta.cycle) bad('phase', `cycle went back ${prevState.meta.cycle} -> ${state.meta.cycle}`);
    if ((k === 'setup') !== Boolean(state.pending.setup)) bad('phase', `pending.setup ${JSON.stringify(state.pending.setup)} in phase ${k}`);
    if ((k === 'day' || k === 'setup' || k === 'night') && !state.activeSeat) bad('phase', `no activeSeat in phase ${k}`);
    if (k === 'setup' && state.activeSeat !== 'world') bad('phase', `setup activeSeat ${state.activeSeat}`);
    if (k === 'night' && !state.night) bad('phase', 'night phase without night state');
    if (state.night && !['night', 'aftermath', 'ended'].includes(k)) bad('phase', `night state lingers in phase ${k}`);
    if (a && k !== 'night') bad('phase', `attempt open in phase ${k}`);
    if (a && state.pending.nightAction) bad('phase', 'attempt and Night-action Reply windows overlap');
    if (state.pending.nightAction && k !== 'night') bad('phase', `Night action open in phase ${k}`);
    if (a && state.night && a.situationId !== state.night.targetSituationId) bad('phase', `attempt at ${a.situationId}, target ${state.night.targetSituationId}`);
    if (k === 'aftermath' && !state.aftermath) bad('phase', 'aftermath phase without aftermath state');
    if (k === 'dusk' && !state.pending.dusk) bad('phase', 'dusk phase without pending.dusk');
    if (k === 'day' && state.phase.actionsLeft === undefined) bad('phase', 'day phase without actionsLeft');
  }

  // ---- event log bookkeeping
  {
    const events = state.log.events;
    for (let i = 0; i < events.length; i++) {
      if (events[i]!.seq !== i + 1) { bad('event-seq', `log.events[${i}].seq = ${events[i]!.seq}, expected ${i + 1}`); break; }
    }
    const last = events.at(-1)?.seq ?? 0;
    if (state.log.seq !== last + 1) bad('event-seq', `log.seq ${state.log.seq} ≠ last event seq ${last} + 1`);
    if (prevState) {
      const prev = prevState.log.events;
      if (events.length < prev.length) bad('event-seq', `log shrank ${prev.length} -> ${events.length}`);
      else for (let i = 0; i < prev.length; i++) if (JSON.stringify(events[i]) !== JSON.stringify(prev[i])) { bad('event-log', `logged event #${i} (${prev[i]!.type}) changed after emission`); break; }
      if (ctx.events) {
        const appended = events.slice(prev.length);
        const same = appended.length === ctx.events.length && appended.every((e, i) => e.seq === ctx.events![i]!.seq && e.type === ctx.events![i]!.type);
        if (!same) bad('event-seq', `returned events [${ctx.events.map((e) => `${e.seq}:${e.type}`).join(',')}] ≠ appended [${appended.map((e) => `${e.seq}:${e.type}`).join(',')}]`);
      }
      // Per-command singletons: a duplicated emit of a phase/window boundary (or of a whole command's
      // events) shows up as a repeat here. A duplicate of a repeatable event type (e.g. StrainChanged,
      // CardDrawn) is not detectable from the log alone; the seq/append checks above catch a re-commit.
      const counts = new Map<string, number>();
      for (const e of events.slice(prev.length)) {
        const key = e.type === 'PhaseChanged' ? `PhaseChanged:${String(e.payload.phase)}`
          : e.type === 'CardsDiscarded' || e.type === 'PointsAwarded' ? `${e.type}:${String(e.payload.seat)}` : e.type;
        counts.set(key, (counts.get(key) ?? 0) + 1);
      }
      for (const [key, n] of counts) if (n > 1 && SINGLETON_EVENTS.has(key.split(':')[0]!)) bad('event-singleton', `${key} emitted ${n}× by one command`);
    }
    // A logged payload sharing an object with live state would change when that state is mutated later
    // (structuredClone keeps the alias across every subsequent reduce).
    const liveObjects = new Set<object>();
    const collect = (x: unknown): void => {
      if (!x || typeof x !== 'object' || liveObjects.has(x)) return;
      liveObjects.add(x);
      for (const y of Object.values(x)) collect(y);
    };
    for (const [k, x] of Object.entries(state)) if (k !== 'log') collect(x);
    const findAlias = (x: unknown, path: string): string | null => {
      if (!x || typeof x !== 'object') return null;
      if (liveObjects.has(x)) return path;
      for (const [k, y] of Object.entries(x)) { const hit = findAlias(y, `${path}.${k}`); if (hit) return hit; }
      return null;
    };
    for (const e of events) {
      const hit = findAlias(e.payload, 'payload');
      if (hit) { bad('event-log', `event #${e.seq} ${e.type} ${hit} aliases live state`); break; }
    }
  }

  return v;
}
