import { beforeAll, describe, expect, it } from 'vitest';
import { CardDatabase } from '@rc1/data';
import { expectRejected } from './vectors/harness.ts';
import { resolveArrivals } from '../src/phases.ts';
import {
  createGame, makeContext, reduce, replay, replayHash, project,
  type Command, type CreateGameOptions, type GameState, type Seat,
} from '../src/index.ts';

let db: CardDatabase;
let ctx: ReturnType<typeof makeContext>;
const OPTS: CreateGameOptions = { gameId: 'cycle-1', seed: 'cycle-seed-01', players: { troupe: 'Ada', world: 'Bram' } };

beforeAll(() => {
  db = CardDatabase.load();
  ctx = makeContext(db);
});

function apply(state: GameState, command: Command, actor?: Seat): GameState {
  const result = reduce(ctx, state, command, actor);
  if (!result.ok) throw new Error(`${command.type}: ${result.error.code} ${result.error.message}`);
  return result.state;
}

function started(): GameState {
  let state = createGame(ctx, OPTS).state;
  state = apply(state, { type: 'FinishOpeningPlacement' }, 'world');
  return state;
}

function resolveDawnRefills(state: GameState): GameState {
  let s = state;
  let guard = 0;
  while (guard++ < 20 && s.phase.kind === 'dawn' && s.phase.stage === 'refill' && s.queue.length > 0) {
    s = apply(s, { type: 'ChooseDawnRefill', queueCardId: s.queue[0]! }, 'world');
  }
  // Interactive recovery: leave every reserved piece in reserve and every unbound Plan unbound.
  while (guard++ < 30 && s.phase.kind === 'dawn' && s.phase.stage === 'recovery') {
    const rec: any = s.pending.recovery;
    if (!rec) break;
    if (!rec.placed) s = apply(s, { type: 'PlaceReservedPermanents', assignments: s.reserve.map((r) => ({ permanentId: r.id, situationId: null })) }, 'world');
    const rec2: any = s.pending.recovery;
    if (!rec2) break;
    if (rec2.plans.troupe === null) s = apply(s, { type: 'RecoveryPlanDestinations', assignments: [] }, 'troupe');
    const rec3: any = s.pending.recovery;
    if (!rec3) break;
    if (rec3.plans.world === null) s = apply(s, { type: 'RecoveryPlanDestinations', assignments: [] }, 'world');
  }
  return s;
}

function passToDusk(state: GameState): GameState {
  let s = resolveDawnRefills(state);
  for (let i = 0; i < 8 && s.phase.kind === 'day'; i++) {
    s = apply(s, { type: 'Pass' });
  }
  expect(s.phase.kind).toBe('dusk');
  return s;
}

function submitDiscardsIfNeeded(state: GameState): GameState {
  let s = state;
  if (s.phase.kind !== 'dusk' || s.phase.stage !== 'discard') return s;
  for (const seat of ['troupe', 'world'] as Seat[]) {
    const hand = s.players[seat].hand;
    if (hand.length > 7) s = apply(s, { type: 'SubmitDiscards', cardIds: hand.slice(0, hand.length - 7) }, seat);
  }
  return s;
}

function resolveAftermathDecisions(state: GameState): GameState {
  let s = state;
  let guard = 0;
  while (guard++ < 30 && s.phase.kind === 'aftermath' && s.aftermath?.decision) {
    const d: any = s.aftermath.decision;
    if (d.kind === 'troupeReward') s = apply(s, { type: 'AftermathChoice', choice: { kind: 'troupeReward' } }, 'troupe');
    else if (d.kind === 'worldRewards') {
      const free = s.situations.filter((x) => x.live && !x.zone.holding);
      s = apply(s, { type: 'AftermathChoice', choice: { kind: 'worldRewards', placements: d.rewards.map((definitionId: string, i: number) => ({ definitionId, situationId: free[i]?.id ?? null })) } }, 'world');
    }
    else if (d.kind === 'cap') {
      const candidates = d.candidates as { id: string; amount: number }[];
      let best: string[] = [];
      let bestSum = 0;
      for (let mask = 0; mask < 1 << candidates.length; mask++) {
        const chosen = candidates.filter((_, i) => mask & (1 << i));
        const sum = chosen.reduce((n, c) => n + c.amount, 0);
        if (sum <= d.cap && sum > bestSum) { bestSum = sum; best = chosen.map((c) => c.id); }
      }
      s = apply(s, { type: 'AftermathChoice', choice: { kind: 'cap', pointIds: best } }, 'world');
    } else if (d.kind === 'sacrifice') {
      s = apply(s, { type: 'AftermathChoice', choice: { kind: 'sacrifice', situationIds: d.situations.slice(0, d.count) } }, 'world');
    } else break;
  }
  return s;
}

