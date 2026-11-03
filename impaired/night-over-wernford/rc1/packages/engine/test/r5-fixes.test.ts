/** Review round 5 (CODE-REVIEW-2 engine findings E2-01, E2-02, E2-04/09, E2-05, E2-06, E2-07, E2-08, E2-10). */
import { describe, expect, it } from 'vitest';
import { createHash } from 'node:crypto';
import { createGame, legalCommands, project, replay, replayHash, type GameEvent, type GameState, type PermanentRef } from '../src/index.ts';
import { resolveArrivals } from '../src/phases.ts';
import { globalPanelState } from '../src/panelEffects.ts';
import { price } from '../src/price.ts';
import { apply, attempt, card, checkInvariants, committed, ctx, db, started, walk } from '@rc1/testkit';
import { expectRejected } from '@rc1/testkit/vitest';
import { activeSit, carryTool, declare, exactly, partyId, placePower } from './scenario.ts';

const roundTrip = (s: GameState) => JSON.parse(JSON.stringify(s)) as GameState;
const LEADER_MISMATCH = 'The leader must contribute a capability matching a current requirement, or nothing.';

// ------------------------------------------------------------------ E2-01
describe('E2-01 every allocated source matches a current clause; the leader may contribute nothing', () => {
  // Lore-only route; Tomas (Lore 2 / Force 1) leads; The Custodian Under Water's Drive watches the
  // first committed Force contribution here.
  const atAllocation = (before?: (s: GameState) => void) => {
    let s = declare({ stage: 'approach', route: exactly('lore 2') }, (x) => { placePower(x, 'Custodian Under Water'); before?.(x); });
    s = apply(s, { type: 'DeclineIntervention' }, 'world');
    return apply(s, { type: 'DeclineReply' }, 'troupe');
  };

  it('refuses a leader Force contribution on a Lore-only route (no Drive can fire from it)', () => {
    const s = atAllocation();
    expectRejected(attempt(s, { type: 'AllocateSources', leaderCapability: 'force' }, 'troupe'), 'ILLEGAL_TARGET', LEADER_MISMATCH);
  });

  it('accepts a leader who contributes nothing: no leader source, no commitment Drive', () => {
    const s = atAllocation();
    const mark = s.log.events.length;
    const next = apply(s, { type: 'AllocateSources' }, 'troupe');
    const fresh = next.log.events.slice(mark);
    expect(fresh.some((e) => e.type === 'DriveFired')).toBe(false);
    const frozen = fresh.find((e) => e.type === 'SourcesAllocated')!.payload.frozen as { kind: string }[];
    expect(frozen.some((f) => f.kind === 'leader')).toBe(false);
    expect(next.pending.attempt?.step).toBe(7); // Lore 2 unmet
  });

  it('a matching leader contribution still clears the route', () => {
    const next = apply(atAllocation(), { type: 'AllocateSources', leaderCapability: 'lore' }, 'troupe');
    expect(next.log.events.some((e) => e.type === 'StageCleared')).toBe(true);
  });

  it('refuses an assistant capability that matches no clause and spends no effort', () => {
    const s = atAllocation();
    const bran = partyId(s, 'bran');
    expectRejected(attempt(s, { type: 'AllocateSources', leaderCapability: 'lore', assistantId: bran, assistantCapability: 'force' }, 'troupe'), 'ILLEGAL_TARGET', 'The assistant must contribute a capability matching a current requirement.');
  });

  it('refuses a carried tool capability that matches no clause', () => {
    const s = atAllocation((x) => { carryTool(x, 'Quiet Passage Kit'); });
    expectRejected(attempt(s, { type: 'AllocateSources', leaderCapability: 'lore', externalId: 'test-tool', externalCapability: 'stealth' }, 'troupe'), 'ILLEGAL_TARGET', 'The tool must contribute a capability matching a current requirement.');
  });

  it('legalCommands offers only matching leader capabilities plus "nothing", and each is accepted', () => {
    const s = atAllocation();
    const d = legalCommands(ctx, s, 'troupe').find((x) => x.commandType === 'AllocateSources')!;
    expect(d.enabled).toBe(true);
    expect(d.input!.leaderCapabilities).toEqual(['lore']);
    expect(d.input!.leaderMayContributeNothing).toBe(true);
    expect(attempt(s, { type: 'AllocateSources' }, 'troupe').ok).toBe(true);
    expect(attempt(s, { type: 'AllocateSources', leaderCapability: 'lore' }, 'troupe').ok).toBe(true);
  });
});

