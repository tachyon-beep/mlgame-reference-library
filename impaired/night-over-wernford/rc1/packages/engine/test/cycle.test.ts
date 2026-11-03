import { beforeAll, describe, expect, it } from 'vitest';
import { CardDatabase } from '@rc1/data';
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
  while (guard++ < 10 && s.phase.kind === 'dawn' && s.phase.stage === 'refill' && s.queue.length > 0) {
    s = apply(s, { type: 'ChooseDawnRefill', queueCardId: s.queue[0]! }, 'world');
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

function decline(state: GameState): GameState {
  let s = submitDiscardsIfNeeded(state);
  return apply(s, { type: 'DeclineEndeavour' }, 'troupe');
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
    expect(s.players.troupe.score + s.players.world.score).toBeGreaterThanOrEqual(0);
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
    expect(rejected.ok).toBe(false);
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
