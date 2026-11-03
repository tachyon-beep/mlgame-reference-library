import { expect } from 'vitest';
import {
  apply, attempt, card, committed, ctx, db, fresh, openRoute, started, submitNeeded, toDusk,
  type GameState, type Seat,
} from './harness.ts';

export interface Vector { id: string; title: string; run: () => void }

export const VECTORS: Vector[] = [
  {
    id: 'V-CORE-003', title: 'Opening specialist placement and limit',
    run() {
      let s = fresh();
      const specs = db.cardsByFamily('specialist').slice(0, 4);
      const sit = s.situations[0]!;
      for (let i = 0; i < 3; i++) s = apply(s, { type: 'PlaceOpeningSpecialist', situationId: sit.id, profileId: specs[i]!.id, face: i === 0 ? 'down' : 'up' }, 'world');
      expect(s.pending.setup?.placementsLeft).toBe(0);
      const rejected = attempt(s, { type: 'PlaceOpeningSpecialist', situationId: s.situations[1]!.id, profileId: specs[3]!.id, face: 'up' }, 'world');
      expect(rejected.ok).toBe(false);
    },
  },
  {
    id: 'V-CORE-004', title: 'Starting resources and hands (after first Dawn)',
    run() {
      const s = started();
      expect(s.players.troupe.resources.supplies).toBe(8);
      expect(s.players.world.resources.supplies).toBe(8);
      expect(s.players.troupe.resources.vis).toBe(2);
      expect(s.players.troupe.hand).toHaveLength(6);
      expect(s.players.world.hand).toHaveLength(6);
      expect(s.players.troupe.score).toBe(0);
      expect(s.phase.kind).toBe('day');
    },
  },
  {
    id: 'V-CORE-005', title: 'First Dawn skips drift/refill/arrivals/recovery',
    run() {
      const s = started();
      const first = s.log.events.slice(0, 12);
      expect(first.some((e) => e.type === 'SituationDrifted')).toBe(false);
      expect(s.log.events.some((e) => e.type === 'SituationEntered')).toBe(false);
      expect(s.players.troupe.creatures.every((c) => c.effort === 2)).toBe(true);
      expect(s.activeSeat).toBe('world');
    },
  },
  {
    id: 'V-CORE-007', title: 'Setup is not replayable once begun',
    run() {
      const s = started();
      expect(attempt(s, { type: 'PlaceOpeningSpecialist', situationId: s.situations[0]!.id, profileId: db.cardsByFamily('specialist')[0]!.id, face: 'up' }, 'world').ok).toBe(false);
      expect(attempt(s, { type: 'FinishOpeningPlacement' }, 'world').ok).toBe(false);
    },
  },
  {
    id: 'V-CORE-013', title: 'Turn order and a simple exchange',
    run() {
      let s = started();
      expect(s.activeSeat).toBe('world');
      s = apply(s, { type: 'DayAction', action: { kind: 'GainSupplies' } }, 'world');
      expect(s.activeSeat).toBe('troupe');
      s = apply(s, { type: 'DayAction', action: { kind: 'DrawCard' } }, 'troupe');
      expect(s.activeSeat).toBe('world');
      expect(attempt(s, { type: 'DayAction', action: { kind: 'GainSupplies' } }, 'troupe').ok).toBe(false);
    },
  },
  {
    id: 'V-CORE-014', title: 'Two consecutive passes end Day',
    run() {
      let s = started();
      s = apply(s, { type: 'Pass' });
      expect(s.phase.kind).toBe('day');
      s = apply(s, { type: 'Pass' });
      expect(s.phase.kind).toBe('dusk');
    },
  },
  {
    id: 'V-CORE-015', title: 'Pass streak resets on an action',
    run() {
      let s = started();
      s = apply(s, { type: 'Pass' });             // world passes (1)
      s = apply(s, { type: 'DayAction', action: { kind: 'GainSupplies' } }, 'troupe'); // resets
      s = apply(s, { type: 'Pass' });             // world passes (1)
      expect(s.phase.kind).toBe('day');
      s = apply(s, { type: 'Pass' });             // troupe passes (2)
      expect(s.phase.kind).toBe('dusk');
    },
  },
  {
    id: 'V-CORE-018', title: 'No-op actions are legal and costed',
    run() {
      let s = started();
      s.players.world.resources.supplies = 12;
      s = apply(s, { type: 'DayAction', action: { kind: 'GainSupplies' } }, 'world');
      expect(s.players.world.resources.supplies).toBe(12);
      expect(s.phase.actionsLeft?.world).toBe(3);
    },
  },
  {
    id: 'V-CORE-020', title: 'Prepare and Reclaim a Plan',
    run() {
      let s = started();
      s = apply(s, { type: 'Pass' }, 'world');
      const plan = db.cardsByFamily('troupePlan').find((c) => (c.window as any)?.kind === 'reply')!;
      s.players.troupe.hand.push(plan.id);
      s = apply(s, { type: 'DayAction', action: { kind: 'PreparePlan', cardId: plan.id, situationId: s.situations[0]!.id } }, 'troupe');
      expect(s.players.troupe.preparedPlans.some((p) => p.cardId === plan.id && p.mode === 'placed')).toBe(true);
      s = apply(s, { type: 'Pass' }, 'world');
      s = apply(s, { type: 'DayAction', action: { kind: 'ReclaimPlan', planId: plan.id } }, 'troupe');
      expect(s.players.troupe.hand).toContain(plan.id);
      expect(s.players.troupe.preparedPlans.some((p) => p.cardId === plan.id)).toBe(false);
    },
  },
  {
    id: 'V-CORE-023', title: 'Steer once per Day; no arrival',
    run() {
      let s = started();
      const target = s.situations.find((x) => x.position > 1)!;
      const from = target.position;
      s = apply(s, { type: 'DayAction', action: { kind: 'SteerSituation', situationId: target.id } }, 'world');
      expect(s.situations.find((x) => x.id === target.id)!.position).toBe(from - 1);
      s = apply(s, { type: 'Pass' }, 'troupe');
      expect(attempt(s, { type: 'DayAction', action: { kind: 'SteerSituation', situationId: target.id } }, 'world').ok).toBe(false);
    },
  },
  {
    id: 'V-CORE-025', title: 'Discard to seven',
    run() {
      let s = started();
      s.players.troupe.hand.push(...s.players.troupe.deck.splice(0, 3));
      s = toDusk(s);
      expect(s.phase.kind).toBe('dusk');
      expect(s.phase.stage).toBe('discard');
      const hand = s.players.troupe.hand;
      s = apply(s, { type: 'SubmitDiscards', cardIds: hand.slice(0, hand.length - 7) }, 'troupe');
      expect(s.players.troupe.hand.length).toBe(7);
    },
  },
  {
    id: 'V-CORE-026', title: 'Commit target/party/carried validation',
    run() {
      let s = submitNeeded(toDusk(started()));
      const sit = s.situations[0]!;
      expect(attempt(s, { type: 'CommitEndeavour', situationId: sit.id, party: [], carried: [] }, 'troupe').ok).toBe(false);
      const party = s.players.troupe.creatures.slice(0, 2).map((c) => c.id);
      s = apply(s, { type: 'CommitEndeavour', situationId: sit.id, party, carried: [] }, 'troupe');
      expect(s.phase.kind).toBe('night');
      expect(s.night?.party).toEqual(party);
    },
  },
  {
    id: 'V-CORE-027', title: 'Decline skips Night but keeps responses',
    run() {
      const s = apply(submitNeeded(toDusk(started())), { type: 'DeclineEndeavour' }, 'troupe');
      expect(s.log.events.some((e) => e.type === 'ResponsesGranted')).toBe(true);
      expect(s.meta.cycle).toBeGreaterThanOrEqual(2);
      expect(s.players.world.resources.responses).toBe(0);
    },
  },
  {
    id: 'V-CORE-029', title: 'Challenge spends the beat at declaration',
    run() {
      const s0 = committed();
      const route = openRoute(s0);
      const leader = s0.players.troupe.creatures.find((c) => s0.night!.party.includes(c.id))!;
      const s = apply(s0, { type: 'NightAction', action: { kind: 'Challenge', route: route.route, leaderId: leader.id } }, 'troupe');
      expect(s.night?.beatsRemaining).toBe(5);
      expect(s.pending.attempt?.step).toBe('1b');
    },
  },
  {
    id: 'V-CORE-030', title: 'Night Reconnoitre: Reply then effort then Intel',
    run() {
      let s = committed();
      const person = s.players.troupe.creatures.find((c) => s.night!.party.includes(c.id))!;
      const effortBefore = person.effort;
      s = apply(s, { type: 'NightAction', action: { kind: 'Reconnoitre', personId: person.id, mode: 'intel' } }, 'troupe');
      expect(s.pending.nightAction?.kind).toBe('reconnoitre');
      s = apply(s, { type: 'DeclineReply' }, 'troupe');
      expect(s.players.troupe.creatures.find((c) => c.id === person.id)!.effort).toBe((effortBefore ?? 0) - 1);
      expect(s.players.troupe.resources.intelBySituation[s.night!.targetSituationId]).toBe(1);
    },
  },
  {
    id: 'V-CORE-031', title: 'Regroup restores up to 2 (1 while fatigued)',
    run() {
      let s = committed();
      const person = s.players.troupe.creatures.find((c) => s.night!.party.includes(c.id))!;
      person.effort = 0; person.fatigue = 'new';
      s = apply(s, { type: 'NightAction', action: { kind: 'Regroup', personId: person.id } }, 'troupe');
      s = apply(s, { type: 'DeclineReply' }, 'troupe');
      expect(s.players.troupe.creatures.find((c) => c.id === person.id)!.effort).toBe(1);
    },
  },
  {
    id: 'V-CORE-032', title: 'Withdraw ends the endeavour',
    run() {
      let s = committed();
      const person = s.players.troupe.creatures.find((c) => s.night!.party.includes(c.id))!;
      s = apply(s, { type: 'NightAction', action: { kind: 'Withdraw', personId: person.id } }, 'troupe');
      expect(s.log.events.some((e) => e.type === 'EndeavourWithdrawn')).toBe(true);
      expect(s.meta.cycle).toBe(2);
    },
  },
  {
    id: 'V-CORE-034', title: 'Leader must be committed; route must be open',
    run() {
      const s = committed();
      const route = openRoute(s);
      expect(attempt(s, { type: 'NightAction', action: { kind: 'Challenge', route: route.route, leaderId: 'stranger' } }, 'troupe').ok).toBe(false);
      const sit = s.situations.find((x) => x.id === s.night!.targetSituationId)!;
      const def = db.getSituation(sit.definitionId);
      const panel = def.positions[sit.position - 1]!;
      const stage = s.night!.stage;
      const closed = (['A','B'] as const).find((r) => panel.routes[stage][r].closed);
      if (closed) {
        const leader = s.players.troupe.creatures.find((c) => s.night!.party.includes(c.id))!;
        expect(attempt(s, { type: 'NightAction', action: { kind: 'Challenge', route: closed, leaderId: leader.id } }, 'troupe').ok).toBe(false);
      }
    },
  },
  {
    id: 'AFT-VEC-010', title: 'Decline path runs full Aftermath',
    run() {
      const s = apply(submitNeeded(toDusk(started())), { type: 'DeclineEndeavour' }, 'troupe');
      expect(s.log.events.some((e) => e.type === 'AftermathStarted')).toBe(true);
      expect(s.log.events.some((e) => e.type === 'CycleClosed')).toBe(true);
    },
  },
  {
    id: 'AFT-VEC-002', title: 'Step 1 with no discharges auto-completes',
    run() {
      const s = apply(submitNeeded(toDusk(started())), { type: 'DeclineEndeavour' }, 'troupe');
      expect(s.log.events.some((e) => e.type === 'AftermathStepCompleted' && e.payload.step === 1)).toBe(true);
      expect(s.meta.cycle).toBe(2);
    },
  },
  {
    id: 'CRE-V01', title: 'Safe power activation: price, used marker, no Strain',
    run() {
      const base = started();
      const powerSit = base.situations.find((x) => x.zone.powerSlot)!;
      let s = submitNeeded(toDusk(base));
      const party = s.players.troupe.creatures.filter((c) => ['tomas','bran','caterina'].includes(c.definitionId)).map((c) => c.id);
      s = apply(s, { type: 'CommitEndeavour', situationId: powerSit.id, party, carried: [] }, 'troupe');
      const route = openRoute(s);
      const leader = s.players.troupe.creatures.find((c) => s.night!.party.includes(c.id))!;
      s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route: route.route, leaderId: leader.id } }, 'troupe');
      s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
      const powerId = s.situations.find((x) => x.id === powerSit.id)!.zone.powerSlot!.id;
      const before = s.players.world.resources.supplies;
      s = apply(s, { type: 'DeclareIntervention', sourceKind: 'power', sourceId: powerId, payment: 'safe' }, 'world');
      expect(s.players.world.resources.supplies).toBe(before - 2);
      const p = s.situations.find((x) => x.id === powerSit.id)!.zone.powerSlot!;
      expect(p.used).toBe(true);
      expect(p.strain).toBe(0);
    },
  },
];

