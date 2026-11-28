import type { CardDefinition, SituationDefinition } from '@rc1/data';

export const SPEC_VERSION = 'RC1.0.0' as const;

export type Seat = 'troupe' | 'world';
export type GameStatus = 'setup' | 'playing' | 'ended';
export type PhaseKind = 'setup' | 'dawn' | 'day' | 'dusk' | 'night' | 'aftermath' | 'ended';

export interface GameConfig {
  gameId: string;
  seed: string;
  players: Record<Seat, string>;
  allowSpectators?: boolean;
}

export interface PhaseState {
  kind: PhaseKind;
  stage?: 'start' | 'drift' | 'refill' | 'arrivals' | 'recovery' | 'reset' | 'income' | 'enterDay'
    | 'discard' | 'intel' | 'commit' | 'night' | 'approach' | 'undertaking' | 'securing';
  result?: { winner: 'troupe' | 'world' | 'draw'; reason?: string; troupeScore?: number; worldScore?: number };
  actionsLeft?: Record<Seat, number>;
  passesInRow?: number;
  beatsLeft?: number;
}

export interface Resources {
  supplies: number;
  vis: number;
  intelBySituation: Record<string, number>;
  responses: number;
  dayActions: number;
}

export interface RecordedPoint {
  id: string;
  source: 'securedAward' | 'seals' | 'worldConclusion' | 'hold' | 'concession' | 'overrun' | 'card';
  amount: number;
  awarded: boolean;
  situationId?: string;
  note?: string;
}

export interface PreparedPlan {
  /** Per-copy identity; cardId is the printed definition and is not unique. */
  instanceId?: string;
  cardId: string;
  mode: 'placed' | 'unbound';
  situationId: string | null;
  marker: number;
  prepaid: boolean;
  knownIdentity: boolean;
  /** Situation where a Day Prepare placed this copy; cleared whenever it is moved, unbound or
   * recovered (Preparations at the Ford's continuous-preparation bonus). */
  preparedAt?: string;
}

export interface PlayerState {
  seat: Seat;
  name: string;
  resources: Resources;
  deck: string[];          // definitionIds, order server-private
  hand: string[];          // private
  /**
   * Public: definitionIds of hand cards whose identity is known to both seats — a revealed Plan reclaimed to hand
   * stays face up beside the hand until it leaves (CORE-036, manual ch. 3 "Reclaim a Plan"). Always a sub-multiset
   * of `hand` (reduce trims it after every command).
   */
  revealedHand?: string[];
  discard: string[];       // public
  score: number;
  recordedPoints: RecordedPoint[];
  preparedPlans: PreparedPlan[];
  dailySteerUsed: boolean;
  creatures: PermanentRef[];
}

export type PermanentKind = 'power' | 'specialist' | 'grog' | 'tool' | 'holding' | 'attachedPermanent';

export interface PermanentRef {
  kind: PermanentKind;
  id: string;
  definitionId: string;
  rulesName: string;
  controller: Seat;
  owner: Seat;
  face: 'up' | 'down';
  isToken: boolean;
  assignedTo?: string;
  boundTo?: string;
  strain?: 0 | 1 | 2 | 3;
  broken?: boolean;
  used?: boolean;
  driveFired?: boolean;
  effort?: number;
  carried?: boolean;
  fragile?: boolean;
  attached?: string[];
  /** Attachments held by this host while it is outside a live zone (reserve/home). */
  attachmentsHeld?: PermanentRef[];
  role?: 'temporary' | 'permanent' | 'reward' | 'musterPoint' | 'starting';
  printedEffort?: number;
  capabilities?: { capability: string; level: number }[];
  magic?: number;
  fatigue?: 'new' | 'old' | null;
  relocateCost?: number;
  hireCost?: number;
  upgrades?: { capability: string; level: number }[];
  stunned?: boolean;
  etherealConsumed?: boolean;
  hostId?: string;
  sourceHoldingId?: string;
  [k: string]: unknown;
}

