import { describe, expect, it } from 'vitest';
import { describeEvent, describeEventParts, human } from './describe.ts';
import type { CardData } from './model.ts';

/** Every event type the engine emits (grep of emit()/events.make()/literal events in packages/engine/src). */
const ENGINE_EVENT_TYPES = ['AftermathDecisionOpened','AftermathStarted','AftermathStepCompleted','AnchorSucceeded','ArrivalCreated','ArrivalResolved','ArrivalSuppressed','AsideSet','AttachmentDiscarded','AttachmentFollowedHost','AttachmentRecovered','AttemptClosed','AttemptDeclared','AttemptFailed','AttemptNegated','AttemptPrevented','BeatSpent','BreakResolved','CaptureRecorded','CardDiscarded','CardDrawn','CardsDiscarded','CarriedGrogDestroyed','CastRecorded','ClausesConceded','CommitmentDeclared','ConcedeOrFailOpened','ContainmentDischarged','ContributionRestored','ContributionsSuppressed','ContributionSuppressed','CreatureRemoved','CycleClosed','DawnResolved','DawnStarted','DayActionTaken','DayEnded','DayPlanPlayed','DeckEmpty','DriveFired','DuskIntelOpened','DuskStarted','EffortRestored','EffortSpent','EndeavourEnded','EndeavourWithdrawn','EtherealPieceConsumed','EtherealPieceRemoved','FatigueGained','FatigueRemoved','ForcedChoiceOpened','ForcedChoiceResolved','GameEnded','GameStarted','GatehousePlaced','GrogCreated','GrogRevealed','HoldingDestroyed','HoldingDiscarded','HoldingEnhanced','HoldingGained','HoldPaid','HoldRecorded','IntelGained','IntelSpent','InterventionApplied','InterventionCancelled','InterventionCancelledApplied','InterventionDeclined','InterventionInvoked','InterventionWindowOpened','ItemRevealed','MarkersReset','MatchConceded','NightActionOpened','NightDeclined','NightEnded','NightSkipped','NightStarted','OpeningPlacementFinished','PanelChanged','Passed','PermanentAttached','PermanentMovedToReserve','PermanentRevealed','PhaseChanged','PieceDispersed','PieceRelocated','PlanDestinationsRevealed','PlanInvoked','PlanPrepared','PlanReclaimed','PlanReplaced','PointRecorded','PointsAwarded','PowerBroke','PowerContained','PowerCopyReplaced','PowerDemobilised','PowerDeployed','PowerRelocated','PowerRevealed','PowerSummoned','QueueCreated','ReconnoitrePerformed','RecoveryCompleted','RecoveryDestinationSubmitted','RecoveryDue','RecoveryPlanWindowOpened','RecoveryWindowOpened','RefillChosen','RefillOffered','RegroupPerformed','ReplyDeclined','ReplyInvoked','ReplyResolved','ReplyWindowOpened','RequirementsRead','ReservedPermanentPlaced','ReservedPermanentsPlaced','ResourcesSet','ResponsesGranted','ResponseSpent','RewardHoldingGained','RewardLost','SealPlaced','SeedPowerPlaced','SituationDeparted','SituationDrifted','SituationEntered','SituationIncomeCapped','SituationIntroduced','SituationMovedByBreak','SituationMovedByEffect','SituationsDealt','SituationsSacrificed','SituationSteered','SourcesAllocated','SourcesAllocationOpened','SpecialistPlaced','SpecialistRecruited','SpecialistRevealed','StageCleared','SteerUsed','StrainChanged','StunApplied','StunCleared','SuppliesGained','SuppliesSpent','TokenCeased','ToolDeployed','TurnStarted','VisGained','VisSpent'];

const data: CardData = {
  cards: [],
  situations: [],
  byId: {
    'muster-point': { id: 'muster-point', rulesName: 'Muster Point' },
    'blue-cap': { id: 'blue-cap', rulesName: 'Blue Cap' },
    'old-mill': { id: 'old-mill', name: 'The Old Mill' },
  },
};
const state = {
  situations: [{ id: 's1', definitionId: 'old-mill', position: 2, zone: { powerSlot: null, support: [], holding: null }, attached: [], seals: [] }],
  players: { troupe: { creatures: [{ id: 'c1', rulesName: 'Brother Aldo', face: 'up' }] }, world: { creatures: [] } },
};
const ctx = { data, state };

