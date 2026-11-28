/**
 * C2-10: every Night Plan, World power and specialist window in the card data, with one legal
 * and at least one illegal case each, played through `reduce`. The completeness test at the end
 * fails if a card with a Night window is missing from the table.
 */
import { describe, expect, it } from 'vitest';
import { reduce, type Command, type GameState, type Seat } from '../src/index.ts';
import { apply, card, ctx, db } from '@rc1/testkit';
import { expectRejected } from '@rc1/testkit/vitest';
import { unknownWindowWording, windowTexts } from '../src/windows.ts';
import {
  activeSit, carryTool, declare, exactly, nightAt, partyId, placePower, placeSpecialist, type NightSetup,
} from './scenario.ts';

type Step = { setup: NightSetup; before?: (s: GameState) => void; run: (s: GameState) => { command: Command; actor: Seat }; reach?: (s: GameState) => GameState };
interface Row { name: string; legal: Step; illegal: Step[] }

const anchor = (a: string, b: string, stage: NightSetup['stage'] = 'approach'): NightSetup => ({ anchorPair: { a, b }, stage });
const at = (stage: NightSetup['stage'], spec: string): NightSetup => ({ stage, route: exactly(spec) });

// ------------------------------------------------------------------ World interventions
function handPlan(name: string, choices: (s: GameState) => Record<string, unknown> = () => ({})) {
  return {
    before: (s: GameState) => { s.players.world.hand.push(card(name).id); },
    run: (s: GameState) => ({ command: { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: card(name).id, choices: choices(s) } as Command, actor: 'world' as Seat }),
  };
}
function power(name: string, choices: (s: GameState) => Record<string, unknown> = () => ({})) {
  return {
    before: (s: GameState) => { placePower(s, name); },
    run: (s: GameState) => ({ command: { type: 'DeclareIntervention', sourceKind: 'power', sourceId: 'test-power', payment: 'safe', choices: choices(s) } as Command, actor: 'world' as Seat }),
  };
}
function specialist(name: string, choices: (s: GameState) => Record<string, unknown> = () => ({})) {
  return {
    before: (s: GameState) => { placeSpecialist(s, name); },
    run: (s: GameState) => ({ command: { type: 'DeclareIntervention', sourceKind: 'specialist', sourceId: 'test-spec', choices: choices(s) } as Command, actor: 'world' as Seat }),
  };
}
const withBefore = (src: { before: (s: GameState) => void; run: Step['run'] }, setup: NightSetup, extra?: (s: GameState) => void): Step =>
  ({ setup, before: (s) => { src.before(s); extra?.(s); }, run: src.run });

const bran = (s: GameState) => partyId(s, 'bran');
const caterina = (s: GameState) => partyId(s, 'caterina');
function strainedRemotePower(strain: number) {
  return (s: GameState) => {
    const other = s.situations.find((x) => x.live && x.id !== activeSit(s).id && !x.zone.powerSlot)!;
    const def = card('The Watching Bell');
    other.zone.powerSlot = { kind: 'power', id: 'remote-power', definitionId: def.id, rulesName: def.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: true, strain: strain as 0, broken: false, used: false };
  };
}
const otherBelowFinal = (s: GameState) => s.situations.find((x) => x.live && x.id !== activeSit(s).id && x.position < 3)!.id;

// ------------------------------------------------------------------ Troupe Replies
/** Reach the Reply window (step 3) after the World declines, or after `intervene`. */
function reply(name: string, opts: { capability?: string; intervene?: (s: GameState) => GameState } = {}) {
  return {
    before: (s: GameState) => { s.players.troupe.hand.push(card(name).id); },
    reach: (s: GameState) => opts.intervene ? opts.intervene(s) : apply(s, { type: 'DeclineIntervention' }, 'world'),
    run: () => ({ command: { type: 'InvokeReply', planId: card(name).id, ...(opts.capability ? { capability: opts.capability } : {}) } as Command, actor: 'troupe' as Seat }),
  };
}
const replyStep = (src: ReturnType<typeof reply>, setup: NightSetup, extra?: (s: GameState) => void): Step =>
  ({ setup, before: (s) => { src.before(s); extra?.(s); }, reach: src.reach, run: src.run });
