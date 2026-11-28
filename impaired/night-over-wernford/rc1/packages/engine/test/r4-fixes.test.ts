/** Review round 4: reveal-triggered Drives on Reply invocation, boosts vs suppression, power-copy replacement. */
import { describe, expect, it } from 'vitest';
import type { GameState, PermanentRef } from '../src/index.ts';
import { apply, card, db, started } from '@rc1/testkit';
import { checkInvariants } from '@rc1/testkit';
import { activeSit, declare, exactly, nightAt, partyId, placePower } from './scenario.ts';

const types = (s: GameState, from = 0) => s.log.events.slice(from).map((e) => e.type);

describe('R4-1 a Troupe Reply invocation is a Troupe reveal: its Drives resolve before the Reply', () => {
  const setup = (where: 'hand' | 'prepared') => declare({ stage: 'approach', route: exactly('lore 2, lockwork 1') }, (x) => {
    placePower(x, 'The Commissioner No One Has Met');
    activeSit(x).zone.powerSlot!.strain = 2;
    const plan = card('Measure Twice, Descend Once').id;
    x.players.troupe.hand = x.players.troupe.hand.filter((c) => c !== plan);
    if (where === 'hand') x.players.troupe.hand.push(plan);
    else x.players.troupe.preparedPlans.push({ instanceId: 'tp-mt', cardId: plan, mode: 'placed', situationId: activeSit(x).id, marker: 1, prepaid: true, knownIdentity: false });
  });
  for (const where of ['hand', 'prepared'] as const) {
    it(`Measure Twice from ${where} fires The Commissioner's Drive at Strain 2 and breaks it before the Reply resolves`, () => {
      let s = setup(where);
      s = apply(s, { type: 'DeclineIntervention' }, 'world');
      const mark = s.log.events.length;
      s = apply(s, { type: 'InvokeReply', planId: where === 'hand' ? card('Measure Twice, Descend Once').id : 'tp-mt' }, 'troupe');
      const power = activeSit(s).zone.powerSlot!;
      expect(power.broken).toBe(true);
      expect(power.strain).toBe(3);
      const ev = types(s, mark);
      const drive = s.log.events.slice(mark).find((e) => e.type === 'DriveFired');
      expect(drive?.payload.event).toBe('troupeReveal');
      expect(ev.indexOf('PlanInvoked')).toBeLessThan(ev.indexOf('DriveFired'));
      expect(ev.indexOf('PowerBroke')).toBeLessThan(ev.indexOf('SourcesAllocationOpened'));
    });
  }
  it('a cancelling Reply whose reveal breaks the intervening power: one cancellation, by the break', () => {
    let s = setup('hand');
    const answer = card('The Answer Already Sent').id;
    s.players.troupe.hand.push(answer);
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'power', sourceId: 'test-power' }, 'world');
    const mark = s.log.events.length;
    s = apply(s, { type: 'InvokeReply', planId: answer }, 'troupe');
    const cancels = s.log.events.slice(mark).filter((e) => e.type === 'InterventionCancelled');
    expect(cancels.map((e) => e.payload.reason)).toEqual(['break']);
    expect(s.pending.attempt?.intervention?.cancelled).toBe(true);
    expect(types(s, mark)).toContain('SourcesAllocationOpened');
  });
  it('invoking a prepared Plan whose identity is already public is no new reveal', () => {
    let s = setup('prepared');
    s.players.troupe.preparedPlans.find((p) => p.instanceId === 'tp-mt')!.knownIdentity = true;
    s = apply(s, { type: 'DeclineIntervention' }, 'world');
    s = apply(s, { type: 'InvokeReply', planId: 'tp-mt' }, 'troupe');
    expect(activeSit(s).zone.powerSlot!.strain).toBe(2);
    expect(types(s)).not.toContain('DriveFired');
  });
  it('an unbroken power takes 1 Strain and its once-per-cycle Drive is spent', () => {
    let s = setup('hand');
    activeSit(s).zone.powerSlot!.strain = 0;
    s = apply(s, { type: 'DeclineIntervention' }, 'world');
    s = apply(s, { type: 'InvokeReply', planId: card('Measure Twice, Descend Once').id }, 'troupe');
    expect(activeSit(s).zone.powerSlot!.strain).toBe(1);
    expect(activeSit(s).zone.powerSlot!.driveFired).toBe(true);
  });
  it('a Night-action Reply (A Rest Before Dawn on Regroup) is a Troupe reveal too', () => {
    const { s: base } = nightAt({ stage: 'approach' });
    placePower(base, 'The Commissioner No One Has Met');
    activeSit(base).zone.powerSlot!.strain = 2;
    const tomas = base.players.troupe.creatures.find((c) => c.id === partyId(base, 'tomas'))!;
    tomas.effort = 0; tomas.fatigue = 'old';
    base.players.troupe.hand.push(card('A Rest Before Dawn').id);
    let s = apply(base, { type: 'NightAction', action: { kind: 'Regroup', personId: tomas.id } }, 'troupe');
    s = apply(s, { type: 'InvokeReply', planId: card('A Rest Before Dawn').id }, 'troupe');
    expect(activeSit(s).zone.powerSlot!.broken).toBe(true);
    expect(s.log.events.find((e) => e.type === 'DriveFired')?.payload.event).toBe('troupeReveal');
  });
});

