/** Batch C2 (requirement model and cards): each fix played through `reduce`. */
import { describe, expect, it } from 'vitest';
import { reduce, type GameState, type PermanentRef } from '../src/index.ts';
import { apply, attempt, card, ctx, db, started, submitNeeded, toDusk } from '@rc1/testkit';
import { expectRejected } from '@rc1/testkit/vitest';
import { activeSit, carryTool, declare, exactly, partyId, placePower, placeSpecialist, placeWorldGrog } from './scenario.ts';

const reqsOf = (s: GameState) => s.pending.attempt!.requirements;
const level = (s: GameState, cap: string) => reqsOf(s).find((c) => c.capability === cap)?.level;
const declareSpec = (s: GameState, choices: Record<string, unknown> = {}) => attempt(s, { type: 'DeclareIntervention', sourceKind: 'specialist', sourceId: 'test-spec', choices }, 'world');

describe('C2-1 Mourner Who Remains and Ferry-Pact Notary raise a chosen printed clause', () => {
  it('Mourner raises the chosen existing Influence clause by 1 for the attempt', () => {
    let s = declare({ stage: 'undertaking', route: exactly('lore 2, influence 1') }, (x) => { placeSpecialist(x, 'The Mourner Who Remains'); });
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'specialist', sourceId: 'test-spec', choices: { capability: 'influence' } }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    expect(level(s, 'influence')).toBe(2);
    expect(level(s, 'lore')).toBe(2);
  });
  it('Mourner refuses a capability it does not print, and cannot affect an anchor', () => {
    const s = declare({ stage: 'undertaking', route: exactly('lore 2, magic 1') }, (x) => { placeSpecialist(x, 'The Mourner Who Remains'); });
    expectRejected(declareSpec(s, { capability: 'magic' }), 'ILLEGAL_TARGET', "Choose one of the printed capabilities to raise");
    const anchor = declare({ anchorPair: { a: 'lore', b: 'influence' } }, (x) => { placeSpecialist(x, 'The Mourner Who Remains'); });
    expectRejected(declareSpec(anchor, { capability: 'lore' }), 'ILLEGAL_COMMAND', "That window is a stage Challenge, not an anchor attempt");
  });
  it('Ferry-Pact Notary raises Stealth for its Cheap price (0 Supplies)', () => {
    let s = declare({ stage: 'approach', route: exactly('stealth 2, lockwork 1') }, (x) => { placeSpecialist(x, 'The Ferry-Pact Notary'); });
    const supplies = s.players.world.resources.supplies;
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'specialist', sourceId: 'test-spec', choices: { capability: 'stealth' } }, 'world');
    expect(s.players.world.resources.supplies).toBe(supplies);
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    expect(level(s, 'stealth')).toBe(3);
    const lock = declare({ stage: 'approach', route: exactly('stealth 2, lockwork 1') }, (x) => { placeSpecialist(x, 'The Ferry-Pact Notary'); });
    expectRejected(declareSpec(lock, { capability: 'lockwork' }), 'ILLEGAL_TARGET', "Choose one of the printed capabilities to raise");
  });
});