const oldNameIntervention = (s: GameState): GameState => {
  s.players.world.hand.push(card('Someone Knows the Old Name').id);
  return apply(s, { type: 'DeclareIntervention', sourceKind: 'handPlan', sourceId: card('Someone Knows the Old Name').id }, 'world');
};
/** Fail one stage Challenge first (the Rubble precondition), then declare again. */
function afterFailedChallenge(s: GameState): GameState {
  let n = apply(s, { type: 'DeclineIntervention' }, 'world');
  n = apply(n, { type: 'DeclineReply' }, 'troupe');
  n = apply(n, { type: 'AllocateSources' }, 'troupe'); // the leader contributes nothing: the Challenge fails
  if (n.pending.attempt?.step === 7) n = apply(n, { type: 'ConcedeOrFail', choice: 'fail' }, 'troupe');
  const sit = activeSit(n);
  const route = (['A', 'B'] as const).find((r) => !db.getSituation(sit.definitionId).positions[sit.position - 1]!.routes[n.night!.stage][r].closed)!;
  n = apply(n, { type: 'NightAction', action: { kind: 'Challenge', route, leaderId: partyId(n, 'bran') } }, 'troupe');
  n = apply(n, { type: 'FinishStep1bIntel' }, 'troupe');
  return apply(n, { type: 'DeclineIntervention' }, 'world');
}

// ------------------------------------------------------------------ Night-action Replies
interface ActionStep { before?: (s: GameState) => void; action: (s: GameState) => Command; invoke: (s: GameState) => Command }
const regroup = (s: GameState): Command => ({ type: 'NightAction', action: { kind: 'Regroup', personId: partyId(s, 'tomas') } });
const reconIntel = (s: GameState): Command => ({ type: 'NightAction', action: { kind: 'Reconnoitre', personId: partyId(s, 'tomas'), mode: 'intel' } });
const reconReveal = (s: GameState): Command => ({ type: 'NightAction', action: { kind: 'Reconnoitre', personId: partyId(s, 'tomas'), mode: 'reveal', itemId: 'hidden-spec' } });
const hiddenWorldPlan = (s: GameState) => {
  s.players.world.preparedPlans.push({ instanceId: 'wp-hidden', cardId: card('The Sanctuary Has Conditions').id, mode: 'placed', situationId: activeSit(s).id, marker: 1, prepaid: true, knownIdentity: false });
  const def = card('The Loud Alderman');
  activeSit(s).zone.support.push({ kind: 'specialist', id: 'hidden-spec', definitionId: def.id, rulesName: def.rulesName, controller: 'world', owner: 'world', face: 'down', isToken: true, used: false });
};
const actionRows: { name: string; legal: ActionStep; illegal: ActionStep }[] = [
  {
    name: 'A Rest Before Dawn',
    legal: { before: (s) => { s.players.troupe.creatures.find((c) => c.definitionId === 'tomas')!.fatigue = 'old'; }, action: regroup, invoke: () => ({ type: 'InvokeReply', planId: card('A Rest Before Dawn').id }) },
    illegal: { action: regroup, invoke: () => ({ type: 'InvokeReply', planId: card('A Rest Before Dawn').id }) }, // target has no Fatigue
  },
  {
    name: 'Take My Place at the Winch',
    legal: { action: regroup, invoke: (s) => ({ type: 'InvokeReply', planId: card('Take My Place at the Winch').id, targetId: partyId(s, 'bran') }) },
    illegal: { action: reconIntel, invoke: (s) => ({ type: 'InvokeReply', planId: card('Take My Place at the Winch').id, targetId: partyId(s, 'bran') }) },
  },
  {
    name: 'Names Written Before Nightfall',
    legal: { before: hiddenWorldPlan, action: reconIntel, invoke: () => ({ type: 'InvokeReply', planId: card('Names Written Before Nightfall').id, targetId: 'wp-hidden' }) },
    illegal: { before: hiddenWorldPlan, action: reconReveal, invoke: () => ({ type: 'InvokeReply', planId: card('Names Written Before Nightfall').id, targetId: 'wp-hidden' }) },
  },
];

