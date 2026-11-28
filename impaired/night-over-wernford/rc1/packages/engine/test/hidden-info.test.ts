/**
 * Hidden-information invariants (manual ch. 9 "What each player knows"; Dusk step 1).
 *
 * Part 1 pins the specific leaks C1-1..C1-3. Part 2 is a play-driven invariant
 * sweep: a seeded bot plays multi-cycle games through `reduce` only, and after
 * every accepted command each viewer's `project()` output (state + log) and
 * `legalCommands()` are checked against an independent, whitelist-based model of
 * what that viewer may know. The model is deliberately written from the manual's
 * public list, not from `project.ts`, so a new state field or event payload that
 * carries a secret is flagged without anyone having to remember to redact it.
 */
import { describe, expect, it } from 'vitest';
import { CardDatabase } from '@rc1/data';
import {
  createGame, legalCommands, makeContext, project, reduce,
  type Command, type GameEvent, type GameState, type PermanentRef, type Seat,
} from '../src/index.ts';
import { apply, candidates, card, committed, rng, started, toDusk, type Cand } from '@rc1/testkit';
import { expectRejected } from '@rc1/testkit/vitest';

const db = CardDatabase.load();
const ctx = makeContext(db);
type Viewer = Seat | 'observer';
const VIEWERS: Viewer[] = ['troupe', 'world', 'observer'];
const SEATS: Seat[] = ['troupe', 'world'];

// ---------------------------------------------------------------- Part 1: pinned leaks

describe('C1-1 Dusk discards stay hidden until both seats submit', () => {
  function duskWithBigHands(): GameState {
    let s = started();
    for (const seat of SEATS) { const p = s.players[seat]; while (p.hand.length < 9) p.hand.push(p.deck.shift()!); }
    s = toDusk(s);
    expect(s.phase).toMatchObject({ kind: 'dusk', stage: 'discard' });
    return s;
  }
  it('redacts the submitter\'s choices for the opponent and observer, not for the owner', () => {
    let s = duskWithBigHands();
    const chosen = s.players.world.hand.slice(0, 2);
    s = apply(s, { type: 'SubmitDiscards', cardIds: chosen }, 'world');
    expect(project(s, 'world').pending.dusk.discarded.world).toEqual(chosen);
    for (const v of ['troupe', 'observer'] as Viewer[]) {
      expect(project(s, v).pending.dusk.discarded.world).toEqual(['hidden', 'hidden']);
    }
    // Both submitted: revealed together into the discard piles.
    s = apply(s, { type: 'SubmitDiscards', cardIds: s.players.troupe.hand.slice(0, 2) }, 'troupe');
    const pt = project(s, 'troupe');
    expect(pt.players.world.discard.slice(-2)).toEqual(chosen);
    expect(pt.log.events.filter((e: GameEvent) => e.type === 'CardsDiscarded').map((e: GameEvent) => (e.payload as any).cardIds)).toContainEqual(chosen);
  });
});