describe('C2-2 World grog intervention reads its holding profile', () => {
  const grog = (s: GameState, capability: string) => attempt(s, { type: 'DeclareIntervention', sourceKind: 'worldGrog', sourceId: 'test-grog', choices: { capability } }, 'world');
  it('Account-Caller (The Black Ledger): Influence/Lore only, Potent 2', () => {
    const s = declare({ stage: 'approach', route: exactly('lockwork 1, influence 1') }, (x) => { placeWorldGrog(x, 'The Black Ledger'); });
    expectRejected(grog(s, 'lockwork'), 'ILLEGAL_TARGET', "This grog may only raise influence or lore");
    const r = grog(s, 'influence');
    expect(r.ok).toBe(true);
    const after = apply(r.state, { type: 'DeclineReply' }, 'troupe');
    expect(level(after, 'influence')).toBe(3);
  });
  it('Unfinished Worker (The Unfinished Assembly) is Potent 2', () => {
    let s = declare({ stage: 'approach', route: exactly('stealth 2, lockwork 1') }, (x) => { placeWorldGrog(x, 'The Unfinished Assembly'); });
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'worldGrog', sourceId: 'test-grog', choices: { capability: 'lockwork' } }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    expect(level(s, 'lockwork')).toBe(3);
  });
  it('Rehearsed Crowd (The Public Rehearsal) is Cheap 1: the intervention costs 0 Supplies', () => {
    const s = declare({ stage: 'approach', route: exactly('stealth 2, lockwork 1') }, (x) => { placeWorldGrog(x, 'The Public Rehearsal'); });
    const r = grog(s, 'stealth');
    expect(r.ok).toBe(true);
    expect(r.state.players.world.resources.supplies).toBe(s.players.world.resources.supplies);
    expect(r.state.players.world.resources.responses).toBe(s.players.world.resources.responses - 1);
  });
  it('an ordinary grog pays 1 Supply and raises by 1', () => {
    const s = declare({ stage: 'approach', route: exactly('stealth 2, lockwork 1') }, (x) => { placeWorldGrog(x, 'The Common Hall'); });
    const r = grog(s, 'lockwork');
    expect(r.state.players.world.resources.supplies).toBe(s.players.world.resources.supplies - 1);
    expect(level(apply(r.state, { type: 'DeclineReply' }, 'troupe'), 'lockwork')).toBe(2);
  });
  it('cannot affect an anchor attempt', () => {
    const s = declare({ anchorPair: { a: 'influence', b: 'lore' } }, (x) => { placeWorldGrog(x, 'The Black Ledger'); });
    expectRejected(grog(s, 'influence'), 'ILLEGAL_COMMAND', "A World grog intervention cannot affect an anchor attempt");
  });
});

describe('C2-3 an intervention must change a requirement', () => {
  it('an addition to a clause already at 3 is refused and nothing is charged', () => {
    const s = declare({ stage: 'approach', route: exactly('influence 3') }, (x) => { placePower(x, 'The Council of Neighbours'); });
    const r = attempt(s, { type: 'DeclareIntervention', sourceKind: 'power', sourceId: 'test-power', payment: 'safe' }, 'world');
    expectRejected(r, 'ILLEGAL_COMMAND', "influence is already at 3; the addition would not change the requirement");
    expect(r.state.players.world.resources.supplies).toBe(10);
    expect(r.state.players.world.resources.responses).toBe(3);
    expect(r.state.pending.attempt!.intervention).toBeUndefined();
  });
  it('Bound Savant Arcane alternate is checked cumulatively against the three-clause limit', () => {
    const arcane = (x: GameState) => {
      const sit = activeSit(x);
      sit.definitionId = 'the-working-at-the-unfinished-tower'; sit.position = 2; // Arcane; Securing B: Force 2 AND Stealth 1
      placeSpecialist(x, 'Bound Savant');
    };
    const s = declare({ stage: 'securing', route: exactly('force 2, stealth 1') }, arcane);
    expect(s.pending.attempt!.routeId).toBeDefined();
    // Lore 1 AND Magic 1 on a two-clause route would make four clauses: that option is illegal.
    expectRejected(declareSpec(s), 'ILLEGAL_COMMAND', "A route can have at most three clauses");
    // The printed Lore 1 alone remains legal.
    const r = declareSpec(s, { alternate: false });
    expect(r.ok ? 'ok' : r.error.message).toBe('ok');
    expect(level(apply(r.state, { type: 'DeclineReply' }, 'troupe'), 'lore')).toBe(1);
  });
});