// ------------------------------------------------------------------ E2-02
describe('E2-02 summoning moves the power with its attached permanents', () => {
  it('the attachment leaves the old zone, joins the new one and still names the host', () => {
    const s = started();
    const hostSit = s.situations[0]!;
    const targetSit = s.situations[1]!;
    Object.assign(targetSit, { definitionId: 'the-queen-rides-through-wernford', position: 1, zone: { powerSlot: null, support: [], holding: null }, attached: [] });
    const power = card('The Reed-Crowned Guest');
    hostSit.zone.powerSlot = { kind: 'power', id: 'pw-existing', definitionId: power.id, rulesName: power.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: true, assignedTo: hostSit.id, strain: 1, broken: false, used: true, driveFired: true, attached: ['att-1'] };
    const pia = card('Paid in Advance');
    hostSit.attached.push({ kind: 'attachedPermanent', id: 'att-1', definitionId: pia.id, rulesName: pia.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: false, hostId: 'pw-existing' } as PermanentRef);
    const events: GameEvent[] = [];
    resolveArrivals(ctx, s, targetSit, 1, events);
    expect(events.map((e) => e.type)).toContain('PowerSummoned');
    expect(targetSit.zone.powerSlot).toMatchObject({ id: 'pw-existing', strain: 1, used: true, driveFired: true, attached: ['att-1'] });
    expect(hostSit.zone.powerSlot).toBeNull();
    expect(hostSit.attached.map((a) => a.id)).toEqual([]);
    expect(targetSit.attached.map((a) => [a.id, a.hostId])).toEqual([['att-1', 'pw-existing']]);
    expect(checkInvariants(s, undefined, { db }).filter((v) => v.rule === 'attachment-hosts')).toEqual([]);
  });

  it('a power summoned from the reserve brings back its held attachments', () => {
    const s = started();
    const targetSit = s.situations[1]!;
    Object.assign(targetSit, { definitionId: 'the-queen-rides-through-wernford', position: 1, zone: { powerSlot: null, support: [], holding: null }, attached: [] });
    const power = card('The Reed-Crowned Guest');
    const pia = card('Paid in Advance');
    s.reserve.push({ kind: 'power', id: 'pw-res', definitionId: power.id, rulesName: power.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: true, strain: 2, broken: false, used: false, driveFired: false, attached: ['att-r'],
      attachmentsHeld: [{ kind: 'attachedPermanent', id: 'att-r', definitionId: pia.id, rulesName: pia.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: false, hostId: 'pw-res' }] });
    const events: GameEvent[] = [];
    resolveArrivals(ctx, s, targetSit, 1, events);
    expect(s.reserve.some((r) => r.id === 'pw-res')).toBe(false);
    expect(targetSit.zone.powerSlot?.id).toBe('pw-res');
    expect(targetSit.attached.map((a) => [a.id, a.hostId])).toEqual([['att-r', 'pw-res']]);
    expect(events.map((e) => e.type)).toEqual(expect.arrayContaining(['AttachmentRecovered', 'PowerSummoned']));
  });
});