export interface ZoneState {
  powerSlot: PermanentRef | null;
  support: PermanentRef[];
  holding: PermanentRef | null;
}

export interface SealRef { stage: 'approach' | 'undertaking' | 'securing'; route: 'A' | 'B' }

export interface SituationState {
  id: string;
  definitionId: string;
  position: number;
  creationOrder: number;
  tier: 'minor' | 'major';
  seals: SealRef[];
  holdMarker: 'unused' | 'paid';
  fundingMarker?: 'unused' | 'used';
  intel: number;
  zone: ZoneState;
  attached: PermanentRef[];
  live: boolean;
  departedReason?: 'secured' | 'salvaged' | 'worldConcluded' | 'sacrificed';
}

export interface Clause { capability: string; level: number }

export interface AttemptSource {
  kind: 'leader'|'assistant'|'external'|'reply';
  id: string; capability: string; level: number; label: string;
  /** Printed/allocated level before suppression; used to restore a frozen source if a break cancels the effect. */
  baseLevel?: number;
  suppressed?: boolean;
  suppressionReason?: 'suppress' | 'counterMagic';
}

export interface AttemptState {
  id: string;
  kind: 'challenge' | 'anchor';
  situationId: string;
  stage: 'approach' | 'undertaking' | 'securing';
  routeId?: 'A' | 'B';
  anchorTargetId?: string;
  /** World grog anchor: two different capabilities at 1, fixed at declaration. */
  anchorPair?: { a: string; b: string };
  leaderId: string;
  step: '1b' | 2 | '2b' | 3 | 4 | 5 | 6 | 7;
  requirements: Clause[];
  intervention?: {
    sourceKind: string; sourceId: string; definitionId?: string;
    addClauses: Clause[]; raise?: { capability: string; amount: number };
    raiseChoices?: string[];
    addAndReduce?: { add: Clause; reduce: { capability: string; amount: number; min: number } };
    replace?: { newLevel: number; requireLevel1: boolean; newCapabilityAbsent: boolean };
    exchangeLevels?: boolean;
    namedCapability2?: string;
    forcedOptions?: string[]; chosenOption?: string;
    /** Potent rating of a creature source, applied to a forced option's printed +1 requirement increase. */
    potent?: number;
    prevents?: boolean; negates?: boolean; counterMagic?: boolean; cancelled?: boolean; applied?: boolean;
    paid?: Record<string, number>;
    stunTargetId?: string;
    suppress?: { scope: 'person'|'carriedToolOrGrog'; targetId?: string; capability?: string };
    restrictAssistant?: { targetId?: string; capability?: string };
    contain?: { powerId: string; amount: number };
    suppliesAdjust?: { side: Seat; amount: number; cap?: number; loseAll?: boolean };
    forcedEffects?: Record<string, unknown>[];
    namedSituationId?: string;
    namedCapability?: string;
  };
  reply?: { planId: string; cancelled?: boolean; capabilities?: Clause[]; invoked: boolean; mode?: 'contribute'|'cancel'|'satisfy'; satisfiesCapability?: string; reservesExternal?: boolean };
  frozen?: AttemptSource[];
  outcome?: 'clear'|'fail'|'prevented'|'negated';
}

export interface NightState {
  targetSituationId: string;
  party: string[];
  carried: string[];
  beatsRemaining: number;
  stage: 'approach' | 'undertaking' | 'securing';
  stageIndex: number;
  outcome: null | 'secured' | 'salvaged' | 'overrun' | 'withdrawn';
  started: boolean;
  salvaging: boolean;
  handPlanPlayed: boolean;
  /** An earlier stage Challenge in this endeavour ended without clearing a stage (failed,
   * Prevented or Negated); What the Rubble Revealed reads this. */
  unclearedStageChallenge?: boolean;
}

export type AftermathDecision =
  | { kind: 'troupeReward'; rewardDefinitionId: string; holdingIds: string[] }
  | { kind: 'worldRewards'; rewards: string[]; situations: string[] }
  | { kind: 'cap'; candidates: { id: string; amount: number; source: 'conclusion' | 'hold'; situationId: string }[]; cap: number }
  | { kind: 'sacrifice'; count: number; situations: string[] };