const rows: Row[] = [
  // World Night Plans
  // The Stun target must offer a capability matching the route (manual ch. 5 "Stun"): Caterina has Stealth.
  { name: 'A Summons You Cannot Ignore', legal: withBefore(handPlan('A Summons You Cannot Ignore', (s) => ({ targetId: caterina(s) })), at('approach', 'stealth 2')), illegal: [withBefore(handPlan('A Summons You Cannot Ignore', (s) => ({ targetId: caterina(s) })), anchor('stealth', 'lore'))] },
  { name: 'A Working Unmade', legal: withBefore(handPlan('A Working Unmade'), anchor('magic', 'lore')), illegal: [withBefore(handPlan('A Working Unmade'), at('approach', 'stealth 2'))] },
  { name: 'An Unstable Working', legal: withBefore(handPlan('An Unstable Working'), anchor('magic', 'lore')), illegal: [withBefore(handPlan('An Unstable Working'), at('undertaking', 'magic 3, lore 1'))] },
  { name: 'Borrowed Authority', legal: withBefore(handPlan('Borrowed Authority', (s) => ({ targetId: caterina(s) })), at('approach', 'influence 2, lore 1')), illegal: [withBefore(handPlan('Borrowed Authority', (s) => ({ targetId: caterina(s) })), at('approach', 'stealth 2'))] },
  {
    name: 'Everyone Has a Better Offer', legal: withBefore(handPlan('Everyone Has a Better Offer'), at('securing', 'influence 2, lore 1')),
    illegal: [withBefore(handPlan('Everyone Has a Better Offer'), at('approach', 'influence 2, lore 1')), withBefore(handPlan('Everyone Has a Better Offer'), at('securing', 'influence 3')), withBefore(handPlan('Everyone Has a Better Offer'), at('securing', 'influence 2, lore 1'), (s) => { s.players.world.resources.supplies = 12; })],
  },
  { name: 'Guard the Weak Point', legal: withBefore(handPlan('Guard the Weak Point', () => ({ capability: 'stealth' })), anchor('stealth', 'lore')), illegal: [withBefore(handPlan('Guard the Weak Point', () => ({ capability: 'stealth' })), at('approach', 'stealth 2, lore 1'))] },
  { name: 'Our People Need Time', legal: withBefore(handPlan('Our People Need Time', () => ({ powerId: 'remote-power' })), at('approach', 'stealth 2'), strainedRemotePower(1)), illegal: [withBefore(handPlan('Our People Need Time', () => ({ powerId: 'remote-power' })), at('approach', 'stealth 2'), strainedRemotePower(0)), withBefore(handPlan('Our People Need Time', () => ({ powerId: 'remote-power' })), anchor('stealth', 'lore'), strainedRemotePower(1))] },
  { name: 'Preparations at the Ford', legal: withBefore(handPlan('Preparations at the Ford'), at('approach', 'stealth 2')), illegal: [withBefore(handPlan('Preparations at the Ford'), anchor('stealth', 'lore'))] },
  { name: 'Shelter on Their Terms', legal: withBefore(handPlan('Shelter on Their Terms', (s) => ({ situationId: otherBelowFinal(s) })), at('approach', 'influence 2, lore 1')), illegal: [withBefore(handPlan('Shelter on Their Terms', (s) => ({ situationId: otherBelowFinal(s) })), at('approach', 'influence 3')), withBefore(handPlan('Shelter on Their Terms', (s) => ({ situationId: activeSit(s).id })), at('approach', 'influence 2, lore 1'))] },
  { name: 'Someone Knows the Old Name', legal: withBefore(handPlan('Someone Knows the Old Name'), at('approach', 'stealth 2')), illegal: [withBefore(handPlan('Someone Knows the Old Name'), anchor('stealth', 'lore'))] },
  { name: 'The Account Comes Due', legal: withBefore(handPlan('The Account Comes Due'), at('approach', 'stealth 2')), illegal: [withBefore(handPlan('The Account Comes Due'), at('approach', 'stealth 2'), (s) => { s.players.troupe.resources.supplies = 0; })] },
  { name: 'The Apparatus Is Seized', legal: withBefore(handPlan('The Apparatus Is Seized'), anchor('lockwork', 'stealth')), illegal: [withBefore(handPlan('The Apparatus Is Seized'), at('approach', 'stealth 2'))] },
  { name: 'The Crowded Threshold', legal: withBefore(handPlan('The Crowded Threshold', (s) => ({ targetId: caterina(s) })), at('approach', 'stealth 2, lockwork 1')), illegal: [withBefore(handPlan('The Crowded Threshold', (s) => ({ targetId: caterina(s) })), at('undertaking', 'force 2, stealth 1'))] },
  { name: 'The Invitation Is Revoked', legal: withBefore(handPlan('The Invitation Is Revoked'), at('approach', 'influence 3')), illegal: [withBefore(handPlan('The Invitation Is Revoked'), at('approach', 'stealth 2')), withBefore(handPlan('The Invitation Is Revoked'), at('undertaking', 'influence 3')), withBefore(handPlan('The Invitation Is Revoked'), anchor('influence', 'lore'))] },
  { name: 'The Sanctuary Has Conditions', legal: withBefore(handPlan('The Sanctuary Has Conditions'), at('approach', 'stealth 2')), illegal: [withBefore(handPlan('The Sanctuary Has Conditions'), anchor('stealth', 'lore'))] },

  // Troupe Replies to an attempt
  { name: 'A Working Held in Reserve', legal: replyStep(reply('A Working Held in Reserve'), anchor('magic', 'lore')), illegal: [replyStep(reply('A Working Held in Reserve'), at('approach', 'stealth 2'))] },
  { name: 'Hold the Result Together', legal: replyStep(reply('Hold the Result Together'), at('securing', 'lore 2, magic 1')), illegal: [replyStep(reply('Hold the Result Together'), at('undertaking', 'lore 2')), replyStep(reply('Hold the Result Together'), at('securing', 'lockwork 1'))] },
  { name: 'Measure Twice, Descend Once', legal: replyStep(reply('Measure Twice, Descend Once'), at('approach', 'lore 2')), illegal: [replyStep(reply('Measure Twice, Descend Once'), at('undertaking', 'lore 2'))] },
  { name: 'Somebody Knows the Way', legal: replyStep(reply('Somebody Knows the Way'), at('approach', 'stealth 2')), illegal: [replyStep(reply('Somebody Knows the Way'), at('approach', 'force 3'))] },
  { name: 'The Last Contingency', legal: replyStep(reply('The Last Contingency'), at('approach', 'stealth 2')), illegal: [replyStep(reply('The Last Contingency'), anchor('stealth', 'lore'))] },
  { name: 'The Reserve We Kept', legal: replyStep(reply('The Reserve We Kept', { intervene: oldNameIntervention }), at('undertaking', 'lore 2')), illegal: [replyStep(reply('The Reserve We Kept'), at('undertaking', 'lore 2')), replyStep(reply('The Reserve We Kept', { intervene: oldNameIntervention }), at('approach', 'lore 2'))] },
  { name: 'The Route We Prepared', legal: replyStep(reply('The Route We Prepared'), at('approach', 'stealth 2')), illegal: [replyStep(reply('The Route We Prepared'), at('approach', 'force 3'))] },
  { name: 'The Weight We Can Bear', legal: replyStep(reply('The Weight We Can Bear'), at('approach', 'force 3')), illegal: [replyStep(reply('The Weight We Can Bear'), at('approach', 'stealth 2'))] },
  { name: 'What the Rubble Revealed', legal: replyStep({ ...reply('What the Rubble Revealed'), reach: afterFailedChallenge }, at('approach', 'lore 2')), illegal: [replyStep(reply('What the Rubble Revealed'), at('approach', 'lore 2'))] },
  { name: 'The Answer Already Sent', legal: replyStep(reply('The Answer Already Sent', { intervene: oldNameIntervention }), at('approach', 'stealth 2')), illegal: [replyStep(reply('The Answer Already Sent'), at('approach', 'stealth 2'))] },

  // World powers (default window "stage Challenge or Work an anchor" plus printed conditions)
  { name: 'Custodian Under Water', legal: withBefore(power('Custodian Under Water'), anchor('lore', 'magic')), illegal: [withBefore(power('Custodian Under Water'), at('approach', 'stealth 3, lore 2'))] },
  { name: 'The Choir of Unsettled Dead', legal: withBefore(power('The Choir of Unsettled Dead', (s) => ({ targetId: bran(s) })), at('approach', 'force 2, lore 1')), illegal: [withBefore(power('The Choir of Unsettled Dead', (s) => ({ targetId: bran(s) })), at('approach', 'stealth 2'))] },
  { name: 'The Commissioner No One Has Met', legal: withBefore(power('The Commissioner No One Has Met'), anchor('stealth', 'lore')), illegal: [withBefore(power('The Commissioner No One Has Met'), at('approach', 'stealth 2, lore 1, lockwork 1'))] },
  { name: 'The Council of Neighbours', legal: withBefore(power('The Council of Neighbours'), at('approach', 'stealth 2')), illegal: [withBefore(power('The Council of Neighbours'), at('approach', 'influence 3'))] },
  { name: 'The Crooked Man', legal: withBefore(power('The Crooked Man'), at('approach', 'influence 2')), illegal: [withBefore(power('The Crooked Man'), at('approach', 'stealth 2'))] },
  { name: 'The Exacting Bailiff', legal: withBefore(power('The Exacting Bailiff', (s) => ({ targetId: caterina(s) })), at('approach', 'stealth 2')), illegal: [withBefore(power('The Exacting Bailiff', (s) => ({ targetId: caterina(s) })), at('approach', 'influence 3'))] },
  { name: 'The Gossip With Two Voices', legal: withBefore(power('The Gossip With Two Voices'), at('approach', 'force 2, lore 1')), illegal: [withBefore(power('The Gossip With Two Voices'), at('approach', 'force 1')), withBefore(power('The Gossip With Two Voices'), anchor('force', 'lore'))] },
  { name: 'The Ledger Nobody Can Read', legal: withBefore(power('The Ledger Nobody Can Read'), at('approach', 'stealth 2')), illegal: [withBefore(power('The Ledger Nobody Can Read'), at('approach', 'lore 3, influence 2'))] },
  { name: 'The Reed-Crowned Guest', legal: withBefore(power('The Reed-Crowned Guest'), at('approach', 'stealth 2')), illegal: [withBefore(power('The Reed-Crowned Guest'), at('approach', 'stealth 2, lore 1, lockwork 1'))] },
  { name: 'The River Keeps Its Price', legal: withBefore(power('The River Keeps Its Price'), at('approach', 'force 2, lore 1')), illegal: [withBefore(power('The River Keeps Its Price'), at('approach', 'force 3')), withBefore(power('The River Keeps Its Price'), anchor('force', 'lore')), withBefore(power('The River Keeps Its Price'), at('approach', 'force 2, lore 1'), (s) => { s.players.troupe.resources.supplies = 0; })] },
  { name: 'The Thing Beneath the Weir', legal: withBefore(power('The Thing Beneath the Weir'), at('approach', 'stealth 2')), illegal: [withBefore(power('The Thing Beneath the Weir'), at('approach', 'force 3'))] },
  { name: 'The Watching Bell', legal: withBefore(power('The Watching Bell'), anchor('stealth', 'lore')), illegal: [withBefore(power('The Watching Bell'), at('undertaking', 'magic 3, lore 1'))] },
  { name: 'The Workshop That Never Closes', legal: withBefore(power('The Workshop That Never Closes', () => ({ targetId: 'test-tool' })), at('approach', 'stealth 2'), (s) => { carryTool(s, 'Quiet Passage Kit'); }), illegal: [withBefore(power('The Workshop That Never Closes', () => ({ targetId: 'test-tool' })), anchor('stealth', 'lore'), (s) => { carryTool(s, 'Quiet Passage Kit'); }), withBefore(power('The Workshop That Never Closes', () => ({ targetId: 'test-tool' })), at('approach', 'stealth 2'), (s) => { carryTool(s, 'Letters of Safe Conduct'); })] },

  // Specialists
  { name: 'Bound Savant', legal: withBefore(specialist('Bound Savant', () => ({ alternate: false })), at('approach', 'stealth 2')), illegal: [withBefore(specialist('Bound Savant'), anchor('stealth', 'magic'))] },
  { name: 'Practical Deputy', legal: withBefore(specialist('Practical Deputy'), at('approach', 'stealth 2')), illegal: [withBefore(specialist('Practical Deputy'), anchor('stealth', 'lore'))] },
  { name: 'Sadistic Fey', legal: withBefore(specialist('Sadistic Fey'), at('securing', 'force 2')), illegal: [withBefore(specialist('Sadistic Fey'), at('undertaking', 'lore 2')), withBefore(specialist('Sadistic Fey'), anchor('stealth', 'lore'))] },
  { name: 'The Door-Knocker', legal: withBefore(specialist('The Door-Knocker'), at('approach', 'force 1')), illegal: [withBefore(specialist('The Door-Knocker'), at('approach', 'force 3'))] },
  { name: 'The Examiner of Hands', legal: withBefore(specialist('The Examiner of Hands', () => ({ targetId: 'test-tool' })), at('approach', 'stealth 2'), (s) => { carryTool(s, 'Quiet Passage Kit'); }), illegal: [withBefore(specialist('The Examiner of Hands', () => ({ targetId: 'test-tool' })), at('approach', 'stealth 2'), (s) => { carryTool(s, 'Letters of Safe Conduct'); }), withBefore(specialist('The Examiner of Hands', () => ({ targetId: 'test-tool' })), at('undertaking', 'stealth 2, force 1'), (s) => { carryTool(s, 'Quiet Passage Kit'); })] },
  { name: 'The Ferry-Pact Notary', legal: withBefore(specialist('The Ferry-Pact Notary', () => ({ capability: 'stealth' })), at('approach', 'stealth 2')), illegal: [withBefore(specialist('The Ferry-Pact Notary', () => ({ capability: 'force' })), at('approach', 'force 3'))] },
  { name: 'The Keeper of Unmarked Paths', legal: withBefore(specialist('The Keeper of Unmarked Paths'), at('approach', 'lore 2')), illegal: [withBefore(specialist('The Keeper of Unmarked Paths'), at('securing', 'lore 2, force 1'))] },
  { name: 'The Lantern-Bearer at Noon', legal: withBefore(specialist('The Lantern-Bearer at Noon'), at('securing', 'force 2')), illegal: [withBefore(specialist('The Lantern-Bearer at Noon'), at('approach', 'force 2, lore 1'))] },
  { name: 'The Loud Alderman', legal: withBefore(specialist('The Loud Alderman'), at('approach', 'stealth 2')), illegal: [withBefore(specialist('The Loud Alderman'), anchor('stealth', 'lore'))] },
  { name: 'The Merchant of Unlikely Certainties', legal: withBefore(specialist('The Merchant of Unlikely Certainties', () => ({ replaceCapability: 'lockwork', newCapability: 'force' })), at('approach', 'stealth 2, lockwork 1')), illegal: [withBefore(specialist('The Merchant of Unlikely Certainties', () => ({ replaceCapability: 'stealth', newCapability: 'force' })), at('approach', 'stealth 2'))] },
  { name: "The Millwright's Foreman", legal: withBefore(specialist("The Millwright's Foreman"), at('approach', 'stealth 2')), illegal: [withBefore(specialist("The Millwright's Foreman"), anchor('stealth', 'lore'))] },
  { name: 'The Moneylender', legal: withBefore(specialist('The Moneylender'), at('approach', 'stealth 2')), illegal: [withBefore(specialist('The Moneylender'), at('approach', 'stealth 2'), (s) => { s.players.troupe.resources.supplies = 0; })] },
  { name: 'The Mourner Who Remains', legal: withBefore(specialist('The Mourner Who Remains', () => ({ capability: 'influence' })), at('undertaking', 'lore 2, influence 1')), illegal: [withBefore(specialist('The Mourner Who Remains', () => ({ capability: 'influence' })), anchor('lore', 'influence')), withBefore(specialist('The Mourner Who Remains', () => ({ capability: 'stealth' })), at('approach', 'stealth 2'))] },
  { name: 'The Official Spectator', legal: withBefore(specialist('The Official Spectator', () => ({ capability: 'influence' })), at('undertaking', 'lore 2, influence 1')), illegal: [withBefore(specialist('The Official Spectator', () => ({ capability: 'lore' })), at('undertaking', 'lore 2')), withBefore(specialist('The Official Spectator', () => ({ capability: 'influence' })), at('approach', 'lore 2, influence 1'))] },
  { name: 'The Visitor Who Knows a Better Way', legal: withBefore(specialist('The Visitor Who Knows a Better Way', () => ({ firstCapability: 'stealth', secondCapability: 'lockwork' })), at('approach', 'stealth 2, lockwork 1')), illegal: [withBefore(specialist('The Visitor Who Knows a Better Way', () => ({ firstCapability: 'influence', secondCapability: 'lore' })), at('approach', 'influence 3'))] },
  { name: 'Ward Custodian', legal: withBefore(specialist('Ward Custodian'), at('undertaking', 'lore 2, influence 1')), illegal: [withBefore(specialist('Ward Custodian'), anchor('lore', 'stealth'))] },
];


