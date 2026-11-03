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
  stage?: 'drift' | 'refill' | 'arrivals' | 'recovery' | 'reset' | 'income' | 'enterDay'
    | 'discard' | 'intel' | 'commit';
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
  cardId: string;
  mode: 'placed' | 'unbound';
  situationId: string | null;
  marker: number;
  prepaid: boolean;
  knownIdentity: boolean;
}

export interface PlayerState {
  seat: Seat;
  name: string;
  resources: Resources;
  deck: string[];          // definitionIds, order server-private
  hand: string[];          // private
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
  intel: number;
  zone: ZoneState;
  attached: PermanentRef[];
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
  covenant: { holdings: PermanentRef[]; waitingGrogIds: string[] };
  equipment: PermanentRef[];
  pending: {
    setup?: { placementsLeft: number };
    attempt?: null;
    aftermath?: null;
    recovery?: null;
  };
  log: { seq: number; events: GameEvent[] };
  rngCursor?: number;
}

export type Command =
  | { type: 'StartGame'; seed?: string }
  | { type: 'PlaceOpeningSpecialist'; situationId: string; profileId: string; face: 'up' | 'down' }
  | { type: 'FinishOpeningPlacement' }
  | { type: 'Pass' }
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