export interface AftermathState {
  step: 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8;
  phase: number;
  decision?: AftermathDecision | null;
  declined: boolean;
  targetOutcome: 'secured' | 'salvaged' | 'overrun' | null;
  capturedWorldConcluded: string[];
  provisionalHoldSituationIds: string[];
  pendingTroupeRewards: string[];
  pendingWorldRewards: string[];
  sacrificed: string[];
}

export interface GameEvent {
  type: string;
  payload: Record<string, unknown>;
  visibility: 'public' | { seat: Seat } | 'server';
  seq: number;
}

export interface GameState {
  meta: {
    gameId: string;
    specVersion: typeof SPEC_VERSION;
    seed: string;
    status: GameStatus;
    cycle: number;
  };
  phase: PhaseState;
  activeSeat: Seat | null;
  players: Record<Seat, PlayerState>;
  situations: SituationState[];
  queue: string[];          // situation definitionIds, face-up order (public)
  aside: string[];          // unseen set-aside (server)
  reserve: PermanentRef[];
  resolvedPile: { situationId: string; definitionId: string; reason: string }[];
  covenant: { holdings: PermanentRef[]; grogs: PermanentRef[] };
  equipment: PermanentRef[];
  district: { creationCounter: number };
  night: NightState | null;
  aftermath: AftermathState | null;
  recoveryDue: boolean;
  tokenCounter: number;
  cardPointsUsed: string[];
  pending: {
    setup?: { placementsLeft: number };
    dawn?: { advanced: string[]; entered: string[] };
    attempt?: AttemptState | null;
    nightAction?: { kind: 'reconnoitre'|'regroup'; personId: string; mode?: 'intel'|'reveal'; itemId?: string; reply?: { planId: string; targetId?: string } } | null;
    dusk?: { submitted: Record<Seat, boolean>; discarded?: Record<Seat, string[]>; /** Per seat: `revealedHand` to apply when discards are revealed (revealed copies leave first; owner-only until then). */ revealedAfter?: Partial<Record<Seat, string[]>> };
    aftermath?: null;
    recovery?: { placed: boolean; plans: Record<Seat, { planId: string; situationId: string | null }[] | null>; revealed: boolean } | null;
  };
  log: { seq: number; events: GameEvent[] };
}

export type DayAction =
  | { kind: 'GainSupplies' }
  | { kind: 'DrawCard' }
  | { kind: 'PreparePlan'; cardId: string; situationId: string }
  | { kind: 'ReclaimPlan'; planId: string }
  | { kind: 'PlayDayPlan'; cardId: string; choices?: Record<string, unknown> }
  | { kind: 'DeployCard'; cardId: string; situationId?: string; targetId?: string; /** A World power Deployed from hand may enter face down (manual ch. 9). */ faceDown?: boolean }
  | { kind: 'HireGrog'; holdingId: string; choices?: { capability?: string } }
  | { kind: 'Reconnoitre'; creatureId: string; situationId: string; mode: 'intel' | 'reveal'; itemId?: string }
  | { kind: 'Distil'; creatureId: string }
  | { kind: 'Rest'; creatureId: string }
  | { kind: 'Disperse'; targetId: string; creatureId: string }
  | { kind: 'SteerSituation'; situationId: string }
  | { kind: 'IntroduceSituation'; queueCardId: string }
  | { kind: 'RelocatePiece'; pieceId: string; destinationSituationId: string }
  | { kind: 'ContainPower'; powerId: string }
  | { kind: 'DemobilisePower'; powerId: string }
  | { kind: 'RecruitSpecialist'; situationId: string; profileId: string; faceDown: boolean }
  | { kind: 'SealRoute'; situationId: string; stage: 'approach' | 'undertaking' | 'securing'; route: 'A' | 'B' }
  | { kind: 'SpendIntel'; situationId: string; itemId: string };