describe('C2-4 forced-choice options execute their printed data', () => {
  const offer = (option: string) => {
    let s = declare({ stage: 'securing', route: exactly('influence 2, lore 1') }, (x) => { x.players.world.hand.push(card('Everyone Has a Better Offer').id); });
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: card('Everyone Has a Better Offer').id }, 'world');
    expect(s.pending.attempt!.intervention!.forcedOptions).toEqual(['world-supply', 'raise-influence']);
    s = apply(s, { type: 'ResolveForcedChoice', option }, 'troupe');
    return { before: s.players.world.resources.supplies, after: apply(s, { type: 'DeclineReply' }, 'troupe') };
  };
  it('Everyone Has a Better Offer: "raise-influence" raises the named Influence clause', () => {
    const { before, after } = offer('raise-influence');
    expect(level(after, 'influence')).toBe(3);
    expect(after.players.world.resources.supplies).toBe(before);
  });
  it('Everyone Has a Better Offer: "world-supply" gains the World 1 Supply and leaves Influence', () => {
    const { before, after } = offer('world-supply');
    expect(level(after, 'influence')).toBe(2);
    expect(after.players.world.resources.supplies).toBe(before + 1);
  });
  const river = (route: string, option: string, cane = false) => {
    let s = declare({ stage: 'approach', route: exactly(route) }, (x) => {
      const powerId = placePower(x, 'The River Keeps Its Price');
      if (cane) {
        const def = card('Trick Cane');
        activeSit(x).attached.push({ kind: 'attachedPermanent', id: 'att-cane', definitionId: def.id, rulesName: def.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: false, hostId: powerId });
      }
    });
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'power', sourceId: 'test-power', payment: 'safe' }, 'world');
    expect(s.pending.attempt!.intervention!.forcedOptions).toEqual(['lose-supply', 'raise-force']);
    s = apply(s, { type: 'ResolveForcedChoice', option }, 'troupe');
    const troupeBefore = s.players.troupe.resources.supplies;
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    return { s, troupeLoss: troupeBefore - s.players.troupe.resources.supplies };
  };
  it('The River Keeps Its Price: "lose-supply" costs the Troupe 1 Supply and leaves Force unchanged', () => {
    const { s, troupeLoss } = river('force 2, lore 1', 'lose-supply');
    expect(level(s, 'force')).toBe(2);
    expect(troupeLoss).toBe(1);
  });
  it('The River Keeps Its Price: "raise-force" raises Force by exactly 1 (Force 1 → 2)', () => {
    const { s, troupeLoss } = river('force 1', 'raise-force');
    expect(level(s, 'force')).toBe(2);
    expect(troupeLoss).toBe(0);
  });
  it('The River with Trick Cane (Potent 2): the requirement increase becomes +2, the Supply loss stays 1', () => {
    expect(level(river('force 1', 'raise-force', true).s, 'force')).toBe(3);
    const lose = river('force 1', 'lose-supply', true);
    expect(level(lose.s, 'force')).toBe(1);
    expect(lose.troupeLoss).toBe(1);
  });
});

describe('C2-5 a printed suppression capability cannot be retargeted', () => {
  it('The Choir suppresses Force even when the World names Influence', () => {
    let s = declare({ stage: 'approach', route: exactly('force 2, influence 1') }, (x) => { placePower(x, 'The Choir of Unsettled Dead'); });
    const bran = partyId(s, 'bran');
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'power', sourceId: 'test-power', payment: 'safe', choices: { targetId: bran, capability: 'influence' } }, 'world');
    expect(s.pending.attempt!.intervention!.suppress).toMatchObject({ targetId: bran, capability: 'force' });
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    s = apply(s, { type: 'AllocateSources', leaderCapability: 'force', assistantId: bran, assistantCapability: 'influence' }, 'troupe');
    // Bran's Influence still counts; only Force is suppressed.
    expect(s.log.events.some((e) => e.type === 'ContributionSuppressed')).toBe(false);
  });
});