function decline(state: GameState): GameState {
  let s = submitDiscardsIfNeeded(state);
  s = apply(s, { type: 'DeclineEndeavour' }, 'troupe');
  return resolveAftermathDecisions(s);
}

describe('M2 cycle controller', () => {
  it('ends the Day after two consecutive passes and opens Dusk', () => {
    const s = passToDusk(started());
    expect(s.phase.kind).toBe('dusk');
    expect(s.phase.stage).toBe(s.players.troupe.hand.length > 7 || s.players.world.hand.length > 7 ? 'discard' : 'intel');
  });

  it('decline grants three responses, runs Aftermath and starts the next cycle', () => {
    let s = decline(passToDusk(started()));
    expect(s.meta.cycle).toBe(2);
    expect(s.phase.kind).toBe('day');
    expect(s.activeSeat).toBe('troupe');
    expect(s.players.world.resources.responses).toBe(0);
    expect(s.players.troupe.score).toBe(0);
    expect(s.players.world.recordedPoints).toHaveLength(0);
    expect(s.log.events.some((e) => e.type === 'CycleClosed')).toBe(true);
  });

  it('runs Dawn drift, refill-free arrival step and income on cycle 2', () => {
    let s = decline(passToDusk(started()));
    expect(s.meta.cycle).toBe(2);
    // By Dawn of cycle 2 the five starting Situations have drifted +1 (clamped).
    expect(s.players.troupe.resources.supplies).toBeGreaterThanOrEqual(8);
    expect(s.players.troupe.hand.length).toBeGreaterThanOrEqual(7);
    // World first on odd cycles, Troupe first on even cycles.
    expect(s.activeSeat).toBe('troupe');
  });

  it('supports core Day actions and turn alternation', () => {
    let s = started();
    expect(s.activeSeat).toBe('world');
    const before = s.players.world.resources.supplies;
    s = apply(s, { type: 'DayAction', action: { kind: 'GainSupplies' } }, 'world');
    expect(s.players.world.resources.supplies).toBe(Math.min(12, before + 2));
    expect(s.players.world.resources.dayActions).toBe(3);
    expect(s.phase.actionsLeft?.world).toBe(3);
    expect(s.activeSeat).toBe('troupe');
    const handBefore = s.players.troupe.hand.length;
    s = apply(s, { type: 'DayAction', action: { kind: 'DrawCard' } }, 'troupe');
    expect(s.players.troupe.hand.length).toBe(handBefore + 1);
    expect(s.activeSeat).toBe('world');
    // Wrong seat is rejected.
    const rejected = reduce(ctx, s, { type: 'DayAction', action: { kind: 'GainSupplies' } }, 'troupe');
    expectRejected(rejected, 'NOT_YOUR_TURN', "Not your turn");
  });

  it('steers, seals and introduces without breaking the loop', () => {
    // Steer (World's action, then turn passes).
    const s0 = started();
    const steerTarget = s0.situations.find((x) => x.position > 1)!;
    const steeredState = apply(s0, { type: 'DayAction', action: { kind: 'SteerSituation', situationId: steerTarget.id } }, 'world');
    expect(steeredState.situations.find((x) => x.id === steerTarget.id)!.position).toBe(steerTarget.position - 1);
    expect(steeredState.activeSeat).toBe('troupe');

    // Seal (World acting from a fresh Day with the other route open at the current position).
    let sealed: GameState | null = null;
    for (const sit of s0.situations) {
      const def = db.getSituation(sit.definitionId);
      for (const stage of ['approach', 'undertaking', 'securing'] as const) {
        const panel = def.positions[sit.position - 1];
        if (!panel) continue;
        for (const route of ['A', 'B'] as const) {
          const other = route === 'A' ? 'B' : 'A';
          if (!panel.routes[stage][other].closed) {
            const trial = reduce(ctx, s0, { type: 'DayAction', action: { kind: 'SealRoute', situationId: sit.id, stage, route } }, 'world');
            if (trial.ok) { sealed = trial.state; break; }
          }
        }
        if (sealed) break;
      }
      if (sealed) break;
    }
    expect(sealed).not.toBeNull();

    // Introduce (World's action from a fresh Day).
    const introduced = apply(s0, { type: 'DayAction', action: { kind: 'IntroduceSituation', queueCardId: s0.queue[0]! } }, 'world');
    expect(introduced.situations.length).toBe(6);
  });

  it('commits an endeavour, enters Night and withdraws into Aftermath', () => {
    let s = passToDusk(started());
    s = submitDiscardsIfNeeded(s);
    const party = [s.players.troupe.creatures[0]!.id];
    s = apply(s, { type: 'CommitEndeavour', situationId: s.situations[0]!.id, party, carried: [] }, 'troupe');
    expect(s.phase.kind).toBe('night');
    expect(s.night?.beatsRemaining).toBe(6);
    s = apply(s, { type: 'NightAction', action: { kind: 'Withdraw' } }, 'troupe');
    expect(s.meta.cycle).toBe(2);
    expect(s.phase.kind).toBe('day');
  });

  it('ends at cycle 10 through repeatedly declining', () => {
    let s = started();
    let guard = 0;
    while (s.meta.status === 'playing' && guard++ < 20) {
      s = passToDusk(s);
      s = decline(s);
    }
    expect(s.meta.status).toBe('ended');
    expect(s.phase.kind).toBe('ended');
    expect(guard).toBeLessThanOrEqual(10);
    expect(s.log.events.some((e) => e.type === 'AftermathDecisionOpened')).toBe(true);
  });

  it('concede ends the match immediately', () => {
    const s = apply(started(), { type: 'ConcedeMatch' }, 'troupe');
    expect(s.meta.status).toBe('ended');
    expect(s.phase.kind).toBe('ended');
    if (s.phase.kind === 'ended') expect(s.phase.result?.winner).toBe('world');
  });

  it('replays a scripted cycle deterministically', () => {
    const script: Command[] = [
      { type: 'FinishOpeningPlacement' },
      { type: 'Pass' },
      { type: 'Pass' },
      { type: 'DeclineEndeavour' },
    ];
    const a = replay(db, OPTS, script);
    const b = replay(db, OPTS, script);
    expect(a.hash).toBe(b.hash);
    expect(a.state.meta.cycle).toBe(2);
  });

  it('projects the new phase fields per viewer', () => {
    const s = decline(passToDusk(started()));
    const view = project(s, 'troupe');
    expect(view.phase.kind).toBe('day');
    expect(view.players.world.deck).toEqual([]);
    expect(view.players.troupe.hand.length).toBeGreaterThan(0);
    expect(view.players.world.hand).toEqual([]);
  });
});