describe('C1-2 a face-down creature is revealed before it activates as an intervention', () => {
  function atStep2(piece: Partial<PermanentRef> & { kind: PermanentRef['kind']; definitionId: string }): GameState {
    let s = committed();
    const sit = s.situations.find((x) => x.id === s.night!.targetSituationId)!;
    const def = db.getCard(piece.definitionId);
    const ref = { id: 'hidden-src', rulesName: def.rulesName, controller: 'world', owner: 'world', face: 'down', isToken: true, used: false, ...piece } as PermanentRef;
    if (piece.kind === 'power') { sit.zone.powerSlot = { ...ref, strain: 0, broken: false, driveFired: false, attached: [] }; } else sit.zone.support.push(ref);
    s.players.world.resources.supplies = 10;
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: 'A', leaderId: s.night!.party[0]! } }, 'troupe');
    return apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
  }
  function checkRevealed(before: GameState, command: Command, revealType: string) {
    const r = reduce(ctx, before, command, 'world');
    expect(r.ok).toBe(true);
    if (!r.ok) return;
    const types = r.events.map((e) => e.type);
    const reveal = types.indexOf(revealType);
    expect(reveal).toBeGreaterThanOrEqual(0);
    // Revealed before any payment and before the intervention is announced.
    for (const t of ['SuppliesSpent', 'ResponseSpent', 'InterventionInvoked']) {
      if (types.includes(t)) expect(reveal).toBeLessThan(types.indexOf(t));
    }
    const pt = project(r.state, 'troupe');
    const all = [pt.situations.flatMap((x: any) => [x.zone.powerSlot, ...x.zone.support])].flat().filter(Boolean);
    expect(all.find((x: any) => x.id === 'hidden-src')).toMatchObject({ face: 'up' });
  }
  it('specialist', () => {
    const def = card('The Merchant of Unlikely Certainties');
    const s = atStep2({ kind: 'specialist', definitionId: def.id });
    checkRevealed(s, { type: 'DeclareIntervention', sourceKind: 'specialist', sourceId: 'hidden-src', choices: { replaceCapability: 'lockwork', newCapability: 'force' } }, 'SpecialistRevealed');
  });
  it('power', () => {
    const s0 = committed();
    const target = s0.situations.find((x) => x.id === s0.night!.targetSituationId)!;
    const power = db.cardsByFamily('worldPower').find((c) => c.rulesName !== target.zone.powerSlot?.rulesName && !s0.situations.some((x) => x.zone.powerSlot?.rulesName === c.rulesName)
      && reduceOkWithPower(c.id))!;
    expect(power).toBeTruthy();
    const s = atStep2({ kind: 'power', definitionId: power.id });
    checkRevealed(s, { type: 'DeclareIntervention', sourceKind: 'power', sourceId: 'hidden-src', payment: 'safe', choices: powerChoices(s) }, 'PowerRevealed');
  });
  it('a failed declaration reveals nothing', () => {
    const def = card('The Merchant of Unlikely Certainties');
    const s = atStep2({ kind: 'specialist', definitionId: def.id });
    const r = reduce(ctx, s, { type: 'DeclareIntervention', sourceKind: 'specialist', sourceId: 'hidden-src', choices: {} }, 'world');
    expectRejected(r, 'ILLEGAL_TARGET', "Choose a level-1 clause and an absent capability");
    expect(s.situations.flatMap((x) => x.zone.support).find((x) => x.id === 'hidden-src')!.face).toBe('down');
  });

  function powerChoices(s: GameState): Record<string, unknown> {
    const reqs = s.pending.attempt!.requirements ?? [];
    return { capability: reqs[0]?.capability ?? 'lore', targetId: s.night!.party[1] ?? s.night!.party[0] };
  }
  function reduceOkWithPower(id: string): boolean {
    try {
      const s = atStep2({ kind: 'power', definitionId: id });
      return reduce(ctx, s, { type: 'DeclareIntervention', sourceKind: 'power', sourceId: 'hidden-src', payment: 'safe', choices: powerChoices(s) }, 'world').ok;
    } catch { return false; }
  }
});

describe('C1-3 Transfer Preparations reveals the moved Plan (printed text) and never names a hidden one', () => {
  function withTroupePlan(): { s: GameState; instanceId: string; cardId: string } {
    let s = started();
    if (s.activeSeat === 'world') s = apply(s, { type: 'Pass' }, 'world');
    const t = s.players.troupe;
    const planCard = t.hand.find((id) => ['reply', 'intervention'].includes(String((db.getCard(id).window as any)?.kind)))!;
    t.resources.supplies = 10;
    s = apply(s, { type: 'DayAction', action: { kind: 'PreparePlan', cardId: planCard, situationId: s.situations[0]!.id } }, 'troupe');
    s.players.world.hand.push('transfer-preparations');
    s.players.world.resources.supplies = 10;
    const plan = s.players.troupe.preparedPlans[0]!;
    return { s, instanceId: plan.instanceId!, cardId: plan.cardId };
  }
  it('reveals then moves, publishing only the instance handle until revealed', () => {
    const { s, instanceId, cardId } = withTroupePlan();
    const r = reduce(ctx, s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: 'transfer-preparations', choices: { planId: instanceId, situationId: s.situations[1]!.id } } }, 'world');
    expect(r.ok).toBe(true);
    if (!r.ok) return;
    const plan = r.state.players.troupe.preparedPlans[0]!;
    expect(plan).toMatchObject({ situationId: s.situations[1]!.id, knownIdentity: true, mode: 'placed', prepaid: true });
    const types = r.events.map((e) => e.type);
    expect(types.indexOf('ItemRevealed')).toBeLessThan(types.indexOf('PlanReplaced'));
    expect(project(r.state, 'world').players.troupe.preparedPlans[0].cardId).toBe(cardId);
    expect(r.events.find((e) => e.type === 'PlanReplaced')!.payload).toMatchObject({ planId: instanceId });
  });
  it('the World cannot name an opponent\'s hidden Plan by card id (no identity oracle)', () => {
    const { s, cardId } = withTroupePlan();
    const r = reduce(ctx, s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: 'transfer-preparations', choices: { planId: cardId, situationId: s.situations[1]!.id } } }, 'world');
    expectRejected(r, 'ILLEGAL_COMMAND', "Choose a prepared Plan placed at a live Situation");
  });
  it('requires a different live destination', () => {
    const { s, instanceId } = withTroupePlan();
    const r = reduce(ctx, s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: 'transfer-preparations', choices: { planId: instanceId, situationId: s.situations[0]!.id } } }, 'world');
    expectRejected(r, 'ILLEGAL_COMMAND', "Choose a different live Situation");
  });
});

