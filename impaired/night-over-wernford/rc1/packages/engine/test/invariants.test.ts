/**
 * C1 legal-walk invariant fuzz and run-twice determinism.
 *
 * Seeded games are driven through `reduce` with moves drawn from two independent generators —
 * `legalCommands` (enabled descriptors' `input.example` / `input.options`) and the testkit bot's
 * candidates — and `checkInvariants` runs after every accepted command. A failure names the game
 * seed, bot seed and command index; `walk({ seed, botSeed, maxCommands, legalShare })` (from
 * `@rc1/testkit`) replays it deterministically.
 */
import { describe, expect, it } from 'vitest';
import { CardDatabase } from '@rc1/data';
import { createGame, makeContext, project, reduce, replay, replayHash, type GameState, type Seat } from '../src/index.ts';
import { apply, checkInvariants, committed, started, submitNeeded, toDusk, walk, type Walk } from '@rc1/testkit';

const db = CardDatabase.load();
const ctx = makeContext(db);
const SEATS: Seat[] = ['troupe', 'world'];

// [game seed, bot seed, share of moves taken from legalCommands rather than the bot]
const RUNS: [string, number, number][] = Array.from({ length: 14 }, (_, i) => [`inv-seed-${i}`, 7919 * (i + 1), [0.15, 0.3, 0.6][i % 3]!]);
const MAX_COMMANDS = 450;
const cache = new Map<string, Walk>();
const run = (seed: string, botSeed: number, share = 0.3) => {
  if (!cache.has(seed)) cache.set(seed, walk({ seed, botSeed, maxCommands: MAX_COMMANDS, legalShare: share }));
  return cache.get(seed)!;
};

describe('C1 legal-walk invariant fuzz', () => {
  for (const [seed, botSeed, share] of RUNS) {
    it(`invariants hold after every command: ${seed}`, () => {
      const w = run(seed, botSeed, share);
      if (process.env.INV_DEBUG) console.log(seed, w.steps.length, w.final.meta.cycle, w.ended, JSON.stringify(w.final.phase.result));
      expect(w.problems).toEqual([]);
      expect(w.steps.length).toBeGreaterThan(40);
    }, 60_000);
  }
  it('the walks cover several cycles and finished games', () => {
    const walks = RUNS.map(([seed, botSeed, share]) => run(seed, botSeed, share));
    if (process.env.INV_DEBUG) console.log('commands', walks.reduce((n, w) => n + w.steps.length, 0), 'cycles', walks.reduce((n, w) => n + w.final.meta.cycle, 0));
    expect(walks.reduce((n, w) => n + w.final.meta.cycle, 0)).toBeGreaterThanOrEqual(3 * RUNS.length);
    expect(walks.some((w) => w.ended)).toBe(true);
  }, 120_000);
});

/** Seed power (non-token, face up) of a started game, with its Situation. */
function seedPower(s: GameState) {
  const sit = s.situations.find((x) => x.zone.powerSlot && !x.zone.powerSlot.isToken)!;
  return { sit, power: sit.zone.powerSlot! };
}
/** SHORTCUT: the seed power starts at Strain 2 — its next Drive breaks it; Contain/discharge have Strain to remove. */
function strainedPowerScenario(): GameState {
  const s = started();
  seedPower(s).power.strain = 2;
  return s;
}
/** The strained seed power's Situation is the Night's target, with Bran (Force 2) and Aelia (Magic 2) in the party:
 * a committed Force contribution fires its Drive (Strain 3, break) and a clean anchor can break it too. */
function nightAtStrainedPowerScenario(): GameState {
  let s = submitNeeded(toDusk(strainedPowerScenario()));
  const party = s.players.troupe.creatures.filter((c) => ['bran', 'aelia', 'tomas'].includes(c.definitionId)).map((c) => c.id);
  s = apply(s, { type: 'CommitEndeavour', situationId: seedPower(s).sit.id, party, carried: [] }, 'troupe');
  return s;
}
/**
 * Paid in Advance attached (through reduce) to the seed power, whose Situation is then put at its final
 * position (SHORTCUT) so it concludes at the first Aftermath: the host goes to the reserve holding the
 * attachment (`attachmentsHeld`) and recovery can bring both back.
 */
function attachmentScenario(): GameState {
  let s = started();
  const world = s.players.world;
  if (!world.hand.includes('paid-in-advance')) { world.deck.splice(world.deck.indexOf('paid-in-advance'), 1); world.hand.push('paid-in-advance'); }
  s = apply(s, { type: 'DayAction', action: { kind: 'DeployCard', cardId: 'paid-in-advance', targetId: seedPower(s).power.id } }, 'world');
  const { sit } = seedPower(s);
  sit.position = db.getSituation(sit.definitionId).positions.length;
  return s;
}