/** Realistic payloads (keys from the emitting sites); types not listed get an empty payload. */
const SAMPLE: Record<string, any> = {
  ArrivalCreated: { situationId: 's1', type: 'musterPoint', definitionId: 'muster-point', tokenId: 't1' },
  ArrivalResolved: { situationId: 's1', position: 2, kind: 'grog', profile: 'lockwork', instanceId: 'g1' },
  ArrivalSuppressed: { situationId: 's1', reason: 'duplicatePower', kind: 'power' },
  SuppliesGained: { seat: 'world', amount: 2 },
  SuppliesSpent: { seat: 'troupe', amount: 1 },
  CardDiscarded: { seat: 'troupe', definitionId: 'blue-cap' },
  CardsDiscarded: { seat: 'world', count: 2 },
  PlanPrepared: { seat: 'troupe', marker: 1, situationId: 's1' },
  PlanReclaimed: { seat: 'troupe', marker: 1 },
  DayPlanPlayed: { seat: 'troupe', cardId: 'blue-cap' },
  DayActionTaken: { seat: 'troupe', kind: 'GainSupplies' },
  SituationSteered: { situationId: 's1', from: 3, to: 2 },
  SituationDrifted: { situationId: 's1', from: 1, to: 2 },
  SituationMovedByBreak: { situationId: 's1', from: 1, to: 2 },
  SituationMovedByEffect: { situationId: 's1', from: 1, to: 2 },
  SituationEntered: { situationId: 's1', position: 1 },
  SealPlaced: { situationId: 's1', stage: 'approach', route: 'B' },
  IntelGained: { situationId: 's1', intel: 1 },
  IntelSpent: { situationId: 's1', remaining: 0 },
  EffortSpent: { creatureId: 'c1', amount: 1 },
  EffortRestored: { creatureId: 'c1', effort: 2 },
  VisGained: { amount: 1 }, VisSpent: { amount: 1 },
  BeatSpent: { beatsRemaining: 3 },
  AttemptDeclared: { kind: 'challenge', stage: 'approach', routeId: 'A', leaderId: 'c1' },
  ReconnoitrePerformed: { personId: 'c1', mode: 'intel' },
  RegroupPerformed: { personId: 'c1', effort: 2 },
  ForcedChoiceResolved: { option: 'loseSupplies' },
  RequirementsRead: { unmet: [{ capability: 'lockwork', level: 2 }] },
  AttemptClosed: { outcome: 'cleanSuccess' },
  AttemptFailed: { reason: 'unmetClauses' },
  StageCleared: { stage: 'undertaking' },
  NightEnded: { outcome: 'secured' }, EndeavourEnded: { outcome: 'withdrawn' },
  StrainChanged: { powerId: 'p1', strain: 2 },
  PowerContained: { powerId: 'p1', strainBefore: 2, strainAfter: 1 },
  ContainmentDischarged: { powerId: 'p1', strainBefore: 2, strainAfter: 1 },
  PointsAwarded: { seat: 'troupe', gained: 2, score: 5 },
  DawnStarted: { cycle: 2 }, CycleClosed: { cycle: 1 }, DayEnded: { cycle: 1 }, DawnResolved: { cycle: 2, firstDawn: false },
  GameEnded: { winner: 'troupe', troupeScore: 7, worldScore: 4 },
  MatchConceded: { seat: 'world' },
  AftermathDecisionOpened: { kind: 'troupeReward' },
  AftermathStepCompleted: { step: 2 },
  PhaseChanged: { phase: 'day', cycle: 1, activeSeat: 'world' },
  TurnStarted: { seat: 'troupe' }, Passed: { seat: 'world' }, CardDrawn: { seat: 'world' },
  HoldingEnhanced: { seat: 'troupe', holdingId: 'h1', capability: 'lockwork', level: 2 },
  ResponseSpent: { seat: 'world', remaining: 2 },
  ResponsesGranted: { seat: 'world', count: 3 },
  PointRecorded: { seat: 'troupe', source: 'securedAward', amount: 2, situationId: 's1' },
  DriveFired: { powerId: 'p1', situationId: 's1', event: 'nightStart', strainBefore: 1, strainAfter: 2 },
  SituationIncomeCapped: { offered: 6, selected: 4, cap: 4 },
  NightActionOpened: { beatsRemaining: 2 },
  CaptureRecorded: { targetOutcome: 'secured', worldConcluded: false },
  ResourcesSet: { troupeSupplies: 5, troupeVis: 2, worldSupplies: 5 },
  QueueCreated: { queue: ['a', 'b', 'c'], asideCount: 2 },
  AsideSet: { asideCount: 2 },
  ContributionSuppressed: { sourceId: 'c1', capability: 'lockwork', source: 'suppression' },
  ContributionRestored: { sourceId: 'c1', capability: 'lockwork' },
  SpecialistRevealed: { permanentId: 'x', definitionId: 'blue-cap', reason: 'leftPlay' },
};

const CAMEL = /\b[a-z]+[A-Z][a-zA-Z]*\b/;

describe('describeEvent', () => {
  it.each(ENGINE_EVENT_TYPES)('%s reads as a plain sentence', (type) => {
    const { title, sentence } = describeEventParts({ type, payload: SAMPLE[type] ?? {} }, ctx);
    expect(title).not.toMatch(CAMEL);
    expect(sentence.length).toBeGreaterThan(0);
    expect(sentence).not.toMatch(CAMEL);
    expect(sentence).not.toMatch(/undefined|\[object|NaN/);
  });

  it('describes an arrival in plain words', () => {
    expect(describeEvent({ type: 'ArrivalCreated', payload: SAMPLE.ArrivalCreated }, ctx)).toBe('Arrival — Muster Point (holding) arrives at The Old Mill.');
    expect(describeEvent({ type: 'ArrivalCreated', payload: { situationId: 's1', type: 'specialist', definitionId: 'hidden' } }, ctx)).toBe('Arrival — A face-down specialist arrives at The Old Mill.');
  });

  it('keeps the sentences other tests rely on', () => {
    expect(describeEvent({ type: 'SuppliesGained', payload: { seat: 'world', amount: 2 } }, ctx)).toBe('Supplies Gained — World gained 2 Supplies.');
    expect(describeEvent({ type: 'SpecialistPlaced', payload: { situationId: 's1', face: 'down' } }, ctx)).toBe('Specialist Placed — A face-down specialist at The Old Mill.');
  });

  it('humanises unknown events and never prints ids', () => {
    expect(describeEvent({ type: 'SomethingNewHappened', payload: { situationId: 's1', fooId: 'x9', mode: 'quietWatch', count: 2 } }, ctx))
      .toBe('Something New Happened — mode quiet watch, count 2');
    expect(describeEvent({ type: 'BareEvent', payload: {} }, ctx)).toBe('Bare Event');
    expect(human('musterPoint')).toBe('muster point');
  });

  it('explains that a full-covenant holding gain was declined', () => {
    expect(describeEvent({ type: 'HoldingGainDeclined', payload: { seat: 'troupe', definitionId: 'blue-cap' } }, ctx))
      .toContain('Troupe kept its current holdings;');
  });
});