export type AftermathChoice =
  | { kind: 'discharge'; powerId: string }
  | { kind: 'endStep1' }
  | { kind: 'troupeReward'; discardHoldingId?: string }
  | { kind: 'worldRewards'; placements: { definitionId: string; situationId: string | null }[] }
  | { kind: 'cap'; pointIds: string[] }
  | { kind: 'sacrifice'; situationIds: string[] };

export type Command =
  | { type: 'StartGame'; seed?: string }
  | { type: 'PlaceOpeningSpecialist'; situationId: string; profileId: string; face: 'up' | 'down' }
  | { type: 'FinishOpeningPlacement' }
  | { type: 'DayAction'; action: DayAction }
  | { type: 'Pass' }
  | { type: 'SpendIntel'; situationId: string; itemId: string }
  | { type: 'ChooseDawnRefill'; queueCardId: string }
  | { type: 'PlaceReservedPermanents'; assignments: { permanentId: string; situationId: string | null }[] }
  | { type: 'RecoveryPlanDestinations'; assignments: { planId: string; situationId: string | null }[] }
  | { type: 'SubmitDiscards'; cardIds: string[] }
  | { type: 'CommitEndeavour'; situationId: string; party: string[]; carried?: string[] }
  | { type: 'DeclineEndeavour' }
  | { type: 'AftermathChoice'; choice: AftermathChoice }
  | { type: 'NightAction'; action:
      | { kind: 'Challenge'; route: 'A' | 'B'; leaderId: string }
      | { kind: 'Reconnoitre'; personId: string; mode: 'intel' | 'reveal'; itemId?: string }
      | { kind: 'Regroup'; personId: string }
      | { kind: 'WorkAnchor'; targetId: string; leaderId: string; grogPair?: { a: string; b: string } }
      | { kind: 'Withdraw'; personId?: string } }
  | { type: 'FinishStep1bIntel' }
  | { type: 'DeclineIntervention' }
  | { type: 'DeclareIntervention'; sourceKind: 'power'|'preparedPlan'|'handPlan'|'specialist'|'worldGrog'|'complicate'; sourceId: string; payment?: 'safe'|'overdrive'; choices?: Record<string, unknown> }
  | { type: 'ResolveForcedChoice'; option: string }
  | { type: 'DeclineReply' }
  | { type: 'InvokeReply'; planId: string; capability?: string; targetId?: string }
  | { type: 'AllocateSources'; /** Omit for a leader who contributes nothing (manual ch. 5). */ leaderCapability?: string; assistantId?: string; assistantCapability?: string; externalId?: string; externalCapability?: string; boost?: 'push' | 'vis'; boostTargetId?: string; clauseAnswerCapability?: string }
  | { type: 'ConcedeOrFail'; choice: 'concede' | 'fail' }
  | { type: 'ConcedeMatch' }
  | { type: 'Ping' };

export interface CommandError {
  code: 'ILLEGAL_COMMAND' | 'WRONG_PHASE' | 'NOT_YOUR_TURN' | 'ILLEGAL_TARGET' | 'UNKNOWN_COMMAND';
  message: string;
  rule?: string;
}

export interface ReduceOk { ok: true; state: GameState; events: GameEvent[] }
export interface ReduceErr { ok: false; error: CommandError; state: GameState; events: [] }
export type ReduceResult = ReduceOk | ReduceErr;

export interface LegalCommandDescriptor {
  commandType: string;
  phase: PhaseKind;
  actor: Seat | null;
  enabled: boolean;
  /** Human-readable reason a listed command is disabled (also mirrored as `disabledReason`). */
  reason?: string;
  disabledReason?: string;
  rule?: string;
  input?: Record<string, unknown>;
}

export interface EngineContext {
  data: import('@rc1/data').CardDatabase;
}

export interface SetupResult {
  state: GameState;
  events: GameEvent[];
  definitions: { situations: SituationDefinition[]; cards: CardDefinition[] };
}