/**
 * Why each illegal case is refused. A bare RegExp is the printed window's own reason (from
 * `windowProblem`); a `[RegExp, label]` pair is a refusal by another rule, labelled so the table
 * does not overstate what the window checker covers.
 */
/** A refusal reason: the message pattern, an optional non-window label, and the error code (ILLEGAL_COMMAND unless stated). */
type Why = RegExp | [RegExp, string] | [RegExp, string, 'ILLEGAL_TARGET'];
const KIND_C = /stage Challenge, not an anchor attempt/;
const KIND_A = /anchor attempt, not a stage Challenge/;
const STAGE_ = /only open (?:at|while the endeavour is at)/;
const NO_SUPPLY = /The Troupe has no Supplies/;
const MATCH: Why = [/No offered capability matches the declared route/, 'non-window: a contribution Plan needs a matching capability (manual ch. 4)'];
const CHANGE: Why = [/already at 3|at most three clauses|Only an existing requirement can be raised/, 'non-window: the intervention must change a requirement (manual ch. 4)'];
const WHY: Record<string, Why[]> = {
  'A Summons You Cannot Ignore': [KIND_C],
  'A Working Unmade': [/does not currently require magic/],
  'An Unstable Working': [/no magic clause below 3/],
  'Borrowed Authority': [/does not currently require influence/],
  'Everyone Has a Better Offer': [STAGE_, /no influence clause below 3/, /World already has 12 Supplies/],
  'Guard the Weak Point': [KIND_A],
  'Our People Need Time': [/No power at another Situation has Strain/, KIND_C],
  'Preparations at the Ford': [KIND_C],
  'Shelter on Their Terms': [/no influence clause at level 1 or 2/, [/another live Situation below its final position/, 'non-window: the named Situation must be another one below final (target validation)', 'ILLEGAL_TARGET']],
  'Someone Knows the Old Name': [KIND_C],
  'The Account Comes Due': [NO_SUPPLY],
  'The Apparatus Is Seized': [/does not currently require lockwork/],
  'The Crowded Threshold': [STAGE_],
  'The Invitation Is Revoked': [/does not currently require influence/, STAGE_, KIND_C],
  'The Sanctuary Has Conditions': [KIND_C],
  'A Working Held in Reserve': [MATCH],
  'Hold the Result Together': [STAGE_, MATCH],
  'Measure Twice, Descend Once': [STAGE_],
  'Somebody Knows the Way': [MATCH],
  'The Last Contingency': [KIND_C],
  'The Reserve We Kept': [/No surviving intervention adds or raises/, STAGE_],
  'The Route We Prepared': [MATCH],
  'The Weight We Can Bear': [MATCH],
  'What the Rubble Revealed': [[/No earlier stage Challenge in this endeavour/, 'non-window: printed "Invoke only if" precondition']],
  'The Answer Already Sent': [/needs an intervention to answer/],
  'Custodian Under Water': [CHANGE],
  'The Choir of Unsettled Dead': [/does not currently require force/],
  'The Commissioner No One Has Met': [CHANGE],
  'The Council of Neighbours': [CHANGE],
  'The Crooked Man': [CHANGE],
  'The Exacting Bailiff': [/does not currently require stealth/],
  'The Gossip With Two Voices': [/no force clause at 2 or 3/, KIND_C],
  'The Ledger Nobody Can Read': [CHANGE],
  'The Reed-Crowned Guest': [CHANGE],
  'The River Keeps Its Price': [/no force clause below 3/, KIND_C, NO_SUPPLY],
  'The Thing Beneath the Weir': [CHANGE],
  'The Watching Bell': [CHANGE],
  'The Workshop That Never Closes': [KIND_C, [/carried, unused tool or grog with a capability matching/, 'non-window: printed target condition', 'ILLEGAL_TARGET']],
  'Bound Savant': [KIND_C],
  'Practical Deputy': [KIND_C],
  'Sadistic Fey': [STAGE_, KIND_C],
  'The Door-Knocker': [/no force clause below 3/],
  'The Examiner of Hands': [/carries no unused tool or grog matching/, STAGE_],
  'The Ferry-Pact Notary': [/no stealth or magic clause below 3/],
  'The Keeper of Unmarked Paths': [STAGE_],
  'The Lantern-Bearer at Noon': [STAGE_],
  'The Loud Alderman': [KIND_C],
  'The Merchant of Unlikely Certainties': [/no level-1 clause/],
  "The Millwright's Foreman": [KIND_C],
  'The Moneylender': [NO_SUPPLY],
  'The Mourner Who Remains': [KIND_C, /no lore or influence clause below 3/],
  'The Official Spectator': [/at least two clauses/, STAGE_],
  'The Visitor Who Knows a Better Way': [/no two clauses of different levels/],
  'Ward Custodian': [KIND_C],
};
const ACTION_WHY: Record<string, Why> = {
  'A Rest Before Dawn': [/no Fatigue/, 'non-window: printed "Invoke only if" precondition'],
  'Take My Place at the Winch': /does not reply to this action/,
  'Names Written Before Nightfall': /does not reply to this action/,
};
const whyLabel = (w: Why) => (Array.isArray(w) ? w[1] : 'window');
const whyRe = (w: Why) => (Array.isArray(w) ? w[0] : w);
const whyCode = (w: Why) => (Array.isArray(w) && w.length === 3 ? w[2] : 'ILLEGAL_COMMAND');

