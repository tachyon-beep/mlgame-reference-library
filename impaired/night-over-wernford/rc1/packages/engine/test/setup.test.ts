import { beforeAll, describe, expect, it } from 'vitest';
import { CardDatabase } from '@rc1/data';
import { expectRejected } from './vectors/harness.ts';
import {
  createGame, legalCommands, legalFor, makeContext, project, reduce, replay, replayHash,
  type CreateGameOptions, type GameState, type Seat,
} from '../src/index.ts';

const OPTS: CreateGameOptions = { gameId: 'game-1', seed: 'test-seed-001', players: { troupe: 'Ada', world: 'Bram' } };

let db: CardDatabase;
let ctx: ReturnType<typeof makeContext>;
let base: GameState;
let setupEvents: GameState['log']['events'];

beforeAll(() => {
  db = CardDatabase.load();
  ctx = makeContext(db);
  const created = createGame(ctx, OPTS);
  base = created.state;
  setupEvents = created.events;
});

function positionNumber(label: string): number {
  return { I: 1, II: 2, III: 3, IV: 4, V: 5 }[label] ?? 0;
}

function placeSpecialist(state: GameState, index = 0): GameState {
  const spec = db.cardsByFamily('specialist')[index]!;
  const sit = state.situations[0]!;
  const result = reduce(ctx, state, { type: 'PlaceOpeningSpecialist', situationId: sit.id, profileId: spec.id, face: index === 0 ? 'down' : 'up' });
  if (!result.ok) throw new Error(result.error.message);
  return result.state;
}

describe('RC1.0 setup pipeline (M1)', () => {
  it('deals five minors at I, II, III, I, II in public order', () => {
    expect(base.phase.kind).toBe('setup');
    expect(base.situations).toHaveLength(5);
    expect(base.situations.map((s) => s.position)).toEqual([1, 2, 3, 1, 2]);
    expect(base.situations.map((s) => db.getSituation(s.definitionId).tier)).toEqual(Array(5).fill('minor'));
    expect(base.situations.map((s) => s.creationOrder)).toEqual([1, 2, 3, 4, 5]);
    expect(new Set(base.situations.map((s) => s.definitionId)).size).toBe(5);
  });

  it('creates the 13-card queue and 12-card aside', () => {
    expect(base.queue).toHaveLength(13);
    expect(base.aside).toHaveLength(12);
    const all = new Set([...base.situations.map((s) => s.definitionId), ...base.queue, ...base.aside]);
    expect(all.size).toBe(30);
  });

  it('places the seed power at the first position-II Situation', () => {
    const firstTwo = base.situations.filter((s) => s.position === 2).sort((a, b) => a.creationOrder - b.creationOrder)[0]!;
    expect(firstTwo.zone.powerSlot?.definitionId).toBe('custodian-under-water');
    expect(firstTwo.zone.powerSlot?.isToken).toBe(false);
    expect(firstTwo.zone.powerSlot?.strain).toBe(0);
  });

  it('starts with Gatehouse and six Troupe crew', () => {
    expect(base.covenant.holdings).toHaveLength(1);
    expect(base.covenant.holdings[0]?.rulesName).toBe("Greybank's Gatehouse");
    expect(base.players.troupe.creatures).toHaveLength(6);
    expect(base.players.troupe.creatures.every((c) => c.effort === 0)).toBe(true);
  });

  it('resolves opening arrivals up to each starting position', () => {
    const arrivalEvents = setupEvents.filter((e) => e.type === 'ArrivalCreated');
    let expected = 0;
    for (const sit of base.situations) {
      const def = db.getSituation(sit.definitionId);
      expected += def.escalation.filter((e) => positionNumber(e.position) <= sit.position).length;
    }
    // All dealt positions are I..III and capacity (holding 1, power 1, support 4) is enough for the dealt minors.
    expect(arrivalEvents.length).toBe(expected);
    expect(base.situations.some((s) => s.zone.holding !== null || s.zone.support.length > 0)).toBe(true);
  });

  it('allows at most three opening specialist placements', () => {
    let state = base;
    const descriptors = legalFor(db, state, 'world');
    expect(descriptors.some((d) => d.commandType === 'PlaceOpeningSpecialist')).toBe(true);
    state = placeSpecialist(state, 0);
    state = placeSpecialist(state, 1);
    state = placeSpecialist(state, 2);
    expect(state.pending.setup?.placementsLeft).toBe(0);
    const fourth = reduce(ctx, state, { type: 'PlaceOpeningSpecialist', situationId: state.situations[1]!.id, profileId: db.cardsByFamily('specialist')[3]!.id, face: 'up' });
    expectRejected(fourth, 'ILLEGAL_COMMAND', "No opening placements remain");
  });

  it('redacts hidden placements from the Troupe projection', () => {
    const state = placeSpecialist(base, 0);
    const troupeView = project(state, 'troupe');
    const worldView = project(state, 'world');
    const placed = state.situations[0]!.zone.support.at(-1)!;
    const fromTroupe = troupeView.situations[0].zone.support.at(-1);
    const fromWorld = worldView.situations[0].zone.support.at(-1);
    expect(placed.face).toBe('down');
    expect(fromTroupe.rulesName).toBe('Hidden');
    expect(fromWorld.definitionId).toBe(placed.definitionId);
  });

  it('finishes setup into the first Dawn: 8 Supplies, 6 cards, 4 actions, World first', () => {
    const placed = placeSpecialist(placeSpecialist(base, 0), 1);
    const finished = reduce(ctx, placed, { type: 'FinishOpeningPlacement' });
    expect(finished.ok).toBe(true);
    if (!finished.ok) return;
    const s = finished.state;
    expect(s.meta.status).toBe('playing');
    expect(s.phase.kind).toBe('day');
    expect(s.activeSeat).toBe('world');
    expect(s.phase.actionsLeft).toEqual({ troupe: 4, world: 4 });
    expect(s.players.troupe.resources.supplies).toBe(8);
    expect(s.players.world.resources.supplies).toBe(8);
    expect(s.players.troupe.resources.vis).toBe(2);
    expect(s.players.troupe.hand).toHaveLength(6);
    expect(s.players.world.hand).toHaveLength(6);
    expect(s.players.troupe.deck).toHaveLength(34);
    expect(s.players.world.deck).toHaveLength(34);
    expect(s.players.troupe.creatures.every((c) => c.effort === 2)).toBe(true);
    expect(s.pending.setup).toBeUndefined();
    expect(finished.events.some((e) => e.type === 'DawnResolved')).toBe(true);
  });

  it('rejects deal/placement after setup closes', () => {
    let state = placeSpecialist(base, 0);
    const finished = reduce(ctx, state, { type: 'FinishOpeningPlacement' });
    if (!finished.ok) throw new Error('finish failed');
    const late = reduce(ctx, finished.state, { type: 'PlaceOpeningSpecialist', situationId: finished.state.situations[0]!.id, profileId: db.cardsByFamily('specialist')[0]!.id, face: 'up' });
    expectRejected(late, 'WRONG_PHASE', "Opening specialists are only placed during setup");
  });
});