// ------------------------------------------------------------------ E2-04 / E2-09
describe('E2-04/E2-09 one Supply price rule: largest Cheap and largest Costly, once each', () => {
  it('price() applies the largest of each kind once and stops at 0', () => {
    expect(price(2, { cheap: [1, 1], costly: [1, 1] })).toBe(2);
    expect(price(2, { cheap: [1], costly: [2, 1] })).toBe(3);
    expect(price(1, { cheap: [2] })).toBe(0);
    expect(price(3)).toBe(3);
  });

  const nightAtTower = (position: 3 | 4) => {
    let s = committed();
    const sit = activeSit(s);
    sit.definitionId = 'the-working-at-the-unfinished-tower';
    sit.position = position;
    const panel = db.getSituation(sit.definitionId).positions[position - 1]!;
    const route = (['A', 'B'] as const).find((r) => !panel.routes[s.night!.stage][r].closed)!;
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route, leaderId: partyId(s, 'tomas') } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    s.players.world.hand.push(card('Someone Knows the Old Name').id);
    s.players.world.resources.supplies = 10;
    return s;
  };
  const handPlanPaid = (s: GameState) => {
    const next = apply(s, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: card('Someone Knows the Old Name').id }, 'world');
    return s.players.world.resources.supplies - next.players.world.resources.supplies;
  };

  it('a printed-cost-2 World hand Plan under Open exchange (Plans Cheap 1) costs 2: 2 + Costly 1 - Cheap 1', () => {
    expect(handPlanPaid(nightAtTower(3))).toBe(2);
  });

  it('under Conflicting commitments (Plans Costly 1) it costs 3: the two Costly 1 modifiers do not add (manual ch. 12 example)', () => {
    expect(handPlanPaid(nightAtTower(4))).toBe(3);
  });

  it('two live panels with the same price modifier apply it once, not summed', () => {
    const s = started();
    for (const sit of s.situations.slice(0, 2)) { sit.definitionId = 'the-working-at-the-unfinished-tower'; sit.position = 3; sit.live = true; }
    expect(globalPanelState(ctx, s)).toMatchObject({ planCheap: 1, planCostly: 0, dayCostly: 0 });
  });

  const prepareCost = (towerPosition: 3 | 4) => {
    const s = started();
    const [tower, boundaries] = s.situations;
    Object.assign(tower!, { definitionId: 'the-working-at-the-unfinished-tower', position: towerPosition });
    Object.assign(boundaries!, { definitionId: 'the-boundaries-that-moved', position: 2 }); // Reorganisation: paid Day actions Costly 1
    s.activeSeat = 'troupe';
    const plan = card('Measure Twice, Descend Once'); // printed cost 1
    s.players.troupe.hand.push(plan.id);
    s.players.troupe.resources.supplies = 10;
    const next = apply(s, { type: 'DayAction', action: { kind: 'PreparePlan', cardId: plan.id, situationId: tower!.id } }, 'troupe');
    const paid = s.players.troupe.resources.supplies - next.players.troupe.resources.supplies;
    expect(next.log.events.find((e) => e.type === 'PlanPrepared')!.payload.paid).toBe(paid);
    return paid;
  };

  it('a Day Prepare under Plans Costly 1 and Reorganisation (Costly 1) adds 1, not 2', () => {
    expect(prepareCost(4)).toBe(2);
  });

  it('a Day Prepare under Plans Cheap 1 and Reorganisation nets the printed price', () => {
    expect(prepareCost(3)).toBe(1);
  });
});

// ------------------------------------------------------------------ E2-05
describe('E2-05 phase.beatsLeft mirrors night.beatsRemaining after every beat', () => {
  it('after a Regroup is declared and resolved', () => {
    let s = committed();
    s = apply(s, { type: 'NightAction', action: { kind: 'Regroup', personId: s.night!.party[0]! } }, 'troupe');
    expect([s.phase.beatsLeft, s.night!.beatsRemaining]).toEqual([5, 5]);
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    expect(s.phase.beatsLeft).toBe(s.night!.beatsRemaining);
    expect(project(s, 'troupe').phase.beatsLeft).toBe(5);
  });

  it('after a Reconnoitre for Intel', () => {
    let s = committed();
    s = apply(s, { type: 'NightAction', action: { kind: 'Reconnoitre', personId: s.night!.party[0]!, mode: 'intel' } }, 'troupe');
    expect(s.phase.beatsLeft).toBe(s.night!.beatsRemaining);
    expect(checkInvariants(s, undefined, { db }).filter((v) => v.rule === 'beats')).toEqual([]);
  });
});