describe('recovery pipeline', () => {
  it('World places reserved permanents and both seats reveal Plan destinations', () => {
    let s = started();
    const from = s.situations.find((x) => x.zone.powerSlot)!;
    const piece = from.zone.powerSlot!;
    from.zone.powerSlot = null;
    s.reserve.push(piece);
    const dest = s.situations.find((x) => !x.zone.powerSlot && x.id !== from.id)!;
    const planCard = db.cardsByFamily('troupePlan').find((c) => (c.window as any)?.kind === 'reply')!.id;
    s.players.troupe.preparedPlans.push({ cardId: planCard, mode: 'unbound', situationId: null, marker: 1, prepaid: true, knownIdentity: false });
    s.phase = { kind: 'dawn', stage: 'recovery' };
    s.recoveryDue = true;
    s.activeSeat = 'world';
    s.pending.recovery = { placed: false, plans: { troupe: null, world: [] }, revealed: false };

    s = apply(s, { type: 'PlaceReservedPermanents', assignments: [{ permanentId: piece.id, situationId: dest.id }] }, 'world');
    expect(s.reserve.some((r) => r.id === piece.id)).toBe(false);
    expect(s.situations.find((x) => x.id === dest.id)!.zone.powerSlot?.id).toBe(piece.id);
    expect(s.pending.recovery?.plans.troupe).toBeNull();

    const plan = s.players.troupe.preparedPlans.find((p) => p.mode === 'unbound')!;
    s = apply(s, { type: 'RecoveryPlanDestinations', assignments: [{ planId: plan.cardId, situationId: dest.id }] }, 'troupe');
    expect(s.phase.kind).toBe('day');
    const moved = s.players.troupe.preparedPlans.find((p) => p.cardId === plan.cardId)!;
    expect(moved.mode).toBe('placed');
    expect(moved.situationId).toBe(dest.id);
    expect(s.log.events.some((e) => e.type === 'RecoveryCompleted')).toBe(true);
  });

  it('rejects placing a reserved permanent into an occupied slot', () => {
    let s = started();
    const from = s.situations.find((x) => x.zone.powerSlot)!;
    const piece = from.zone.powerSlot!;
    from.zone.powerSlot = null;
    s.reserve.push(piece);
    const occupied = s.situations.find((x) => x.id !== from.id)!;
    occupied.zone.powerSlot = { ...piece, id: 'occupied-power' };
    s.phase = { kind: 'dawn', stage: 'recovery' };
    s.recoveryDue = true;
    s.activeSeat = 'world';
    s.pending.recovery = { placed: false, plans: { troupe: [], world: [] }, revealed: false };
    const result = reduce(ctx, s, { type: 'PlaceReservedPermanents', assignments: [{ permanentId: piece.id, situationId: occupied.id }] }, 'world');
    expectRejected(result, 'ILLEGAL_TARGET', "Power slot is occupied");
  });
});

