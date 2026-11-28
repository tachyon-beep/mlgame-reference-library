import { PRIMITIVE_TYPE_LIST } from './primitives.ts';

/**
 * Closed vocabularies the data gate enforces (see validate.ts). Adding a value here is a deliberate act:
 * `packages/engine/test/card-coverage.test.ts` requires every primitive type listed here to be known to the engine.
 */

/**
 * Every `behaviour.primitives[].type` the dataset may use (effect-DSL vocabulary). Derived from the payload table in
 * primitives.ts, which also defines each type's closed payload.
 */
export const PRIMITIVE_TYPES: readonly string[] = PRIMITIVE_TYPE_LIST;

/** RC1.0 card keyword vocabulary (mirrors systems/data/tools/validate.py). */
export const CARD_KEYWORDS: readonly string[] = [
  'Magus', 'Ethereal', 'Crime', 'Potent 2', 'Cheap 1', 'Cheap (its own intervention) 1', 'Unique', 'Arcane',
];

/** The eight district faction ids. */
export const FACTION_IDS: readonly string[] = [
  'lords-writ', 'river', 'common-opinion', 'unquiet-dead', 'new-mills', 'fae-queens-hunt', 'failing-market', 'commission',
];

export const CAPABILITIES: readonly string[] = ['lockwork', 'stealth', 'influence', 'force', 'lore', 'magic'];

/**
 * Family/kind coupling: for each `family:kind` pair, the deck, countsToward and controller it implies, and whether
 * it is a shuffled-deck card (deck cards may print 1-3 copies; every other card has exactly 1).
 * `controller: 'side'` means the controller must equal the card's `side`.
 */
export const FAMILY_CONTRACTS: Readonly<Record<string, { deck: string | null; countsToward: string; controller: string; deckCard: boolean }>> = {
  'crew:startingCrew': { deck: null, countsToward: 'startingCrewCard', controller: 'troupe', deckCard: false },
  'tool:tool': { deck: 'troupe', countsToward: 'troupeDeckCopy', controller: 'troupe', deckCard: true },
  'troupePlan:plan': { deck: 'troupe', countsToward: 'troupeDeckCopy', controller: 'troupe', deckCard: true },
  'worldPower:seedPower': { deck: 'seed', countsToward: 'seedPowerCard', controller: 'world', deckCard: false },
  'worldPower:deckPower': { deck: 'world', countsToward: 'worldDeckCopy', controller: 'world', deckCard: true },
  'worldPower:tokenOnlyPower': { deck: 'reference', countsToward: 'referenceCard', controller: 'world', deckCard: false },
  'worldPlan:plan': { deck: 'world', countsToward: 'worldDeckCopy', controller: 'world', deckCard: true },
  'attachedPermanent:permanent': { deck: 'world', countsToward: 'worldDeckCopy', controller: 'world', deckCard: true },
  'specialist:specialistToken': { deck: 'reference', countsToward: 'referenceCard', controller: 'world', deckCard: false },
  'holding:holdingToken': { deck: 'reference', countsToward: 'referenceCard', controller: 'side', deckCard: false },
  'situation:situation': { deck: 'situations', countsToward: 'situationCard', controller: 'shared', deckCard: false },
};

/** Printed district faction name -> factionId (one-to-one; cards, Situation districts and grog escalation entries must agree). */
export const FACTION_NAMES: Readonly<Record<string, string>> = {
  "The Lord's Writ": 'lords-writ',
  'The River': 'river',
  'Common Opinion': 'common-opinion',
  'The Unquiet Dead': 'unquiet-dead',
  'The New Mills': 'new-mills',
  "The Fae Queen's Hunt": 'fae-queens-hunt',
  'The Failing Market': 'failing-market',
  'The Commission': 'commission',
};
