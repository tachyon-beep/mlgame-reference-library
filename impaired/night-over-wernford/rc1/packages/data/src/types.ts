export type Family =
  | 'crew' | 'tool' | 'troupePlan' | 'worldPower' | 'worldPlan'
  | 'attachedPermanent' | 'specialist' | 'holding' | 'situation';

export interface CapabilityLevel { capability: string; level: number }

export interface CardDefinition {
  id: string;
  name: string;
  rulesName: string;
  family: Family;
  kind?: string;
  deck?: string | null;
  copies?: number;
  cost?: number | null;
  controller?: 'troupe' | 'world' | 'shared' | null;
  faction?: string | null;
  /** null on the 18 unfactioned definitions that carry the key (e.g. paid-in-advance, trick-cane); when `faction` is set,
   * validateData() requires the matching id (FACTION_NAMES). */
  factionId?: string | null;
  keywords?: string[];
  capabilities?: CapabilityLevel[];
  effort?: number;
  anchor?: CapabilityLevel[] | null;
  creatureType?: string;
  window?: unknown;
  intervention?: string;
  drive?: string;
  bodyText?: string;
  effectText?: string;
  behaviour?: { primitives?: unknown[]; custom?: boolean; [k: string]: unknown };
  grogProfile?: { name: string; options?: CapabilityLevel[]; keywords?: string[]; choiceAt?: string | null };
  hireCost?: number;
  side?: 'troupe' | 'world';
  roles?: string[];
  seed?: boolean;
  tokenCopy?: boolean;
  countsToward?: string;
  [k: string]: unknown;
}

export interface Clause { capability: string; level: number }
export interface RouteDefinition { capabilities: Clause[]; closed: boolean; hard: boolean }
export interface PanelDefinition {
  position: string;
  index: number;
  final: boolean;
  tight: boolean;
  panelEffect: unknown;
  routes: Record<'approach' | 'undertaking' | 'securing', Record<'A' | 'B', RouteDefinition>>;
}

/** Mirrors `situation.schema.json` `$defs.escalationEntry` (additionalProperties: false). */
export interface EscalationEntry {
  position: 'I' | 'II' | 'III' | 'IV' | 'V';
  type: 'musterPoint' | 'grog' | 'specialistToken' | 'powerToken';
  holdingName?: string;
  holdingId?: string;
  faction?: string;
  /** Schema permits null; no shipped entry uses it and validateData() requires a factionId on grog entries. */
  factionId?: string;
  /** Printed name of the specialist/power token (specialistToken / powerToken entries). */
  name?: string;
  specialistId?: string;
  powerId?: string;
  /** Only on a powerToken entry at the Situation's finalPosition (validated); absent elsewhere. */
  atFinalPosition?: true;
}

/** Mirrors `situation.schema.json` `$defs.reward`. */
export interface RewardRef {
  outcome?: 'secured' | 'worldConcluded';
  winner?: 'troupe' | 'world';
  holdingName: string;
  holdingId: string;
}

export interface SituationDefinition {
  id: string;
  name: string;
  purpose: string;
  tier: 'minor' | 'major';
  finalPosition: string;
  holdPosition: string | null;
  holdIncome: boolean;
  tightFrom: string;
  securedAward: number;
  worldAward: number;
  hardRoutes: Record<string, string>;
  positions: PanelDefinition[];
  district: { faction: string; factionId: string; domain: string; detail: string };
  escalation: EscalationEntry[];
  quiet: boolean;
  reward: RewardRef | null;
  /** Convenience copy of `reward` when outcome is `secured` ({holdingId, holdingName}). */
  securedReward: RewardRef | null;
  /** Convenience copy of `reward` when outcome is `worldConcluded` ({holdingId, holdingName}). */
  worldConcludedReward: RewardRef | null;
  holdEffects: unknown[];
  panelEffects: unknown[];
  keywords: string[];
  [k: string]: unknown;
}

export interface Dataset {
  cards: CardDefinition[];
  situations: SituationDefinition[];
  meta: Record<string, unknown>;
}

export interface DataManifest {
  entries: number;
  countableCards: number;
  referenceCards: number;
  byFamily: Record<string, number>;
  decks: Record<string, { names: number; copies: number } & Record<string, number>>;
  powerTokenProfiles: number;
}