describe('unique powers and copy replacement', () => {
  it('deploys a power card onto its own token copy keeping state', () => {
    let s = started();
    const sit = s.situations.find((x) => x.zone.powerSlot)!;
    const token = sit.zone.powerSlot!;
    token.isToken = true;
    token.strain = 2; token.used = true; token.face = 'down';
    const cardId = token.definitionId;
    s.players.world.hand.push(cardId);
    s.players.world.resources.supplies = 10;
    s = apply(s, { type: 'DayAction', action: { kind: 'DeployCard', cardId, situationId: sit.id } }, 'world');
    const next = s.situations.find((x) => x.id === sit.id)!.zone.powerSlot!;
    expect(next.isToken).toBe(false);
    expect(next.strain).toBe(2);
    expect(next.used).toBe(true);
    expect(next.face).toBe('down');
    expect(s.log.events.some((e) => e.type === 'PowerCopyReplaced')).toBe(true);
  });

  it('summons a named power from the reserve into a freeing slot', () => {
    let s = started();
    const seedSit = s.situations.find((x) => x.zone.powerSlot)!;
    const power = seedSit.zone.powerSlot!;
    seedSit.zone.powerSlot = null;
    power.strain = 2;
    s.reserve.push(power);
    const def = db.situations.find((d) => d.escalation.some((e) => e.type === 'powerToken' && e.powerId === 'custodian-under-water'))!;
    const sit = { id: 'summon-sit', definitionId: def.id, position: 3, creationOrder: 99, tier: def.tier, seals: [], holdMarker: 'unused' as const, intel: 0, zone: { powerSlot: null, support: [], holding: null }, attached: [], live: true };
    s.situations.push(sit);
    const events: any[] = [];
    resolveArrivals(ctx, s, sit, 3, events);
    const placed = s.situations.find((x) => x.id === 'summon-sit')!.zone.powerSlot;
    expect(placed?.id).toBe(power.id);
    expect(placed?.strain).toBe(2);
    expect(events.some((e) => e.type === 'PowerSummoned')).toBe(true);
  });

});