describe('R4-1b Word from Both Banks reveals are Troupe reveals', () => {
  it('fires a reveal Drive at the first Situation before the second reveal', () => {
    let s = started();
    while (s.activeSeat !== 'troupe') s = apply(s, { type: 'Pass' }, s.activeSeat!);
    const [a, b] = s.situations.filter((x) => x.live);
    const commissioner = card('The Commissioner No One Has Met');
    a!.zone.powerSlot = { kind: 'power', id: 'pw-comm', definitionId: commissioner.id, rulesName: commissioner.rulesName, controller: 'world', owner: 'world', face: 'down', isToken: true, strain: 2, broken: false, used: false, driveFired: false, attached: [] } as PermanentRef;
    const fd = card('The Watching Bell');
    b!.zone.powerSlot = { kind: 'power', id: 'pw-fd', definitionId: fd.id, rulesName: fd.rulesName, controller: 'world', owner: 'world', face: 'down', isToken: true, strain: 0, broken: false, used: false, driveFired: false, attached: [] } as PermanentRef;
    const word = card('Word from Both Banks').id;
    s.players.troupe.hand.push(word);
    s.players.troupe.resources.supplies = 10;
    s = apply(s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: word, choices: { targetIds: ['pw-comm', 'pw-fd'] } } } as any, 'troupe');
    const pw = s.situations.find((x) => x.id === a!.id)!.zone.powerSlot!;
    expect(pw.broken).toBe(true);
    const ev = types(s);
    const reveals = ev.map((t, i) => [t, i] as const).filter(([t]) => t === 'ItemRevealed').map(([, i]) => i);
    expect(reveals.length).toBe(2);
    expect(ev.indexOf('DriveFired')).toBeGreaterThan(reveals[0]!);
    expect(ev.indexOf('DriveFired')).toBeLessThan(reveals[1]!);
  });
});

describe('R4-2 boosts on a suppressed contribution', () => {
  // Manual ch. 5 (A break lifts applied suppression): the Choir suppresses Bran's Force.
  const choir = (strain: 0 | 2) => {
    let s = declare({ stage: 'securing', route: exactly('force 2, lore 1'), leader: 'tomas' }, (x) => {
      placePower(x, 'The Choir of Unsettled Dead');
      activeSit(x).zone.powerSlot!.strain = strain;
    });
    const bran = partyId(s, 'bran');
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'power', sourceId: 'test-power', choices: { targetId: bran } }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    return { s, bran };
  };
  const frozen = (s: GameState, id: string) => (s.log.events.filter((e) => e.type === 'SourcesAllocated').at(-1)!.payload.frozen as any[]).find((x) => x.id === id);
  it('a pushed, still-suppressed Force counts 0', () => {
    const { s: s0, bran } = choir(0);
    // Tomas leads with nothing that fires the Drive (no Lore commit): push Bran.
    const s = apply(s0, { type: 'AllocateSources', leaderCapability: 'lore', assistantId: bran, assistantCapability: 'force', boost: 'push', boostTargetId: bran }, 'troupe');
    // Lore fires the Choir's Drive at Strain 0 -> 1, no break; suppression survives.
    expect(frozen(s, bran).level).toBe(0);
    expect(frozen(s, bran).suppressed).toBe(true);
    expect(frozen(s, bran).baseLevel).toBe(3);
  });
  it('a break lifting suppression restores the full boosted value (Force 2 pushed -> 3)', () => {
    const { s: s0, bran } = choir(2);
    const s = apply(s0, { type: 'AllocateSources', leaderCapability: 'lore', assistantId: bran, assistantCapability: 'force', boost: 'push', boostTargetId: bran }, 'troupe');
    expect(s.log.events.some((e) => e.type === 'PowerBroke')).toBe(true);
    expect(frozen(s, bran).level).toBe(3);
    expect(frozen(s, bran).suppressed).toBe(false);
  });
});

describe('R4-3 replacing a power token copy keeps the host identity', () => {
  it('Trick Cane attached to The Watching Bell token stays attached to the replacing card', () => {
    let s = started();
    while (s.activeSeat !== 'world') s = apply(s, { type: 'Pass' }, s.activeSeat!);
    const sit = s.situations.filter((x) => x.live).find((x) => !x.zone.powerSlot) ?? s.situations[1]!;
    const bell = card('The Watching Bell');
    sit.zone.powerSlot = { kind: 'power', id: 'pw-tok', definitionId: bell.id, rulesName: bell.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: true, assignedTo: sit.id, strain: 1, broken: false, used: false, driveFired: false, attached: [] } as PermanentRef;
    // Only that copy of the Bell is in play.
    for (const o of s.situations) if (o !== sit && o.zone.powerSlot?.rulesName === bell.rulesName) o.zone.powerSlot = null;
    s.players.world.hand.push(card('Trick Cane').id, bell.id);
    s.players.world.resources.supplies = 12;
    s = apply(s, { type: 'DayAction', action: { kind: 'DeployCard', cardId: card('Trick Cane').id, targetId: 'pw-tok' } }, 'world');
    while (s.activeSeat !== 'world') s = apply(s, { type: 'Pass' }, s.activeSeat!);
    s = apply(s, { type: 'DayAction', action: { kind: 'DeployCard', cardId: bell.id, situationId: sit.id } }, 'world');
    const host = s.situations.find((x) => x.id === sit.id)!.zone.powerSlot!;
    expect(host.isToken).toBe(false);
    expect(host.strain).toBe(1);
    const cane = s.situations.find((x) => x.id === sit.id)!.attached.find((x) => x.rulesName === 'Trick Cane')!;
    expect(cane.hostId).toBe(host.id);
    expect(host.attached).toContain(cane.id);
    expect(checkInvariants(s, undefined, { db }).filter((v) => v.rule === 'attachment-hosts')).toEqual([]);
  });
});