describe('C1 scenario-seeded walks', () => {
  const SCENARIOS: [string, () => GameState][] = [['strained-power', strainedPowerScenario], ['night-at-strained-power', nightAtStrainedPowerScenario], ['attachment', attachmentScenario]];
  const walks = new Map<string, Walk>();
  const runScenario = (name: string, build: () => GameState, i: number) => {
    const key = `${name}-${i}`;
    if (!walks.has(key)) walks.set(key, walk({ seed: `scenario-${key}`, botSeed: 104729 * (i + 1) + name.length, maxCommands: 250, legalShare: [0.3, 0.6][i % 2]!, initial: build() }));
    return walks.get(key)!;
  };
  for (const [name, build] of SCENARIOS) {
    for (let i = 0; i < 3; i++) {
      it(`invariants hold from scenario ${name} #${i}`, () => {
        const w = runScenario(name, build, i);
        expect(w.problems).toEqual([]);
      }, 60_000);
    }
  }
  it('the scenario walks reach broken powers, held attachments, Contain and discharge', () => {
    const total = (type: string) => [...walks.values()].reduce((n, w) => n + (w.stats.events.get(type) ?? 0), 0);
    const sum = (f: (w: Walk) => number) => [...walks.values()].reduce((n, w) => n + f(w), 0);
    for (const [name, build] of SCENARIOS) for (let i = 0; i < 3; i++) runScenario(name, build, i);
    if (process.env.INV_DEBUG) console.log(['PowerBroke', 'PowerContained', 'ContainmentDischarged', 'AttachmentFollowedHost', 'AttachmentRecovered'].map((t) => `${t}=${total(t)}`).join(' '), 'broken', sum((w) => w.stats.statesWithBrokenPower), 'held', sum((w) => w.stats.statesWithAttachmentsHeld));
    expect(total('PowerBroke')).toBeGreaterThan(0);
    expect(sum((w) => w.stats.statesWithBrokenPower)).toBeGreaterThan(0);
    expect(total('PowerContained')).toBeGreaterThan(0);
    expect(total('ContainmentDischarged')).toBeGreaterThan(0);
    expect(total('AttachmentFollowedHost')).toBeGreaterThan(0);
    expect(sum((w) => w.stats.statesWithAttachmentsHeld)).toBeGreaterThan(0);
  }, 120_000);
});

describe('C1 run-twice determinism', () => {
  const [seed, botSeed, share] = RUNS[1]!;
  const opts = { gameId: `inv-${botSeed}`, seed, players: { troupe: 'T', world: 'W' } };
  it('the same seeded command sequence yields identical hashes and projections, live and via replay()', () => {
    const first = run(seed, botSeed, share);
    // Re-drive the recorded steps through reduce from a fresh createGame.
    let s = createGame(ctx, opts).state;
    for (const [i, step] of first.steps.entries()) {
      const r = reduce(ctx, s, step.command, step.actor);
      if (!r.ok) throw new Error(`replay diverged at command#${i + 1}: ${r.error.message}`);
      s = r.state;
      if ((i + 1) % 50 === 0) expect(replayHash(s), `hash at command#${i + 1}`).toBe(replayHash(first.states[i + 1]!));
    }
    expect(replayHash(s)).toBe(replayHash(first.final));
    for (const seat of SEATS) expect(project(s, seat)).toEqual(project(first.final, seat));
    expect(s).toEqual(first.final);
    // A second independent walk with the same seeds picks the same moves.
    const again = walk({ seed, botSeed, maxCommands: MAX_COMMANDS, legalShare: share });
    expect(again.steps).toEqual(first.steps);
    expect(replayHash(again.final)).toBe(replayHash(first.final));
    // The exported replay() over { command, actor } steps rebuilds the same game and log.
    const rebuilt = replay(db, opts, first.steps);
    expect(rebuilt.hash).toBe(replayHash(first.final));
    expect(rebuilt.events).toEqual(first.final.log.events);
    for (const seat of SEATS) expect(project(rebuilt.state, seat)).toEqual(project(first.final, seat));
  }, 60_000);
});

describe('C1 bugs found by the invariant walk', () => {
  it('declining the Reply to a Night Reconnoitre appends its events to the log once', () => {
    let s = committed();
    s = apply(s, { type: 'NightAction', action: { kind: 'Reconnoitre', personId: s.night!.party[0]!, mode: 'intel' } }, 'troupe');
    expect(s.pending.nightAction).toBeTruthy();
    const before = s.log.events.length;
    const r = reduce(ctx, s, { type: 'DeclineReply' }, 'troupe');
    expect(r.ok).toBe(true);
    if (!r.ok) return;
    expect(r.state.log.events.length).toBe(before + r.events.length);
    expect(r.state.log.seq).toBe(r.state.log.events.at(-1)!.seq + 1);
    expect(checkInvariants(r.state, s, { db, events: r.events })).toEqual([]);
  });
});

describe('C1 bugs found by the invariant walk: logged payloads', () => {
  it('DuskStarted keeps the submitted flags it was emitted with', () => {
    let s = started();
    const p = s.players.world; while (p.hand.length < 9) p.hand.push(p.deck.shift()!);
    s = toDusk(s);
    const ev = () => [...s.log.events].reverse().find((e) => e.type === 'DuskStarted')!;
    expect(ev().payload).toEqual({ submitted: { troupe: true, world: false } });
    s = apply(s, { type: 'SubmitDiscards', cardIds: s.players.world.hand.slice(0, 2) }, 'world');
    expect(ev().payload).toEqual({ submitted: { troupe: true, world: false } });
  });
});