describe('C2-6 Day Plan targeting and preconditions', () => {
  const troupeTurn = (s: GameState) => (s.activeSeat === 'world' ? apply(s, { type: 'Pass' }, 'world') : s);
  const faceDown = (s: GameState, sitIndex: number, id: string) => {
    const def = card('The Loud Alderman');
    s.situations[sitIndex]!.zone.support.push({ kind: 'specialist', id, definitionId: def.id, rulesName: def.rulesName, controller: 'world', owner: 'world', face: 'down', isToken: true, used: false });
  };
  const play = (s: GameState, name: string, choices: Record<string, unknown>) => {
    s.players.troupe.hand.push(card(name).id);
    s.players.troupe.resources.supplies = 10;
    return reduce(ctx, s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: card(name).id, choices } }, 'troupe');
  };
  it('Word from Both Banks needs items at two different live Situations', () => {
    const s = troupeTurn(started());
    faceDown(s, 0, 'fd-a'); faceDown(s, 0, 'fd-b'); faceDown(s, 1, 'fd-c');
    expectRejected(play(structuredClone(s), 'Word from Both Banks', { targetIds: ['fd-a', 'fd-b'] }), 'ILLEGAL_COMMAND', "Choose the items at different live Situations");
    const r = play(structuredClone(s), 'Word from Both Banks', { targetIds: ['fd-a', 'fd-c'] });
    expect(r.ok).toBe(true);
    const up = (id: string) => r.state.situations.flatMap((x) => x.zone.support).find((p) => p.id === id)!.face;
    expect([up('fd-a'), up('fd-b'), up('fd-c')]).toEqual(['up', 'down', 'up']);
  });
  const holding = (s: GameState, name: string, id: string, where: 'covenant' | number, controller: 'troupe' | 'world' = 'troupe') => {
    const def = db.cards.find((c) => c.family === 'holding' && c.rulesName === name)!;
    const ref: PermanentRef = { kind: 'holding', id, definitionId: def.id, rulesName: def.rulesName, controller, owner: controller, face: 'up', isToken: true, role: 'permanent' };
    if (where === 'covenant') s.covenant.holdings.push(ref); else s.situations[where]!.zone.holding = ref;
  };
  it('Training for the Work Ahead: fixed Force/Lore at 1-2 only; never the Willing Hand; any controller', () => {
    const s = troupeTurn(started());
    holding(s, 'Well Regarded', 'h-willing', 'covenant');
    holding(s, 'The Mercenary Hall', 'h-merc', 'covenant');
    holding(s, "Greybank's Gatehouse", 'h-gate-world', 1, 'world');
    expectRejected(play(structuredClone(s), 'Training for the Work Ahead', { holdingId: 'h-willing', capability: 'force' }), 'ILLEGAL_COMMAND', "The holding's profile does not list force at an eligible level");
    expectRejected(play(structuredClone(s), 'Training for the Work Ahead', { holdingId: 'h-merc', capability: 'lore' }), 'ILLEGAL_COMMAND', "The holding's profile does not list lore at an eligible level"); // lists no Lore
    const merc = play(structuredClone(s), 'Training for the Work Ahead', { holdingId: 'h-merc', capability: 'force' });
    expect(merc.ok).toBe(true);
    expect(merc.state.covenant.holdings.find((h) => h.id === 'h-merc')!.upgrades).toEqual([{ capability: 'force', level: 3 }]);
    const again = troupeTurn(merc.state);
    expect(again.activeSeat).toBe('troupe');
    expectRejected(play(again, 'Training for the Work Ahead', { holdingId: 'h-merc', capability: 'force' }), 'ILLEGAL_COMMAND', "The holding's profile does not list force at an eligible level"); // already 3
    const world = play(structuredClone(s), 'Training for the Work Ahead', { holdingId: 'h-gate-world', capability: 'force' });
    expect(world.ok).toBe(true);
    expect(world.state.situations[1]!.zone.holding!.upgrades).toEqual([{ capability: 'force', level: 2 }]);
  });
  it("named enhancement of another controller's holding enhances that instance, not your own", () => {
    const s = troupeTurn(started());
    holding(s, "Greybank's Gatehouse", 'h-gate-own', 'covenant');
    holding(s, "Greybank's Gatehouse", 'h-gate-world', 1, 'world');
    const r = play(s, "Greybank's Gatehouse", { mode: 'enhance', holdingId: 'h-gate-world', capability: 'force' });
    expect(r.ok ? 'ok' : r.error.message).toBe('ok');
    expect(r.state.situations[1]!.zone.holding!.upgrades).toEqual([{ capability: 'force', level: 2 }]);
    expect(r.state.covenant.holdings.find((h) => h.id === 'h-gate-own')!.upgrades).toBeUndefined();
    expectRejected(play(structuredClone(s), "Greybank's Gatehouse", { mode: 'enhance', holdingId: 'no-such-holding', capability: 'force' }), 'ILLEGAL_COMMAND', "That holding cannot be enhanced by this card");
  });
});