describe('M3 Day-only Plan effects', () => {
  function troupeTurn(state: GameState): GameState {
    return apply(state, { type: 'Pass' }, state.activeSeat!);
  }
  function forceHand(state: GameState, seat: Seat, cardId: string): void {
    const p = state.players[seat];
    p.hand = p.hand.filter((c) => c !== cardId);
    p.hand.push(cardId);
  }
  const cardBy = (name: string) => db.cards.find((c) => c.rulesName === name && (c.family === 'troupePlan' || c.family === 'worldPlan'))!;

  it('creates a covenant holding (Friends at the Archive)', () => {
    let s = troupeTurn(started());
    const card = cardBy('Friends at the Archive');
    forceHand(s, 'troupe', card.id);
    const supplies = s.players.troupe.resources.supplies;
    s = apply(s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: card.id } }, 'troupe');
    expect(s.covenant.holdings.some((h) => h.rulesName === 'Friends at the Archive')).toBe(true);
    expect(s.players.troupe.resources.supplies).toBe(supplies - Number(card.cost));
    expect(s.log.events.some((e) => e.type === 'HoldingGained')).toBe(true);
  });

  it('enhances an existing covenant holding', () => {
    let s = troupeTurn(started());
    const card = cardBy('Friends at the Archive');
    forceHand(s, 'troupe', card.id);
    const hc = db.cards.find((c) => c.family === 'holding' && c.rulesName === 'Friends at the Archive')!;
    s.covenant.holdings.push({ kind: 'holding', id: 'friends-1', definitionId: hc.id, rulesName: hc.rulesName, controller: 'troupe', owner: 'troupe', face: 'up', isToken: true, role: 'starting' });
    s = apply(s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: card.id, choices: { capability: 'lore' } } }, 'troupe');
    const upgraded = s.covenant.holdings.find((h) => h.id === 'friends-1')!;
    expect(upgraded.upgrades?.some((u) => u.capability === 'lore')).toBe(true);
    expect(upgraded.upgrades?.find((u) => u.capability === 'lore')?.level).toBe(2); // printed Lore 1 + 1
    expect(s.log.events.some((e) => e.type === 'HoldingEnhanced')).toBe(true);
  });

  it('Establishes a new World holding in a live zone', () => {
    let s = started();
    const card = cardBy('Establish a Holding');
    forceHand(s, 'world', card.id);
    const empty = s.situations.find((x) => !x.zone.holding)!;
    s = apply(s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: card.id, choices: { holdingName: 'The Black Ledger', situationId: empty.id } } }, 'world');
    expect(s.situations.find((x) => x.id === empty.id)!.zone.holding?.rulesName).toBe('The Black Ledger');
    expect(s.log.events.some((e) => e.type === 'HoldingGained')).toBe(true);
  });

  it('plays Windfall for +3 Supplies (capped)', () => {
    let s = started();
    const card = cardBy('Windfall');
    forceHand(s, 'world', card.id);
    const before = s.players.world.resources.supplies;
    s = apply(s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: card.id } }, 'world');
    expect(s.players.world.resources.supplies).toBe(Math.min(12, before + 3));
  });

  it('draws three and discards one (Read the Whole Dispatch)', () => {
    let s = troupeTurn(started());
    const card = cardBy('Read the Whole Dispatch');
    forceHand(s, 'troupe', card.id);
    const handBefore = s.players.troupe.hand.length;
    const discardId = s.players.troupe.hand.find((c) => c !== card.id)!;
    s = apply(s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: card.id, choices: { discardCardIds: [discardId] } } }, 'troupe');
    expect(s.players.troupe.hand.length).toBe(handBefore - 1 + 2); // card leaves hand, 3 drawn, 1 discarded
    expect(s.players.troupe.discard).toContain(discardId);
  });
});

describe('holding profiles and Hire', () => {
  it('stores the printed profile at Hire (Enhancements aggregate later)', () => {
    let s = started();
    // Give the Troupe a turn and a holding with an enhanced profile.
    s = apply(s, { type: 'Pass' }, 'world');
    const hc = db.cards.find((c) => c.rulesName === "The Hedge Tutor's Hearth")!;
    s.covenant.holdings.push({ kind: 'holding', id: 'h-upgraded', definitionId: hc.id, rulesName: hc.rulesName, controller: 'troupe', owner: 'troupe', face: 'up', isToken: true, role: 'starting', upgrades: [{ capability: 'lore', level: 2 }] });
    s.players.troupe.resources.supplies = 10;
    s = apply(s, { type: 'DayAction', action: { kind: 'HireGrog', holdingId: 'h-upgraded' } }, 'troupe');
    const grog = s.covenant.grogs.at(-1)!;
    const lore = grog.capabilities?.find((c) => c.capability === 'lore');
    expect(lore?.level).toBe(1); // printed profile stored; Enhancements aggregate at allocation
  });
});