// ------------------------------------------------------------------ E2-06
describe('E2-06 replayHash is canonical over JSON round trips', () => {
  /** The pre-round-5 serialisation, kept here to prove hashes of stored (JSON-clean) states did not change. */
  const legacyStable = (value: unknown): string => {
    if (value === null || typeof value !== 'object') return JSON.stringify(value);
    if (Array.isArray(value)) return `[${value.map(legacyStable).join(',')}]`;
    return `{${Object.keys(value as object).sort().map((k) => `${JSON.stringify(k)}:${legacyStable((value as any)[k])}`).join(',')}}`;
  };
  const legacyHash = (s: GameState) => createHash('sha256').update(legacyStable(s)).digest('hex');

  it('a live state with undefined-valued keys hashes like its JSON round trip', () => {
    const s = apply(createGame(ctx, { gameId: 'hash', seed: 'hash-seed', players: { troupe: 'T', world: 'W' } }).state, { type: 'FinishOpeningPlacement' }, 'world');
    expect(Object.entries(s.pending).some(([, v]) => v === undefined)).toBe(true); // the case that used to differ
    expect(replayHash(s)).toBe(replayHash(roundTrip(s)));
  });

  it('every state of a played game: live == round trip, and the stored (round-tripped) hash is unchanged from earlier builds', () => {
    const w = walk({ seed: 'r5-hash', botSeed: 5, maxCommands: 120, legalShare: 0 });
    for (const s of w.states) {
      const rt = roundTrip(s);
      expect(replayHash(s)).toBe(replayHash(rt));
      expect(replayHash(rt)).toBe(legacyHash(rt));
    }
  });

  it('replay().hash equals the hash of the persisted JSON', () => {
    const w = walk({ seed: 'r5-replay', botSeed: 9, maxCommands: 60, legalShare: 0 });
    const r = replay(db, { gameId: 'walk', seed: 'r5-replay', players: { troupe: 'T', world: 'W' } }, w.steps);
    expect(r.hash).toBe(replayHash(roundTrip(r.state)));
  });
});

// ------------------------------------------------------------------ E2-07
describe('E2-07 an ended game keeps no Night or Aftermath record', () => {
  it('ending at Aftermath step 7 clears aftermath and night', () => {
    const w = walk({ seed: 'sweep-alpha', botSeed: 1, maxCommands: 450, legalShare: 0 });
    expect(w.ended).toBe(true);
    const s = w.final;
    expect(s.phase.kind).toBe('ended');
    expect(s.aftermath).toBeNull();
    expect(s.night).toBeNull();
    expect(project(s, 'observer').aftermath).toBeNull();
    expect(s.log.events.at(-1)!.type).toBe('GameEnded');
    expect(checkInvariants(s, undefined, { db }).filter((v) => v.rule === 'ended')).toEqual([]);
  });

  it('a concession mid-attempt clears the Night and the attempt', () => {
    let s = declare({ stage: 'approach', route: exactly('lore 2') });
    s = apply(s, { type: 'ConcedeMatch' }, 'troupe');
    expect(s.phase.kind).toBe('ended');
    expect([s.night, s.aftermath, s.pending.attempt ?? null]).toEqual([null, null, null]);
  });
});

// ------------------------------------------------------------------ E2-08
describe('E2-08 Names Written Before Nightfall must name a Plan when invoked', () => {
  const setup = () => {
    let s = committed();
    const names = card('Names Written Before Nightfall');
    const other = card('Measure Twice, Descend Once');
    const here = s.night!.targetSituationId;
    s.players.troupe.preparedPlans.push(
      { instanceId: 'tp-names', cardId: names.id, mode: 'placed', situationId: here, marker: 1, prepaid: true, knownIdentity: false },
      { instanceId: 'tp-other', cardId: other.id, mode: 'placed', situationId: here, marker: 2, prepaid: true, knownIdentity: false },
    );
    s = apply(s, { type: 'NightAction', action: { kind: 'Reconnoitre', personId: s.night!.party[0]!, mode: 'intel' } }, 'troupe');
    return s;
  };

  it('refuses an invocation that names no Plan', () => {
    expectRejected(attempt(setup(), { type: 'InvokeReply', planId: 'tp-names' }, 'troupe'), 'ILLEGAL_TARGET', 'Name a Plan prepared face down at the active Situation.');
  });

  it('refuses naming the invoked Reply itself (it does not remain prepared)', () => {
    expectRejected(attempt(setup(), { type: 'InvokeReply', planId: 'tp-names', targetId: 'tp-names' }, 'troupe'), 'ILLEGAL_TARGET', 'Name a Plan prepared face down at the active Situation.');
  });

  it('reveals exactly the named Plan', () => {
    const s = apply(setup(), { type: 'InvokeReply', planId: 'tp-names', targetId: 'tp-other' }, 'troupe');
    expect(s.players.troupe.preparedPlans.find((p) => p.instanceId === 'tp-other')!.knownIdentity).toBe(true);
    expect(s.log.events.some((e) => e.type === 'ItemRevealed' && e.payload.planId === 'tp-other')).toBe(true);
  });
});