describe('Recovery destinations stay secret until both seats submit', () => {
  it('the opponent sees only that a seat has submitted', () => {
    let s = started();
    for (const seat of SEATS) {
      s.players[seat].preparedPlans.push({ instanceId: `plan-u-${seat}`, cardId: s.players[seat].hand.shift()!, mode: 'unbound', situationId: null, marker: 1, prepaid: true, knownIdentity: false });
    }
    s.phase = { kind: 'dawn', stage: 'recovery' } as any;
    s.activeSeat = 'world';
    s.pending.recovery = { placed: true, plans: { troupe: null, world: null }, revealed: false };
    const dest = s.situations.find((x) => x.live)!.id;
    s = apply(s, { type: 'RecoveryPlanDestinations', assignments: [{ planId: 'plan-u-troupe', situationId: dest }] }, 'troupe');
    expect(project(s, 'troupe').pending.recovery.plans.troupe).toEqual([{ planId: 'plan-u-troupe', situationId: dest }]);
    for (const v of ['world', 'observer'] as Viewer[]) expect(project(s, v).pending.recovery.plans.troupe).toEqual([]);
    s = apply(s, { type: 'RecoveryPlanDestinations', assignments: [] }, 'world');
    expect(s.players.troupe.preparedPlans.find((p) => p.instanceId === 'plan-u-troupe')).toMatchObject({ mode: 'placed', situationId: dest });
  });
});

// ---------------------------------------------------------------- Part 2: play-driven invariant

const ALL_IDS = new Set<string>([
  ...db.cards.flatMap((c) => [c.id, c.rulesName]),
  ...db.situations.map((s) => s.id),
]);

function walk(value: unknown, visit: (v: unknown, path: string) => void, path = ''): void {
  visit(value, path);
  if (Array.isArray(value)) value.forEach((v, i) => walk(v, visit, `${path}[${i}]`));
  else if (value && typeof value === 'object') for (const [k, v] of Object.entries(value)) walk(v, visit, `${path}.${k}`);
}
function strings(value: unknown, out = new Set<string>()): Set<string> {
  walk(value, (v) => { if (typeof v === 'string') out.add(v); });
  return out;
}
function isHiddenFrom(ref: any, viewer: Viewer): boolean {
  return ref && typeof ref === 'object' && ref.face === 'down' && typeof ref.id === 'string' && typeof ref.definitionId === 'string' && ref.controller !== viewer;
}

/**
 * Card/Situation identities the viewer may legitimately know, built from the
 * manual's public list (ch. 9) plus the viewer's own private zones. Anything in
 * ALL_IDS outside this set is a secret for that viewer.
 */