describe('holding choice, tool passive and hand-Plan cost', () => {
  it('Willing Hand records the chosen capability at Hire', () => {
    let s = started();
    s = apply(s, { type: 'Pass' }, 'world');
    const holding = db.cards.find((c) => c.family === 'holding' && c.rulesName === 'Well Regarded')!;
    s.covenant.holdings.push({ kind: 'holding', id: 'willing-hand', definitionId: holding.id, rulesName: holding.rulesName, controller: 'troupe', owner: 'troupe', face: 'up', isToken: true, role: 'starting' });
    s.players.troupe.resources.supplies = 9;
    s = apply(s, { type: 'DayAction', action: { kind: 'HireGrog', holdingId: 'willing-hand', choices: { capability: 'force' } } }, 'troupe');
    const grog = s.covenant.grogs.at(-1)!;
    expect(grog.rulesName).toBe('Willing Hand');
    expect(grog.capabilities).toEqual([{ capability: 'force', level: 1 }]);
  });

  it('Covenant Workbench makes tool deployment Cheap 1', () => {
    let s = started();
    s = apply(s, { type: 'Pass' }, 'world');
    const workbench = db.cards.find((c) => c.family === 'tool' && c.rulesName === 'Covenant Workbench')!;
    const other = db.cards.find((c) => c.family === 'tool' && c.rulesName !== 'Covenant Workbench' && c.cost != null)!;
    s.players.troupe.hand.push(workbench.id, other.id);
    s.players.troupe.resources.supplies = 10;
    s = apply(s, { type: 'DayAction', action: { kind: 'DeployCard', cardId: workbench.id } }, 'troupe');
    expect(s.players.troupe.resources.supplies).toBe(8);
    s = apply(s, { type: 'Pass' }, 'world');
    s = apply(s, { type: 'DayAction', action: { kind: 'DeployCard', cardId: other.id } }, 'troupe');
    expect(s.players.troupe.resources.supplies).toBe(8 - Math.max(0, Number(other.cost) - 1));
  });
});

describe('panel effects', () => {
  const addSituation = (state: GameState, defId: string, position: number) => {
    const def = db.getSituation(defId);
    state.situations.push({ id: `panel-${position}`, definitionId: def.id, position, creationOrder: 90 + position, tier: def.tier, seals: [], holdMarker: 'unused', fundingMarker: 'unused', intel: 0, zone: { powerSlot: null, support: [], holding: null }, attached: [], live: true });
  };

  it('Provisioning raises Day Gain Supplies to 3', () => {
    let s = started();
    addSituation(s, 'a-season-of-open-tables', 1);
    s.players.world.resources.supplies = 5;
    s = apply(s, { type: 'DayAction', action: { kind: 'GainSupplies' } }, 'world');
    expect(s.players.world.resources.supplies).toBe(8);
  });

  it('News at the tables raises Day Draw to 2', () => {
    let s = started();
    addSituation(s, 'a-season-of-open-tables', 3);
    s = apply(s, { type: 'Pass' }, 'world');
    const before = s.players.troupe.hand.length;
    s = apply(s, { type: 'DayAction', action: { kind: 'DrawCard' } }, 'troupe');
    expect(s.players.troupe.hand.length).toBe(before + 2);
  });

  it('Reorganisation makes a positive Day Supply payment Costly 1', () => {
    let s = started();
    addSituation(s, 'the-boundaries-that-moved', 2);
    const target = s.situations.find((x) => x.position > 1)!;
    const supplies = s.players.world.resources.supplies;
    s = apply(s, { type: 'DayAction', action: { kind: 'SteerSituation', situationId: target.id } }, 'world');
    expect(s.players.world.resources.supplies).toBe(supplies - 2);
  });

  it('Open exchange makes preparing a Plan Cheap 1 at the Tower III', () => {
    let s = started();
    addSituation(s, 'the-working-at-the-unfinished-tower', 3);
    s = apply(s, { type: 'Pass' }, 'world');
    const plan = db.cardsByFamily('troupePlan').find((c) => (c.window as any)?.kind === 'reply')!;
    s.players.troupe.hand.push(plan.id);
    const supplies = s.players.troupe.resources.supplies;
    s = apply(s, { type: 'DayAction', action: { kind: 'PreparePlan', cardId: plan.id, situationId: s.situations[0]!.id } }, 'troupe');
    expect(s.players.troupe.resources.supplies).toBe(supplies - Math.max(0, Number(plan.cost ?? 0) - 1));
  });
});


describe('prepared Plan projection', () => {
  it('hides an unknown Plan identity from the opponent and shows revealed identities', () => {
    let s = started();
    const plan = db.cardsByFamily('troupePlan').find((c) => (c.window as any)?.kind === 'reply')!;
    s.players.troupe.preparedPlans.push({ cardId: plan.id, mode: 'placed', situationId: s.situations[0]!.id, marker: 1, prepaid: true, knownIdentity: false });
    const playerView = project(s, 'troupe') as any;
    const oppView = project(s, 'world') as any;
    expect(playerView.players.troupe.preparedPlans[0].cardId).toBe(plan.id);
    expect(oppView.players.troupe.preparedPlans[0].cardId).toBe('hidden');
    s.players.troupe.preparedPlans[0]!.knownIdentity = true;
    expect((project(s, 'world') as any).players.troupe.preparedPlans[0].cardId).toBe(plan.id);
  });
});
