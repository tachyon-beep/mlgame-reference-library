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
  controller?: 'troupe' | 'world' | null;
  faction?: string | null;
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

export interface EscalationEntry {
  position: string;
  type: 'grog' | 'specialist' | 'power' | 'musterPoint' | 'holding' | 'specialistToken' | 'powerToken';
  faction?: string;
  factionId?: string;
  holdingId?: string;
  holdingName?: string;
  specialistName?: string;
  specialistId?: string;
  powerName?: string;
  powerId?: string;
  [k: string]: unknown;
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
  reward: unknown;
  securedReward: string | null;
  worldConcludedReward: string | null;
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