function knownIds(state: GameState, viewer: Viewer): Set<string> {
  const out = new Set<string>();
  const addPublic = (value: unknown) => walk(value, (v) => {
    if (typeof v === 'string') out.add(v);
  });
  // Public structures, with face-down identities removed generically.
  const scrub = (value: unknown): unknown => {
    if (Array.isArray(value)) return value.map(scrub);
    if (!value || typeof value !== 'object') return value;
    const o: any = {};
    for (const [k, v] of Object.entries(value)) o[k] = scrub(v);
    if (isHiddenFrom(value, viewer)) { delete o.definitionId; delete o.rulesName; }
    return o;
  };
  addPublic(scrub({
    situations: state.situations, queue: state.queue, reserve: state.reserve, resolvedPile: state.resolvedPile,
    covenant: state.covenant, equipment: state.equipment, night: state.night, aftermath: state.aftermath,
    cardPointsUsed: state.cardPointsUsed, dawn: state.pending.dawn, attempt: state.pending.attempt, nightAction: state.pending.nightAction,
  }));
  for (const seat of SEATS) {
    const p = state.players[seat];
    addPublic(p.discard);
    addPublic(scrub(p.creatures));
    for (const plan of p.preparedPlans) if (plan.knownIdentity || viewer === seat) out.add(plan.cardId);
    // Hand copies whose identity is public (a revealed Plan reclaimed to hand, DEC-ENGINE-21).
    addPublic(p.revealedHand ?? []);
    const dusk = state.pending.dusk;
    if (dusk?.discarded && (viewer === seat || (dusk.submitted.troupe && dusk.submitted.world))) addPublic(dusk.discarded[seat]);
    const rec = state.pending.recovery;
    if (rec?.plans[seat] && (viewer === seat || rec.revealed)) addPublic(rec.plans[seat]);
    if (viewer === seat) { addPublic(p.hand); addPublic(p.deck); }
  }
  return out;
}

interface Tracker { faceDown: Map<string, { definitionId: string; rulesName: string; controller: Seat }> }

/** Face-down pieces the viewer must not be able to identify (currently face down, or left play still unrevealed). */
function hiddenPieces(state: GameState, viewer: Viewer, tracker: Tracker): Map<string, { definitionId: string; rulesName: string }> {
  const out = new Map<string, { definitionId: string; rulesName: string }>();
  for (const [id, info] of tracker.faceDown) if (info.controller !== viewer) out.set(id, info);
  return out;
}
/** Pieces publicly revealed by these events (a `*Revealed` event naming the piece and its identity). */
function revealedBy(events: GameEvent[]): Map<string, string> {
  const out = new Map<string, string>();
  for (const e of events) {
    const p: any = e.payload;
    if (e.visibility === 'public' && /Revealed$/.test(e.type) && p && typeof p.permanentId === 'string' && typeof p.definitionId === 'string') out.set(p.permanentId, p.definitionId);
  }
  return out;
}
function updateTracker(state: GameState, tracker: Tracker, events: GameEvent[] = []): string[] {
  const revealed = revealedBy(events);
  const seenUp = new Set<string>(); const seenDown = new Set<string>();
  walk({ s: state.situations, r: state.reserve, p: SEATS.map((x) => state.players[x].creatures), c: state.covenant, e: state.equipment }, (v: any) => {
    if (v && typeof v === 'object' && typeof v.id === 'string' && typeof v.definitionId === 'string' && (v.face === 'up' || v.face === 'down')) {
      if (v.face === 'down') { seenDown.add(v.id); tracker.faceDown.set(v.id, { definitionId: v.definitionId, rulesName: v.rulesName, controller: v.controller }); } else seenUp.add(v.id);
    }
  });
  const vanished: string[] = [];
  for (const id of [...tracker.faceDown.keys()]) {
    if ((seenUp.has(id) || revealed.get(id) === tracker.faceDown.get(id)!.definitionId) && !seenDown.has(id)) tracker.faceDown.delete(id);
    else if (!seenDown.has(id)) vanished.push(id);
  }
  return vanished;
}

