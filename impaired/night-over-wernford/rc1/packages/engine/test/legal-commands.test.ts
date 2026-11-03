/**
 * C3-6 `legalCommands`: seat- and phase-correct, affordability-aware descriptors, including the
 * open Aftermath decisions. The property test drives seeded games through `reduce` (the shared bot
 * from the hidden-information sweep) and checks, in every visited state and for both seats:
 *  - every descriptor listed as enabled carries an example payload the engine accepts;
 *  - every command the bot finds that the engine accepts from a seat is listed as enabled.
 */
import { describe, expect, it } from 'vitest';
import { commandTypeKey, createGame, legalCommands, reduce, type GameState, type Seat } from '../src/index.ts';
import { apply, ctx, started } from './vectors/harness.ts';
import { candidates, rng } from './bot.ts';

const SEATS: Seat[] = ['troupe', 'world'];
const listed = (s: GameState, seat: Seat) => legalCommands(ctx, s, seat);
const enabledTypes = (s: GameState, seat: Seat) => new Set(listed(s, seat).filter((d) => d.enabled).map((d) => d.commandType));

describe('C3-6 legalCommands descriptors', () => {
  it('offers each seat only its own Day actions', () => {
    const s = started();
    expect(s.activeSeat).toBe('world');
    const world = listed(s, 'world').map((d) => d.commandType);
    for (const troupeOnly of ['Reconnoitre', 'Distil', 'Rest', 'Disperse']) expect(world).not.toContain(`DayAction:${troupeOnly}`);
    expect(world).toContain('DayAction:SealRoute');
    const troupe = listed(s, 'troupe');
    for (const worldOnly of ['SteerSituation', 'SealRoute', 'RecruitSpecialist', 'RelocatePiece']) expect(troupe.map((d) => d.commandType)).not.toContain(`DayAction:${worldOnly}`);
    // Not the Troupe's turn: its controls are listed disabled with a reason.
    const rest = troupe.find((d) => d.commandType === 'DayAction:Rest')!;
    expect(rest.enabled).toBe(false);
    expect(rest.reason).toMatch(/turn/i);
  });

  it('marks an unaffordable action disabled with the engine reason', () => {
    const s = started();
    s.activeSeat = 'troupe';
    s.players.troupe.resources.supplies = 1;
    const distil = listed(s, 'troupe').find((d) => d.commandType === 'DayAction:Distil')!;
    expect(distil.enabled).toBe(false);
    expect(distil.reason).toBe('Distil costs 2 Supplies.');
    const disperse = listed(s, 'troupe').find((d) => d.commandType === 'DayAction:Disperse')!;
    expect(disperse.enabled).toBe(false);
    const rest = listed(s, 'troupe').find((d) => d.commandType === 'DayAction:Rest')!;
    expect(rest.enabled).toBe(true);
    expect(reduce(ctx, s, rest.input!.example as any, 'troupe').ok).toBe(true);
  });

  it('lists an open Aftermath decision only for its owner, with the inputs it needs', () => {
    let s = started();
    // Six live Situations at the Aftermath: the World must sacrifice one.
    const extra = structuredClone(s.situations[0]!);
    extra.id = 's-extra'; extra.creationOrder = 99;
    s.situations.push(extra);
    while (s.phase.kind === 'day') s = apply(s, { type: 'Pass' });
    s = apply(s, { type: 'DeclineEndeavour' }, 'troupe');
    while (s.aftermath?.step === 1 && !s.aftermath.decision) s = apply(s, { type: 'AftermathChoice', choice: { kind: 'endStep1' } }, 'world');
    expect(s.aftermath?.decision?.kind).toBe('sacrifice');
    const world = listed(s, 'world').find((d) => d.commandType === 'AftermathChoice:sacrifice')!;
    expect(world.enabled).toBe(true);
    expect(world.input).toMatchObject({ count: 1 });
    expect((world.input!.situations as string[]).length).toBe(6);
    expect(listed(s, 'troupe').map((d) => d.commandType)).not.toContain('AftermathChoice:sacrifice');
    expect(reduce(ctx, s, world.input!.example as any, 'world').ok).toBe(true);
  });
});

describe('C3-6 property: legalCommands agrees with reduce on reachable states', () => {
  const RUNS: [string, number, number][] = [['legal-seed-a', 11, 220], ['legal-seed-b', 29, 220], ['legal-seed-c', 57, 220], ['legal-seed-d', 1234, 220]];
  for (const [seed, botSeed, maxCommands] of RUNS) {
    it(`seed ${seed}`, () => {
      const rand = rng(botSeed);
      const probeRand = rng(botSeed ^ 0x5bd1e995);
      let s = createGame(ctx, { gameId: `legal-${botSeed}`, seed, players: { troupe: 'T', world: 'W' } }).state;
      const problems: string[] = [];
      const visited = new Set<string>();
      for (let n = 0; n < maxCommands && s.meta.status !== 'ended' && problems.length < 10; n++) {
        const where = `#${n} ${s.phase.kind}/${s.phase.stage ?? ''}/${String(s.pending.attempt?.step ?? '')}`;
        for (const seat of SEATS) {
          const descriptors = listed(s, seat);
          const enabled = new Set<string>();
          for (const d of descriptors) {
            expect(d.actor).toBe(seat);
            if (!d.enabled) { if (!d.reason) problems.push(`${where} ${seat} ${d.commandType}: disabled without a reason`); continue; }
            enabled.add(d.commandType);
            visited.add(d.commandType);
            if (d.commandType === 'ConcedeMatch') continue;
            const example = d.input?.example as any;
            if (!example) { problems.push(`${where} ${seat} ${d.commandType}: enabled without an example`); continue; }
            if (commandTypeKey(example) !== d.commandType) problems.push(`${where} ${seat} ${d.commandType}: example is ${commandTypeKey(example)}`);
            const r = reduce(ctx, s, example, seat);
            if (!r.ok) problems.push(`${where} ${seat} ${d.commandType}: example rejected (${r.error.message})`);
          }
          // Independent candidates from the bot: anything the engine accepts must be listed.
          for (const cand of candidates(probeRand, s).filter((c) => c.seat === seat).slice(0, 120)) {
            if (cand.command.type === 'ConcedeMatch') continue;
            const r = reduce(ctx, s, cand.command, seat);
            const key = commandTypeKey(cand.command);
            if (r.ok && !enabled.has(key)) problems.push(`${where} ${seat}: engine accepts ${JSON.stringify(cand.command).slice(0, 200)} but ${key} is not listed enabled`);
          }
        }
        let next: GameState | null = null;
        for (const cand of candidates(rand, s).slice(0, 80)) {
          const r = reduce(ctx, s, cand.command, cand.seat);
          if (r.ok) { next = r.state; break; }
        }
        if (!next) break;
        s = next;
      }
      expect(problems).toEqual([]);
      // The sweep reached the main decision windows.
      for (const t of ['DayAction:PreparePlan', 'CommitEndeavour', 'NightAction:Challenge', 'AllocateSources', 'DeclareIntervention']) expect(visited.has(t) || RUNS.length === 0, `${seed} visited ${t}`).toBe(true);
    });
  }
});