// ------------------------------------------------------------------ E2-10
describe('E2-10 Aftermath step-1 choices are guarded by step', () => {
  const atStep1 = () => {
    const c = committed();
    const power = c.situations.find((x) => x.zone.powerSlot)!.zone.powerSlot!;
    power.strain = 1; // something to discharge keeps step 1 open
    const s = apply(c, { type: 'NightAction', action: { kind: 'Withdraw' } }, 'troupe');
    expect([s.phase.kind, s.aftermath?.step]).toEqual(['aftermath', 1]);
    return s;
  };
  it('discharge and endStep1 are refused outside step 1 or while a decision is open', () => {
    const later = atStep1();
    later.aftermath!.step = 5; // e.g. a reward decision step
    later.players.world.resources.responses = 1;
    expectRejected(attempt(later, { type: 'AftermathChoice', choice: { kind: 'endStep1' } }, 'world'), 'ILLEGAL_COMMAND', 'Aftermath step 1 is not open.');
    expectRejected(attempt(later, { type: 'AftermathChoice', choice: { kind: 'discharge', powerId: 'any' } }, 'world'), 'ILLEGAL_COMMAND', 'Aftermath step 1 is not open.');
    const deciding = atStep1();
    deciding.aftermath!.decision = { kind: 'sacrifice' } as never;
    expectRejected(attempt(deciding, { type: 'AftermathChoice', choice: { kind: 'endStep1' } }, 'world'), 'ILLEGAL_COMMAND', 'Aftermath step 1 is not open.');
  });
  it('endStep1 is still accepted at step 1', () => {
    expect(attempt(atStep1(), { type: 'AftermathChoice', choice: { kind: 'endStep1' } }, 'world').ok).toBe(true);
  });
});

// ------------------------------------------------------------------ Loud Alderman entry price (R5 follow-up)
describe('The Loud Alderman: Recruiting this token at a Common Opinion Situation is Cheap 1', () => {
  const recruitPaid = (definitionId: string, profile: string, existingAlderman = false) => {
    const s = started();
    s.activeSeat = 'world';
    const sit = s.situations[0]!;
    sit.definitionId = definitionId;
    sit.zone = { powerSlot: null, support: [], holding: { kind: 'holding', id: 'w-hold', definitionId: 'w-hold', rulesName: 'World holding', controller: 'world', owner: 'world', face: 'up', isToken: true } };
    if (existingAlderman) {
      const a = card('The Loud Alderman');
      s.situations[1]!.zone.support.push({ kind: 'specialist', id: 'old-alderman', definitionId: a.id, rulesName: a.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: true, used: false });
    }
    s.players.world.resources.supplies = 10;
    const next = apply(s, { type: 'DayAction', action: { kind: 'RecruitSpecialist', situationId: sit.id, profileId: card(profile).id, faceDown: false } }, 'world');
    return s.players.world.resources.supplies - next.players.world.resources.supplies;
  };
  it('costs 1 with no Alderman already in play', () => {
    expect(recruitPaid('a-season-of-open-tables', 'The Loud Alderman')).toBe(1);
  });
  it('another profile pays the full 2 even with an Alderman in play', () => {
    expect(recruitPaid('a-season-of-open-tables', "The Ferry-Pact Notary", true)).toBe(2);
  });
  it('outside Common Opinion the Alderman pays the full 2', () => {
    expect(recruitPaid('below-the-drowned-scriptorium', 'The Loud Alderman')).toBe(2);
  });
});