function checkViewer(label: string, before: GameState, after: GameState, viewer: Viewer, tracker: Tracker, firstNewSeq: number): string[] {
  const problems: string[] = [];
  const P = project(after, viewer);
  const legal = viewer === 'observer' ? [] : legalCommands(ctx, after, viewer);
  const seed = after.meta.seed;
  // 1. The seed (and anything derived from it) never reaches a viewer.
  const blob = JSON.stringify({ P, legal });
  if (seed && blob.includes(seed)) problems.push(`${label}: seed visible to ${viewer}`);
  // 2. No card/Situation identity outside the viewer's knowledge appears in projected state or legal inputs.
  const known = knownIds(after, viewer);
  const freshEvents = (P.log.events as GameEvent[]).filter((e) => e.seq >= firstNewSeq);
  for (const def of revealedBy(freshEvents).values()) { known.add(def); const c = db.findCard((x) => x.id === def); if (c) known.add(c.rulesName); }
  const { log, ...stateOnly } = P;
  walk({ stateOnly, legal }, (v, path) => {
    // The specialist catalogue offered for the viewer's own Recruit/placement is public card data.
    if (/\.input\.profiles\[/.test(path) || /\.input\.(?:example|options\[\d+\]\.example)\.(?:action\.)?profileId$/.test(path)) return;
    if (/\.input\.(?:payloads\[\d+\]|rejected\[\d+\]\.payload)\.profileId$/.test(path)) return;
    // A Day-only Plan's printed holding-name choice (Create mode) is public card text.
    if (/\.input\.(?:example|options\[\d+\]\.example)\.action\.choices\.holdingName$/.test(path)) return;
    if (typeof v === 'string' && ALL_IDS.has(v) && !known.has(v)) problems.push(`${label}: ${viewer} projection exposes ${v} at ${path}`);
  });
  // 3. New events this step may only name identities known before or after the step.
  const knownBefore = knownIds(before, viewer);
  const fresh = freshEvents;
  walk(fresh, (v, path) => {
    if (typeof v === 'string' && ALL_IDS.has(v) && !known.has(v) && !knownBefore.has(v)) problems.push(`${label}: ${viewer} event exposes ${v} at ${path} (${JSON.stringify(fresh).slice(0, 300)})`);
  });
  // 3b. Non-interference over the whole projection (state and log).
  const Pv = project(perturbSecrets(after, viewer), viewer);
  if (JSON.stringify(Pv) !== JSON.stringify(P)) {
    let where = '';
    walk(P, (x, path) => { if (!where && typeof x !== 'object') { const y = path.split(/\.|\[|\]/).filter(Boolean).reduce((o: any, k) => o?.[k], Pv); if (y !== x) where = `${path}: ${JSON.stringify(x)} vs ${JSON.stringify(y)}`; } });
    problems.push(`${label}: ${viewer} projection depends on hidden information (${where})`);
  }
  // 3c. Per-parameter legality (enumerated payloads / rejection reasons) is no oracle for hidden information.
  if (viewer !== 'observer') {
    const enumerated = (ds: typeof legal) => JSON.stringify(ds.filter((d) => d.input?.dims).map((d) => [d.commandType, d.input!.payloads, d.input!.rejected]));
    const mine = enumerated(legal);
    const theirs = enumerated(legalCommands(ctx, perturbSecrets(after, viewer), viewer));
    if (mine !== theirs) problems.push(`${label}: ${viewer} enumerated legal payloads depend on hidden information`);
  }
  // 4. Nothing anywhere (state, whole log, legal inputs) links a hidden piece id to its identity.
  const pieces = hiddenPieces(after, viewer, tracker);
  if (pieces.size) {
    walk({ P, legal }, (v: any, path) => {
      if (!v || typeof v !== 'object' || Array.isArray(v)) return;
      const vals = Object.values(v).filter((x) => typeof x === 'string') as string[];
      for (const id of vals) {
        const info = pieces.get(id);
        if (info && (vals.includes(info.definitionId) || vals.includes(info.rulesName))) problems.push(`${label}: ${viewer} can link hidden ${id} to ${info.definitionId} at ${path}`);
      }
    });
  }
  // 5. Same for hidden prepared Plans: instance handle never sits beside the card id.
  for (const seat of SEATS) {
    if (seat === viewer) continue;
    for (const plan of after.players[seat].preparedPlans) {
      if (plan.knownIdentity || !plan.instanceId) continue;
      walk({ P, legal }, (v: any, path) => {
        if (!v || typeof v !== 'object' || Array.isArray(v)) return;
        const vals = Object.values(v);
        if (vals.includes(plan.instanceId) && vals.includes(plan.cardId)) problems.push(`${label}: ${viewer} can link hidden Plan ${plan.instanceId} to ${plan.cardId} at ${path}`);
      });
    }
  }
  return problems;
}

/**
 * Non-interference: perturb everything the viewer must not know (opponent hand/deck
 * contents, unrevealed Dusk discards, secret recovery destinations, hidden Plan and
 * face-down identities, the seed) and require an identical projection. This catches
 * leaks of non-card secrets (e.g. a destination Situation id) that the id scan cannot.
 */
function perturbSecrets(state: GameState, viewer: Viewer): GameState {
  const v = structuredClone(state);
  v.meta.seed = `${v.meta.seed}-perturbed`;
  const other = (id: string, family?: string) => db.cards.find((c) => c.id !== id && (!family || c.family === family))?.id ?? `${id}-x`;
  for (const seat of SEATS) {
    if (seat === viewer) continue;
    const p = v.players[seat];
    p.hand = p.hand.map((id) => other(id));
    p.deck = p.deck.map((id) => other(id)).reverse();
    const dusk = v.pending.dusk;
    if (dusk?.discarded?.[seat] && !(dusk.submitted.troupe && dusk.submitted.world)) dusk.discarded[seat] = dusk.discarded[seat].map((id) => other(id));
    const rec = v.pending.recovery;
    if (rec && !rec.revealed && rec.plans[seat]) {
      const live = v.situations.filter((x) => x.live).map((x) => x.id);
      rec.plans[seat] = rec.plans[seat]!.map((a) => ({ ...a, situationId: a.situationId ? null : live[0] ?? null }));
    }
    for (const plan of p.preparedPlans) if (!plan.knownIdentity) plan.cardId = other(plan.cardId);
  }
  walk(v, (x: any) => {
    if (isHiddenFrom(x, viewer)) { const def = db.getCard(x.definitionId); const alt = db.getCard(other(x.definitionId, def.family)); x.definitionId = alt.id; x.rulesName = alt.rulesName; }
  });
  v.aside = [...v.aside].reverse();
  return v;
}

// ---- seeded bot: see @rc1/testkit (bot.ts)

interface RunStats { commands: number; cycles: number; ended: boolean; events: Map<string, number>; windows: Map<string, number> }
/** Hidden-information windows the sweep must actually visit (not just event types). */
function windowsVisited(before: GameState, cand: Cand, after: GameState): string[] {
  const out: string[] = [];
  const c: any = cand.command;
  if (c.type === 'DeclareIntervention') {
    const src = before.situations.flatMap((x) => [...x.zone.support, ...(x.zone.powerSlot ? [x.zone.powerSlot] : [])]).find((r) => r.id === c.sourceId);
    if (src?.face === 'down') out.push('interventionByFaceDownSource');
  }
  const dusk = after.pending.dusk;
  if (dusk?.discarded && dusk.submitted.troupe !== dusk.submitted.world && SEATS.some((x) => (dusk.discarded![x] ?? []).length)) out.push('duskOneSeatSubmitted');
  if (c.type === 'DayAction' && c.action.kind === 'RelocatePiece' && before.situations.some((x) => x.zone.support.some((r) => r.id === c.action.pieceId && r.face === 'down'))) out.push('relocateFaceDown');
  if (SEATS.some((x) => before.players[x].preparedPlans.some((p) => !p.knownIdentity))) out.push('hiddenPreparedPlan');
  if (c.type === 'DayAction' && c.action.kind === 'PlayDayPlan' && c.action.cardId === 'transfer-preparations') out.push('transferPreparations');
  const rec = after.pending.recovery;
  if (rec && SEATS.some((x) => (rec.plans[x]?.length ?? 0) > 0) && SEATS.some((x) => rec.plans[x] === null)) out.push('recoveryOneSeatSubmitted');
  if (c.type === 'DayAction' && c.action.kind === 'Disperse' && before.situations.some((x) => x.zone.support.some((r) => r.id === c.action.targetId && r.face === 'down'))) out.push('disperseFaceDown');
  return out;
}

function playAndCheck(seed: string, botSeed: number, maxCommands: number): { problems: string[]; stats: RunStats } {
  const rand = rng(botSeed);
  let s = createGame(ctx, { gameId: `game-${botSeed}`, seed, players: { troupe: 'T', world: 'W' } }).state;
  const tracker: Tracker = { faceDown: new Map() };
  const problems: string[] = [];
  const stats: RunStats = { commands: 0, cycles: 1, ended: false, events: new Map(), windows: new Map() };
  updateTracker(s, tracker);
  for (const v of VIEWERS) problems.push(...checkViewer('initial', s, s, v, tracker, 0));
  while (stats.commands < maxCommands && s.meta.status !== 'ended' && problems.length === 0) {
    const cands = candidates(rand, s).slice(0, 80);
    let accepted: { state: GameState; events: GameEvent[]; cand: Cand } | null = null;
    for (const cand of cands) {
      const r = reduce(ctx, s, cand.command, cand.seat);
      if (r.ok) { accepted = { state: r.state, events: r.events, cand }; break; }
    }
    if (!accepted) {
      const why = cands.slice(0, 4).map((c) => { const r = reduce(ctx, s, c.command, c.seat); return r.ok ? 'ok' : `${JSON.stringify(c.command).slice(0, 120)} -> ${r.error.message}`; });
      problems.push(`stuck at ${JSON.stringify(s.phase)} step=${String(s.pending.attempt?.step)} after ${stats.commands} commands: ${why.join(' | ')}`); break;
    }
    const before = s; s = accepted.state; stats.commands++;
    for (const e of accepted.events) stats.events.set(e.type, (stats.events.get(e.type) ?? 0) + 1);
    for (const w of windowsVisited(before, accepted.cand, s)) stats.windows.set(w, (stats.windows.get(w) ?? 0) + 1);
    // Track face-down pieces that this command created *before* checking, and keep
    // ones that vanished while still face down (their identity must stay secret).
    const vanished = updateTracker(s, tracker, accepted.events);
    for (const id of vanished) problems.push(`#${stats.commands} ${accepted.cand.command.type}: face-down ${id} left play without being revealed (manual ch. 9)`);
    const firstNewSeq = accepted.events[0]?.seq ?? Number.MAX_SAFE_INTEGER;
    const label = `#${stats.commands} ${accepted.cand.seat}:${JSON.stringify(accepted.cand.command).slice(0, 160)}`;
    for (const v of VIEWERS) problems.push(...checkViewer(label, before, s, v, tracker, firstNewSeq));
    stats.cycles = s.meta.cycle;
  }
  stats.ended = s.meta.status === 'ended';
  return { problems: [...new Set(problems)].slice(0, 15), stats };
}

describe('C1-4 play-driven hidden-information invariant', () => {
  const RUNS: [string, number][] = [['hidden-seed-alpha', 1], ['hidden-seed-bravo', 7], ['hidden-seed-charlie', 23], ['hidden-seed-delta', 101], ['hidden-seed-echo', 4242], ['hidden-seed-foxtrot', 31337], ['hidden-seed-golf', 9001]];
  // Each run is deterministic, so results are memoised: the sweep test below reads the same
  // results whether or not (and in whatever order) the per-seed tests ran first.
  const cache = new Map<string, ReturnType<typeof playAndCheck>>();
  const run = (seed: string, botSeed: number) => {
    if (!cache.has(seed)) cache.set(seed, playAndCheck(seed, botSeed, 700));
    return cache.get(seed)!;
  };
  for (const [seed, botSeed] of RUNS) {
    it(`no viewer learns a secret: ${seed}`, () => {
      const { problems, stats } = run(seed, botSeed);
      if (process.env.HIDDEN_DEBUG) console.log(seed, stats.commands, stats.cycles, stats.ended, JSON.stringify([...stats.windows]));
      expect(problems).toEqual([]);
      expect(stats.cycles).toBeGreaterThanOrEqual(2);
    }, 120_000);
  }
  it('the sweep exercised the hidden-information surface', () => {
    let cycles = 0;
    const totals = new Map<string, number>();
    const windows = new Map<string, number>();
    for (const [seed, botSeed] of RUNS) {
      const { stats } = run(seed, botSeed);
      cycles += stats.cycles;
      for (const [k, v] of stats.events) totals.set(k, (totals.get(k) ?? 0) + v);
      for (const [k, v] of stats.windows) windows.set(k, (windows.get(k) ?? 0) + v);
    }
    // Guard against the bot silently degenerating into Pass/Decline loops.
    expect(cycles).toBeGreaterThanOrEqual(18);
    const required = ['SpecialistPlaced', 'PieceRelocated', 'InterventionInvoked', 'SpecialistRevealed', 'CardsDiscarded', 'PlanPrepared', 'PlanInvoked', 'SituationDeparted', 'PermanentMovedToReserve', 'RecoveryCompleted', 'ItemRevealed', 'NightStarted'];
    expect(required.filter((t) => !totals.get(t))).toEqual([]);
    const requiredWindows = ['interventionByFaceDownSource', 'duskOneSeatSubmitted', 'relocateFaceDown', 'disperseFaceDown', 'hiddenPreparedPlan', 'transferPreparations'];
    expect(requiredWindows.filter((w) => !windows.get(w))).toEqual([]);
  }, 600_000);
});