describe('C2-7 Negate: commitment Drives resolve before the attempt ends', () => {
  it('a committed-Influence Drive fires, then The Apparatus Is Seized ends the attempt with no base Cast', () => {
    let s = declare({ stage: 'approach', route: exactly('influence 2, lockwork 1'), leader: 'caterina' }, (x) => {
      placePower(x, 'The Gossip With Two Voices');
      x.players.world.hand.push(card('The Apparatus Is Seized').id);
    });
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: card('The Apparatus Is Seized').id }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    const before = s.log.events.length;
    s = apply(s, { type: 'AllocateSources', leaderCapability: 'influence' }, 'troupe');
    const types = s.log.events.slice(before).map((e) => e.type);
    expect(types.indexOf('DriveFired')).toBeGreaterThanOrEqual(0);
    expect(types.indexOf('DriveFired')).toBeLessThan(types.indexOf('AttemptNegated'));
    expect(types).not.toContain('CastRecorded');
    expect(activeSit(s).zone.powerSlot!.strain).toBe(1);
  });
  it('a carried-tool Drive is resolved in the same commitment step', () => {
    let s = declare({ stage: 'approach', route: exactly('stealth 2, lockwork 1') }, (x) => {
      carryTool(x, 'Quiet Passage Kit');
      placePower(x, 'The Workshop That Never Closes'); // Drive: the first carried tool or grog contribution
      x.players.world.hand.push(card('The Apparatus Is Seized').id);
    });
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: card('The Apparatus Is Seized').id }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    const before = s.log.events.length;
    s = apply(s, { type: 'AllocateSources', leaderCapability: 'force', externalId: 'test-tool', externalCapability: 'stealth' }, 'troupe');
    const types = s.log.events.slice(before).map((e) => e.type);
    expect(types.indexOf('DriveFired')).toBeGreaterThanOrEqual(0);
    expect(types.indexOf('DriveFired')).toBeLessThan(types.indexOf('AttemptNegated'));
    expect(s.equipment.find((t) => t.id === 'test-tool')!.used).toBe(true);
  });
});

describe('C2-8 attachments follow their host', () => {
  it('a specialist Relocated from the reserve brings its held attachments back into play', () => {
    let s = started();
    const spec = card('The Loud Alderman');
    const pia = card('Paid in Advance');
    s.reserve.push({ kind: 'specialist', id: 'res-spec', definitionId: spec.id, rulesName: spec.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: true, used: false,
      attachmentsHeld: [{ kind: 'attachedPermanent', id: 'att-pia', definitionId: pia.id, rulesName: pia.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: false, hostId: 'res-spec' }] });
    const dest = s.situations.find((x) => x.live && x.zone.support.length < 4)!;
    s = apply(s, { type: 'DayAction', action: { kind: 'RelocatePiece', pieceId: 'res-spec', destinationSituationId: dest.id } }, 'world');
    const sit = s.situations.find((x) => x.id === dest.id)!;
    expect(sit.attached.find((a) => a.id === 'att-pia')?.hostId).toBe('res-spec');
    expect(sit.zone.support.find((p) => p.id === 'res-spec')!.attachmentsHeld).toEqual([]);
  });
  it("The Bailiff's New Posting moves the power's attachments with it and cannot take a reserve power", () => {
    let s = started();
    const from = s.situations.find((x) => x.live && x.zone.powerSlot)!;
    const to = s.situations.find((x) => x.live && !x.zone.powerSlot)!;
    const power = from.zone.powerSlot!;
    const cane = card('Trick Cane');
    from.attached.push({ kind: 'attachedPermanent', id: 'att-cane', definitionId: cane.id, rulesName: cane.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: false, hostId: power.id });
    const posting = card("The Bailiff's New Posting").id;
    s.players.world.hand.push(posting, posting);
    const reservePower: PermanentRef = { ...structuredClone(power), id: 'res-power', attached: [] };
    s.reserve.push(reservePower);
    expectRejected(attempt(s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: posting, choices: { powerId: 'res-power', situationId: to.id } } }, 'world'), 'ILLEGAL_COMMAND', "Choose a power assigned to a live Situation");
    s = apply(s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: posting, choices: { powerId: power.id, situationId: to.id } } }, 'world');
    expect(s.situations.find((x) => x.id === to.id)!.attached.find((a) => a.id === 'att-cane')?.hostId).toBe(power.id);
    expect(s.situations.find((x) => x.id === from.id)!.attached.some((a) => a.id === 'att-cane')).toBe(false);
  });
});

