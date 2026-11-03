/**
 * Closed vocabularies the data gate enforces (see validate.ts). Adding a value here is a deliberate act:
 * `packages/engine/test/card-coverage.test.ts` requires every primitive type listed here to be known to the engine.
 */

/** Every `behaviour.primitives[].type` the dataset may use (effect-DSL vocabulary). */
export const PRIMITIVE_TYPES: readonly string[] = [
  'adjustSupplies', 'anchor', 'attachPassive', 'barredTools', 'cancelIntervention', 'capabilityChoice', 'containStrain',
  'contribute', 'counterMagic', 'createHolding', 'creatureProfile', 'discardCards', 'drawCards', 'drive', 'enhanceHolding',
  'forcedChoice', 'gainHolding', 'gainPoint', 'grog', 'holdingProfile', 'modifyRequirement', 'movePower', 'movePreparedPlan',
  'musterPoint', 'negateAttempt', 'panelEffect', 'powerIntervention', 'powerToken', 'preventAttempt', 'priceModifier',
  'recruitPriceModifier', 'removeFatigue', 'restoreEffort', 'restrictRole', 'reveal', 'rewardHolding', 'satisfyClause',
  'situationDefinition', 'specialistIntervention', 'specialistToken', 'stun', 'suppressContribution', 'toolProfile',
];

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
