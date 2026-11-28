/**
 * C3-6 `legalCommands`: seat- and phase-correct, affordability-aware descriptors, including the
 * open Aftermath decisions. The property test drives seeded games through `reduce` (the shared bot
 * from the hidden-information sweep) and checks, in every visited state and for both seats:
 *  - every descriptor listed as enabled carries an example payload the engine accepts;
 *  - every command the bot finds that the engine accepts from a seat is listed as enabled;
 *  - enumerated descriptors (`input.dims`): every listed payload is accepted by the engine, every
 *    listed rejection is rejected with exactly that reason, and every accepted bot command's
 *    parameter values (its `dims` projection) appear among the listed payloads.
 */
import { describe, expect, it } from 'vitest';
import { commandTypeKey, createGame, legalCommands, reduce, type GameState, type Seat } from '../src/index.ts';
import { commandFromPayload, payloadOf } from '../src/legal.ts';
import { apply, candidates, card, committed, ctx, db, rng, started } from '@rc1/testkit';
import { activeSit, partyId } from './scenario.ts';

const SEATS: Seat[] = ['troupe', 'world'];
const listed = (s: GameState, seat: Seat) => legalCommands(ctx, s, seat);
const enabledTypes = (s: GameState, seat: Seat) => new Set(listed(s, seat).filter((d) => d.enabled).map((d) => d.commandType));
/** A listed payload covers a command when they agree on every enumerated key the payload sets (the engine ignores keys a card does not use). */
const covers = (p: Record<string, unknown>, cmd: Record<string, unknown>, dims: string[]) => dims.every((k) => p[k] === undefined || JSON.stringify(p[k]) === JSON.stringify(cmd[k]));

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

  it('enumerates per-parameter legality: a sealed stage and a non-Magic Distil carry the engine reason', () => {
    const s = started();
    const sit = s.situations.find((x) => x.live)!;
    s.situations.find((x) => x.id === sit.id)!.seals.push({ stage: 'approach', route: 'A' });
    const seal = listed(s, 'world').find((d) => d.commandType === 'DayAction:SealRoute')!;
    expect(seal.enabled).toBe(true);
    expect(seal.input!.dims).toEqual(['situationId', 'stage', 'route']);
    const payloads = seal.input!.payloads as any[];
    expect(payloads.some((p) => p.situationId === sit.id && p.stage === 'approach')).toBe(false);
    const rej = (seal.input!.rejected as any[]).find((x) => x.payload.situationId === sit.id && x.payload.stage === 'approach');
    expect(rej.reason).toBe('That stage already has a seal.');
    s.activeSeat = 'troupe';
    const distil = listed(s, 'troupe').find((d) => d.commandType === 'DayAction:Distil')!;
    const nonMagic = s.players.troupe.creatures.filter((c) => !(ctx.data.findCard((x) => x.id === c.definitionId)?.capabilities ?? []).some((x: any) => x.capability === 'magic'));
    expect(nonMagic.length).toBeGreaterThan(0);
    for (const c of nonMagic) {
      expect((distil.input?.payloads as any[] | undefined)?.some((p) => p.creatureId === c.id) ?? false).toBe(false);
      if (distil.enabled) expect((distil.input!.rejected as any[]).find((x) => x.payload.creatureId === c.id)?.reason).toBe('That creature cannot Distil.');
    }
  });

  it('D1: a long grouped list is never truncated by the enumeration budget (50 reserve specialists)', () => {
    for (const boundFirst of [false, true]) {
      const s = started();
      expect(s.activeSeat).toBe('world');
      s.players.world.resources.supplies = 20;
      const profile = ctx.data.cardsByFamily('specialist')[0]!;
      for (let i = 0; i < 50; i++) {
        // With boundFirst, the first 48 pieces are refused (bound) — 240 rejections before any acceptance.
        s.reserve.push({ kind: 'specialist', id: `res-${i}`, definitionId: profile.id, rulesName: profile.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: true, used: false, ...(boundFirst && i < 48 ? { boundTo: 's-x' } : {}) } as any);
      }
      const d = listed(s, 'world').find((x) => x.commandType === 'DayAction:RelocatePiece')!;
      expect(d.enabled).toBe(true);
      const keys = new Set((d.input!.options as { key: string }[]).map((o) => o.key));
      for (let i = 0; i < 50; i++) {
        const id = `res-${i}`;
        const legalSomewhere = s.situations.filter((x) => x.live).some((x) => reduce(ctx, s, { type: 'DayAction', action: { kind: 'RelocatePiece', pieceId: id, destinationSituationId: x.id } }, 'world').ok);
        expect(keys.has(id), `${id} listed iff legal (boundFirst=${boundFirst})`).toBe(legalSomewhere);
      }
      expect(keys.has('res-49')).toBe(true);
    }
  });

  it('lists a World hand-Plan intervention at the price the engine charges (surcharge + panel Cheap/Costly), even when unaffordable', () => {
    for (const [position, expected] of [[3, 2], [4, 3]] as const) {
      let s = committed();
      const sit = activeSit(s);
      sit.definitionId = 'the-working-at-the-unfinished-tower';
      sit.position = position;
      const panel = db.getSituation(sit.definitionId).positions[position - 1]!;
      const route = (['A', 'B'] as const).find((r) => !panel.routes[s.night!.stage][r].closed)!;
      s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route, leaderId: partyId(s, 'tomas') } }, 'troupe');
      s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
      const plan = card('Someone Knows the Old Name').id;
      s.players.world.hand.push(plan);
      for (const supplies of [10, 0]) {
        s.players.world.resources.supplies = supplies;
        const d = listed(s, 'world').find((x) => x.commandType === 'DeclareIntervention')!;
        expect((d.input!.prices as Record<string, number>)[`handPlan:${plan}`]).toBe(expected);
      }
    }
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
            // Enumerated parameters agree with reduce, value by value.
            if (d.input?.dims) {
              for (const p of d.input.payloads as Record<string, unknown>[]) {
                const rp = reduce(ctx, s, commandFromPayload(d.commandType, p), seat);
                if (!rp.ok) problems.push(`${where} ${seat} ${d.commandType}: listed payload ${JSON.stringify(p)} rejected (${rp.error.message})`);
              }
              for (const { payload, reason } of d.input.rejected as { payload: Record<string, unknown>; reason: string }[]) {
                const rp = reduce(ctx, s, commandFromPayload(d.commandType, payload), seat);
                if (rp.ok || rp.error.message !== reason) problems.push(`${where} ${seat} ${d.commandType}: rejection ${JSON.stringify(payload)} not reproduced (${rp.ok ? 'accepted' : rp.error.message} vs ${reason})`);
              }
            }
          }
          // Hand-Plan intervention prices are what the engine actually charges for the accepted option.
          const declare = descriptors.find((d) => d.commandType === 'DeclareIntervention' && d.enabled);
          for (const o of ((declare?.input?.options ?? []) as { key: string; example: any }[]).filter((x) => x.key.startsWith('handPlan:'))) {
            const r = reduce(ctx, s, o.example, seat);
            const paid = r.ok ? r.events.filter((e) => e.type === 'SuppliesSpent' && (e.payload as any).seat === seat && !(e.payload as any).source).reduce((n, e) => n + Number((e.payload as any).amount), 0) : NaN;
            if ((declare!.input!.prices as Record<string, number>)[o.key] !== paid) problems.push(`${where} ${seat} price ${o.key}: listed ${(declare!.input!.prices as any)[o.key]} vs charged ${paid}`);
          }
          // Allocation capability hints: every listed assistant/external capability is accepted (leader contributing nothing).
          const alloc = descriptors.find((d) => d.commandType === 'AllocateSources' && d.enabled);
          if (alloc) {
            const hint = (ok: boolean, what: string) => { if (!ok) problems.push(`${where} ${seat} allocation hint rejected: ${what}`); };
            for (const [id, caps] of Object.entries((alloc.input!.assistantCapabilities ?? {}) as Record<string, string[]>)) for (const c of caps) hint((alloc.input!.clauseAnswerCapabilities as string[] | undefined ?? [undefined]).some((a) => reduce(ctx, s, { type: 'AllocateSources', assistantId: id, assistantCapability: c, ...(a ? { clauseAnswerCapability: a } : {}) } as any, seat).ok), `assistant ${id} ${c}`);
            for (const [id, caps] of Object.entries((alloc.input!.externalCapabilities ?? {}) as Record<string, string[]>)) for (const c of caps) hint((alloc.input!.clauseAnswerCapabilities as string[] | undefined ?? [undefined]).some((a) => reduce(ctx, s, { type: 'AllocateSources', externalId: id, externalCapability: c, ...(a ? { clauseAnswerCapability: a } : {}) } as any, seat).ok), `external ${id} ${c}`);
            // The "leader contributes nothing" candidate is enumerated (accepted or rejected with a reason).
            const listed = [...(alloc.input!.payloads as any[]), ...(alloc.input!.rejected as any[]).map((r) => r.payload)];
            if (!listed.some((p) => p.leaderCapability === undefined)) problems.push(`${where} ${seat} AllocateSources: no leader-contributes-nothing candidate enumerated`);
          }
          const byType = new Map(descriptors.map((d) => [d.commandType, d]));
          // Independent candidates from the bot: anything the engine accepts must be listed.
          for (const cand of candidates(probeRand, s).filter((c) => c.seat === seat).slice(0, 120)) {
            if (cand.command.type === 'ConcedeMatch') continue;
            const r = reduce(ctx, s, cand.command, seat);
            const key = commandTypeKey(cand.command);
            if (r.ok && !enabled.has(key)) problems.push(`${where} ${seat}: engine accepts ${JSON.stringify(cand.command).slice(0, 200)} but ${key} is not listed enabled`);
            const d = byType.get(key);
            if (r.ok && d?.input?.dims && d.input.payloadsComplete) {
              const dims = d.input.dims as string[];
              const got = payloadOf(cand.command);
              if (!(d.input.payloads as Record<string, unknown>[]).some((p) => covers(p, got, dims))) problems.push(`${where} ${seat}: engine accepts ${JSON.stringify(cand.command).slice(0, 200)} but no listed ${key} payload covers it`);
            }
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