describe('determinism and replay', () => {
  it('produces the same initial state for the same seed', () => {
    const a = createGame(ctx, OPTS).state;
    const b = createGame(ctx, OPTS).state;
    expect(replayHash(a)).toBe(replayHash(b));
  });

  it('differs for a different seed', () => {
    const a = createGame(ctx, OPTS).state;
    const b = createGame(ctx, { ...OPTS, seed: 'another-seed' }).state;
    expect(replayHash(a)).not.toBe(replayHash(b));
  });

  it('replays the same command sequence to the same hash', () => {
    const commands = [
      { type: 'PlaceOpeningSpecialist' as const, situationId: base.situations[0]!.id, profileId: db.cardsByFamily('specialist')[0]!.id, face: 'down' as const },
      { type: 'FinishOpeningPlacement' as const },
      { type: 'Pass' as const },
    ];
    const r1 = replay(db, OPTS, commands);
    const r2 = replay(db, OPTS, commands);
    expect(r1.hash).toBe(r2.hash);
    expect(r1.state.phase.kind).toBe('day');
    expect(r1.events.length).toBeGreaterThan(setupEvents.length);
  });

  it('does not mutate the input state', () => {
    const before = replayHash(base);
    reduce(ctx, base, { type: 'PlaceOpeningSpecialist', situationId: base.situations[0]!.id, profileId: db.cardsByFamily('specialist')[0]!.id, face: 'up' });
    expect(replayHash(base)).toBe(before);
  });
});


describe('setup command authority', () => {
  it('offers opening placement and Finish only to the World seat', () => {
    let s = createGame(ctx, { gameId: 'setup-legal', seed: 'vector-seed-01', players: { troupe: 'T', world: 'W' } }).state;
    const world = legalCommands(ctx, s, 'world').filter((c) => c.enabled !== false).map((c) => c.commandType);
    const troupe = legalCommands(ctx, s, 'troupe').filter((c) => c.enabled !== false).map((c) => c.commandType);
    expect(world).toContain('FinishOpeningPlacement');
    expect(world).toContain('PlaceOpeningSpecialist');
    expect(troupe).not.toContain('FinishOpeningPlacement');
    expect(troupe).not.toContain('PlaceOpeningSpecialist');
  });
});