describe('C2-9 / C2-11 prepared Plans are addressed by instance', () => {
  it('a World Plan cannot be named by a guessed card id: the rejection matches a bogus id (no oracle)', () => {
    let s = started();
    const sit = s.situations[0]!;
    s.players.world.preparedPlans.push({ instanceId: 'wp-x', cardId: card('The Apparatus Is Seized').id, mode: 'placed', situationId: sit.id, marker: 1, prepaid: true, knownIdentity: false });
    s.players.troupe.resources.intelBySituation[sit.id] = 2;
    s = apply(s, { type: 'Pass' }, 'world');
    const guessed = attempt(s, { type: 'SpendIntel', situationId: sit.id, itemId: card('The Apparatus Is Seized').id }, 'troupe');
    const bogus = attempt(s, { type: 'SpendIntel', situationId: sit.id, itemId: 'not-a-card' }, 'troupe');
    expectRejected(guessed, 'ILLEGAL_TARGET', "Choose a face-down item there");
    expect(!guessed.ok && !bogus.ok && guessed.error).toEqual(!bogus.ok && bogus.error);
    const byHandle = apply(s, { type: 'SpendIntel', situationId: sit.id, itemId: 'wp-x' }, 'troupe');
    expect(byHandle.players.world.preparedPlans[0]!.knownIdentity).toBe(true);
  });
  it('an own card id resolves to the copy at the active Situation, not the first copy', () => {
    const plan = card('The Route We Prepared').id;
    let s = declare({ stage: 'approach', route: exactly('stealth 2') }, (x) => {
      const other = x.situations.find((y) => y.live && y.id !== activeSit(x).id)!;
      x.players.troupe.preparedPlans.push({ instanceId: 'tp-elsewhere', cardId: plan, mode: 'placed', situationId: other.id, marker: 1, prepaid: true, knownIdentity: false });
      x.players.troupe.preparedPlans.push({ instanceId: 'tp-here', cardId: plan, mode: 'placed', situationId: activeSit(x).id, marker: 2, prepaid: true, knownIdentity: false });
    });
    s = apply(s, { type: 'DeclineIntervention' }, 'world');
    s = apply(s, { type: 'InvokeReply', planId: plan }, 'troupe');
    expect(s.players.troupe.preparedPlans.map((p) => p.instanceId)).toEqual(['tp-elsewhere']);
  });
});

describe('C2-12 Preparations at the Ford: only while continuously prepared at the same Situation', () => {
  function ford(transfer: boolean): number | undefined {
    let s = started();
    const ford = card('Preparations at the Ford').id;
    s.players.world.hand.push(ford, card('Transfer Preparations').id);
    s.players.world.resources.supplies = 10;
    const target = s.situations[0]!;
    const elsewhere = s.situations[1]!;
    s = apply(s, { type: 'DayAction', action: { kind: 'PreparePlan', cardId: ford, situationId: transfer ? elsewhere.id : target.id } }, 'world');
    const instanceId = s.players.world.preparedPlans.at(-1)!.instanceId!;
    if (transfer) {
      s = apply(s, { type: 'Pass' }, 'troupe');
      s = apply(s, { type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: card('Transfer Preparations').id, choices: { planId: instanceId, situationId: target.id } } }, 'world');
    }
    s = submitNeeded(toDusk(s));
    const party = s.players.troupe.creatures.filter((c) => ['tomas', 'bran', 'caterina'].includes(c.definitionId)).map((c) => c.id);
    s = apply(s, { type: 'CommitEndeavour', situationId: target.id, party, carried: [] }, 'troupe');
    const def = db.getSituation(activeSit(s).definitionId);
    const route = (['A', 'B'] as const).find((r) => { const x = def.positions[activeSit(s).position - 1]!.routes.approach[r]; return !x.closed && !x.capabilities.some((c) => c.capability === 'force'); })!;
    s = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route, leaderId: party[0]! } }, 'troupe');
    s = apply(s, { type: 'FinishStep1bIntel' }, 'troupe');
    s = apply(s, { type: 'DeclareIntervention', sourceKind: 'preparedPlan', sourceId: instanceId }, 'world');
    s = apply(s, { type: 'DeclineReply' }, 'troupe');
    return level(s, 'force');
  }
  it('prepared by a Day Prepare here and never moved: Force 2', () => { expect(ford(false)).toBe(2); });
  it('moved here by Transfer Preparations: only Force 1', () => { expect(ford(true)).toBe(1); });
});

describe('review nit: reveal event type follows the permanent kind', () => {
  it('a face-down attached permanent leaving play is not announced as a grog', async () => {
    const { removePiece } = await import('../src/phases.ts');
    const s = started();
    const cane = card('Trick Cane');
    const att: PermanentRef = { kind: 'attachedPermanent', id: 'fd-att', definitionId: cane.id, rulesName: cane.rulesName, controller: 'world', owner: 'world', face: 'down', isToken: false, hostId: 'x' };
    s.situations[0]!.attached.push(att);
    const events: GameState['log']['events'] = [];
    removePiece(s, att, events);
    expect(events.map((e) => e.type)).toContain('PermanentRevealed');
    expect(events.map((e) => e.type)).not.toContain('GrogRevealed');
  });
});