function nightCardDefs() {
  return db.cards.filter((c) => {
    if (c.family === 'worldPower' || c.family === 'specialist') return true;
    const kind = (c.window as any)?.kind;
    return (c.family === 'worldPlan' || c.family === 'troupePlan') && (kind === 'intervention' || kind === 'reply');
  });
}

function play(step: Step) {
  const s0 = declare(step.setup, step.before);
  const s = step.reach ? step.reach(s0) : s0;
  const { command, actor } = step.run(s);
  return reduce(ctx, s, command, actor);
}
function playAction(step: ActionStep) {
  const { s } = nightAt({ stage: 'approach' });
  step.before?.(s);
  const name = (step.invoke(s) as any).planId as string;
  s.players.troupe.hand.push(name);
  const declared = apply(s, step.action(s), 'troupe');
  return reduce(ctx, declared, step.invoke(declared), 'troupe');
}

describe('C2-10 printed Night windows: every card, legal and illegal', () => {
  for (const row of rows) {
    it(`${row.name}: legal at its printed window`, () => {
      const r = play(row.legal);
      expect(r.ok ? 'ok' : r.error.message).toBe('ok');
    });
    row.illegal.forEach((step, i) => {
      const why = WHY[row.name]?.[i];
      it(`${row.name}: illegal case ${i + 1} is refused (${why ? whyLabel(why) : 'unlabelled'})`, () => {
        expect(why, 'every illegal case states why it is refused').toBeDefined();
        const r = play(step);
        expectRejected(r, whyCode(why!), whyRe(why!));
      });
    });
  }
  for (const row of actionRows) {
    it(`${row.name}: legal Reply to its Night action`, () => {
      const r = playAction(row.legal);
      expect(r.ok ? 'ok' : r.error.message).toBe('ok');
    });
    it(`${row.name}: illegal Reply is refused (${whyLabel(ACTION_WHY[row.name]!)})`, () => {
      const r = playAction(row.illegal);
      expectRejected(r, whyCode(ACTION_WHY[row.name]!), whyRe(ACTION_WHY[row.name]!));
    });
  }
  it('a multi-stage window (Sadistic Fey: Approach or Securing) is open at each printed stage', () => {
    const r = play(withBefore(specialist('Sadistic Fey'), at('approach', 'stealth 2')));
    expect(r.ok ? 'ok' : r.error.message).toBe('ok');
  });
  it('Measure Twice: "Approach stage Challenge or Work an anchor" allows an anchor at a later stage', () => {
    const r = play(replyStep(reply('Measure Twice, Descend Once'), anchor('lore', 'stealth', 'undertaking')));
    expect(r.ok ? 'ok' : r.error.message).toBe('ok');
  });
  it('A Night-action Reply cannot answer an attempt', () => {
    const r = play(replyStep(reply('A Rest Before Dawn'), at('approach', 'stealth 2')));
    expectRejected(r, 'ILLEGAL_COMMAND', 'replies to a Regroup or Reconnoitre, not to an attempt');
  });

  it('every window sentence uses known vocabulary (unknown wording cannot silently open a window)', () => {
    const unknown: string[] = [];
    for (const c of nightCardDefs()) for (const t of windowTexts(c)) {
      const words = unknownWindowWording(t);
      if (words.length) unknown.push(`${c.rulesName}: "${t}" -> ${words.join(' ')}`);
    }
    expect(unknown).toEqual([]);
    expect(unknownWindowWording('intervention on a stage challenge with a magic clause at level 2')).toEqual(['magic', 'clause', 'at', 'level', '2']);
  });

  it('covers every Night Plan, World power and specialist in the data', () => {
    const covered = new Set([...rows.map((r) => r.name), ...actionRows.map((r) => r.name)]);
    const nightCards = nightCardDefs().map((c) => c.rulesName);
    expect(nightCards.filter((n) => !covered.has(n))).toEqual([]);
  });
});
