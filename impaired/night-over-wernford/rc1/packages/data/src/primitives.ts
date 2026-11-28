/**
 * Effect-primitive payload table (DAT-N1, CODE-REVIEW-2): the single source of truth for every
 * `behaviour.primitives[]` entry in cards.json. Each primitive `type` has a CLOSED payload definition
 * (required keys, value types, no unknown keys), written as a JSON-Schema fragment.
 *
 * - `validateData()` (validate.ts) compiles these fragments directly and reports per-card payload errors.
 * - `systems/data/schema/card.schema.json` `$defs.effect` is GENERATED from this table
 *   (`npm run schema:primitives`; `-- --check` verifies). `packages/data/test/primitives.test.ts` asserts the
 *   committed schema equals `effectSchema()`, so the python validator (which reads the schema) enforces the same
 *   payload contract.
 *
 * The shapes are derived from what the engine reads (`packages/engine/src/effects.ts` executeDayPlan,
 * `challenge.ts` parseEffect/toolCapabilities/Reply checks, `legal.ts` Day-plan choices) plus the descriptive
 * flags the extractor emits. Required keys are (a) keys an engine reader dereferences to compute state (amounts,
 * counts, capabilities, contribution clauses, operations, compared targets) and (b) the printed prose identity of
 * descriptive types the engine never reads (window/effect/event/timing text, position/name on Situation-only
 * entries). Keys the engine ignores or hard-codes (e.g. restoreEffort.amount, a raise's `max`) are optional; every
 * key is still closed and typed. Value ranges follow what the engine/legal.ts can act on (e.g. reveal.count 1-2).
 *
 * Fragments may reference card.schema.json `$defs` (`#/$defs/capability`, `#/$defs/clause`,
 * `#/$defs/keyword`) — they are resolved against the card schema in both validators.
 */

type Schema = Record<string, unknown>;

const str: Schema = { type: 'string' };
const text: Schema = { type: 'string', minLength: 1 };
const bool: Schema = { type: 'boolean' };
const int = (minimum?: number, maximum?: number): Schema => ({ type: 'integer', ...(minimum !== undefined ? { minimum } : {}), ...(maximum !== undefined ? { maximum } : {}) });
const level: Schema = int(1, 3);
const strings: Schema = { type: 'array', items: str };
const enumOf = (...values: unknown[]): Schema => ({ enum: values });
const ref = (name: string): Schema => ({ $ref: `#/$defs/${name}` });
/** Non-empty clause list (`{capability, level}` items). */
const clauses: Schema = { type: 'array', minItems: 1, items: ref('clause') };
const capability = ref('capability');
/** A capability name or a printed choice such as `choiceStealthOrMagic` (engine: challenge.ts choiceCaps). */
const capabilityOrChoice: Schema = { type: 'string', pattern: '^(?:lockwork|stealth|influence|force|lore|magic|choice(?:Lockwork|Stealth|Influence|Force|Lore|Magic)(?:Or(?:Lockwork|Stealth|Influence|Force|Lore|Magic))+)$' };
const roman = enumOf('I', 'II', 'III', 'IV', 'V');
const side = enumOf('troupe', 'world');
const closed = (properties: Record<string, Schema>, required: string[] = [], extra: Schema = {}): Schema => ({
  type: 'object', additionalProperties: false, required, properties, ...extra,
});

export interface PrimitivePayload {
  /** Payload keys that must be present (besides `type`). */
  required: string[];
  /** Every allowed payload key and its value schema. Keys not listed here fail validation. */
  properties: Record<string, Schema>;
  /** Extra JSON-Schema constraints on the whole primitive (e.g. `anyOf` required alternatives). */
  extra?: Schema;
}

const forcedEffect = closed({
  op: enumOf('adjustSupplies', 'modifyRequirement', 'advanceSituation'),
  type: enumOf('adjustSupplies', 'modifyRequirement', 'advanceSituation'),
  side, amount: int(), cap: int(0), clause: capability, raise: int(1), reduce: int(1),
  operation: enumOf('raise', 'reduce'), capability, max: { oneOf: [int(1, 3), { const: 'finalPosition' }] }, min: int(0, 3),
  resolveArrivals: bool,
}, [], { anyOf: [{ required: ['op'] }, { required: ['type'] }] });

export const PRIMITIVE_PAYLOADS: Readonly<Record<string, PrimitivePayload>> = {
  adjustSupplies: {
    required: ['side', 'amount'],
    properties: {
      side, amount: int(-12, 12), cap: int(0, 12), loseAllIfFewer: bool, isLossNotCost: bool, noDebt: bool,
      cancellationPrevents: bool, notCastOrInvocation: bool, atStep4IfSurvives: bool, exceptionNoRequirementChange: bool,
    },
  },
  anchor: { required: ['clauses'], properties: { clauses } },
  attachPassive: {
    required: ['effect'],
    properties: { effect: text, excludes: strings, appliesTo: text, responseAndOncePerNightStillRequired: bool, grantKeyword: ref('keyword'), to: text },
  },
  barredTools: {
    required: ['stage'],
    properties: { stage: enumOf('approach', 'undertaking', 'securing'), scope: text, carriedGrogsCountAsTools: bool, notSuppressionNotIntervention: bool, replyPlansRemainLegal: bool },
  },
  cancelIntervention: { required: [], properties: { paidCostsRemain: bool, castsRemain: bool } },
  capabilityChoice: { required: ['level', 'at'], properties: { level, at: { const: 'hire' }, note: str } },
  containStrain: {
    required: ['amount'],
    properties: { amount: int(1, 3), min: int(0), atStep4IfSurvives: bool, notFromReserve: bool, cancellationPrevents: bool, keepsUsedAndDriveMarkers: bool, exceptionRemoteNightContainment: bool },
  },
  contribute: {
    required: [],
    properties: {
      externalSlot: enumOf('used', 'reserved'), required: clauses, options: { ...clauses, minItems: 2 }, chooseAt: enumOf('finalAllocation'),
      castOnInvocation: bool, castEvenWhenSupplyingLore: bool, restriction: text, requires: text,
    },
    // The engine reads the offered clauses from `required` and/or `options` (challenge.ts Reply contribution).
    extra: { anyOf: [{ required: ['required'] }, { required: ['options', 'chooseAt'] }] },
  },
  counterMagic: { required: ['timing'], properties: { timing: text, castOnInvocationEvenIfCancelled: bool } },
  createHolding: {
    required: ['mode', 'destination'],
    properties: {
      mode: { const: 'create' }, destination: enumOf('covenant', 'liveZoneEmptyHoldingSlot'), holdingName: text,
      choice: { type: 'array', minItems: 1, items: text }, createsGrog: bool, countsAgainstFourHoldingLimit: bool, permanent: bool,
      createsGrogOrSpecialist: bool, cannotReplaceHolding: bool, cannotEnterReserveDirectly: bool,
    },
    // effects.ts: a printed name or a printed choice list names the holding created.
    extra: { anyOf: [{ required: ['holdingName'] }, { required: ['choice'] }] },
  },
  creatureProfile: { required: ['capabilities', 'effort'], properties: { capabilities: clauses, effort: int(1, 2), keyword: ref('keyword'), note: str } },
  discardCards: { required: ['count', 'from'], properties: { count: int(1), from: enumOf('hand'), mandatoryIfAble: bool } },
  drawCards: { required: ['count'], properties: { count: int(1), upToRemainingDeck: bool } },
  drive: { required: ['event'], properties: { event: text } },
  enhanceHolding: {
    required: ['mode', 'options'],
    properties: {
      mode: { const: 'enhance' }, holdingName: text, target: text, scope: text, excludes: strings,
      options: {
        type: 'array', minItems: 1,
        items: {
          type: 'object', additionalProperties: false, required: ['op', 'capability'],
          properties: {
            op: enumOf('raise', 'addAlternative'), capability: capabilityOrChoice, from: { type: 'array', minItems: 1, items: level },
            by: int(1, 2), max: level, level, ifProfileLacks: capability, note: str,
          },
          allOf: [
            { if: { properties: { op: { const: 'raise' } } }, then: { required: ['from', 'by', 'max'] } },
            { if: { properties: { op: { const: 'addAlternative' } } }, then: { required: ['level'] } },
          ],
        },
      },
    },
    extra: { anyOf: [{ required: ['holdingName'] }, { required: ['target'] }] },
  },
  forcedChoice: {
    required: ['chooser', 'timing', 'options'],
    properties: {
      chooser: side, timing: text, potentAffects: text, appliedAtStep4IfSurvives: bool,
      options: {
        type: 'array', minItems: 2,
        items: {
          oneOf: [
            closed({ name: text, effects: { type: 'array', minItems: 1, items: forcedEffect } }, ['name', 'effects']),
            forcedEffect,
          ],
        },
      },
    },
  },
  gainHolding: { required: ['choice'], properties: { choice: { type: 'array', minItems: 1, items: text }, countsAgainstFourHoldingLimit: bool, createsGrog: bool } },
  gainPoint: { required: ['side', 'amount'], properties: { side, amount: int(1), oncePerGame: bool, trigger: text, outsideSituationIncomeCap: bool } },
  grog: { required: ['position', 'faction'], properties: { position: roman, faction: text } },
  holdingProfile: {
    required: ['grogProfile', 'hire'],
    properties: {
      // Mirrors the card's top-level grogProfile (validate.ts cross-checks the two agree); keywords/choiceAt may be omitted here.
      grogProfile: closed({
        name: text, keywords: { type: 'array', items: ref('keyword') }, options: clauses, interventionRestriction: text,
        capabilityChoice: closed({ level, at: { const: 'hire' } }, ['level', 'at']),
      }, ['name']),
      hire: text,
    },
  },
  modifyRequirement: {
    required: ['operation'],
    properties: {
      operation: enumOf('add', 'raise', 'addAndReduce', 'replace', 'exchangeLevels'),
      capability: capabilityOrChoice, level, amount: int(1, 2), max: level, potent: int(2, 3),
      printedLevel: level, effectiveLevel: level, printedAmount: int(1, 2), effectiveAmount: int(1, 3), newLevel: level,
      add: ref('clause'),
      reduce: closed({ capability, amount: int(1, 2), min: int(0, 3) }, ['capability', 'amount', 'min']),
      upgradeIf: closed({ preparedSameSituationContinuously: bool, level }, ['level']),
      keywordAlternate: closed({ requiresKeyword: text, add: clauses }, ['requiresKeyword', 'add']),
      moduleAlternate: closed({ module: text, absentFromRelease: bool, requiresKeyword: text, add: clauses }, ['module', 'requiresKeyword', 'add']),
      potentAffects: text,
      notCounterMagic: bool, castOnInvocation: bool, cannotAddCapability: bool, doesNotChangePrintedAnchor: bool,
      withinClauseAndLevelLimits: bool, mustChangeRequirement: bool, recoveryOrUnbindClearsBonus: bool, cannotAdd: bool,
      replaceLevel1Clause: bool, withAbsentCapability: bool, potentDoesNotAffect: bool, rereadPerAppendix: bool,
      cannotAffectAnchors: bool, twoNamedCapabilities: bool, noCapabilityAddRemove: bool,
    },
    // challenge.ts parseEffect: each operation reads its own operands.
    extra: {
      allOf: [
        { if: { properties: { operation: { const: 'add' } } }, then: { required: ['capability'] } },
        { if: { properties: { operation: { const: 'addAndReduce' } } }, then: { required: ['add', 'reduce'] } },
        { if: { properties: { operation: { const: 'replace' } } }, then: { required: ['newLevel'] } },
      ],
    },
  },
  movePower: { required: [], properties: { keep: strings, noDriveReplay: bool, occupiedDestinationIllegal: bool, cannotTakeFromReserve: bool, grantExtraActionOrResponse: bool } },
  movePreparedPlan: {
    required: [],
    properties: { faceDown: bool, identityStaysKnown: bool, keepsPrepaidStatus: bool, countsPreparedLimit: bool, clearsSameSituationPreparationBenefit: bool, noRefundNoCastNoInvocation: bool },
  },
  musterPoint: { required: ['position', 'holdingName'], properties: { position: roman, holdingName: text } },
  negateAttempt: { required: [], properties: { after: text, before: text, committedCostsRemain: bool } },
  panelEffect: {
    required: ['position'],
    properties: {
      position: roman, text, effectName: text, scope: enumOf('global', 'local'), timing: text, barred: enumOf('tools'), sameAs: roman,
      oncePerSituation: bool, grantsKeyword: text, removesKeyword: text,
      gainSupplies: closed({ amount: int(1), replaces: int(0) }, ['amount', 'replaces']),
      drawAction: closed({ amount: int(1), replaces: int(0) }, ['amount', 'replaces']),
      dayActionPriceModifier: closed({ cheap: int(1), costly: int(1) }, [], { minProperties: 1 }),
      planPriceModifier: closed({ cheap: int(1), costly: int(1) }, [], { minProperties: 1 }),
    },
    extra: { anyOf: [{ required: ['text'] }, { required: ['sameAs'] }] },
  },
  powerIntervention: { required: ['window', 'intervention'], properties: { window: text, intervention: text } },
  powerToken: { required: ['position', 'name'], properties: { position: roman, name: text } },
  preventAttempt: { required: [], properties: { releaseLeaderEffort: bool, noAllocationNoCastNoConcession: bool } },
  priceModifier: { required: ['payment', 'cheap'], properties: { payment: text, cheap: int(1) } },
  recruitPriceModifier: { required: ['cheap'], properties: { cheap: int(1), condition: text } },
  // challenge.ts reads requiresFatigued only; target is descriptive (closed to the one printed value).
  removeFatigue: { required: [], properties: { target: enumOf('regroupTarget'), requiresFatigued: bool } },
  restoreEffort: {
    // challenge.ts compares target to 'secondCommittedCreature' (Reply check); the amount/caps are hard-coded by name.
    required: [],
    properties: { amount: int(1, 2), capWhenUnfatigued: int(0, 2), capWhenFatigued: int(0, 2), neverReduce: bool, trigger: text, target: enumOf('secondCommittedCreature') },
  },
  restrictRole: {
    required: ['role'],
    properties: {
      role: enumOf('assistant'), target: text, targetMustHaveMatchingCapability: bool, capability: text,
      leaderAndExternalUnaffected: bool, exceptionRequirementModifier: bool,
    },
  },
  reveal: {
    required: ['target', 'count'],
    properties: {
      target: enumOf('preparedPlan', 'faceDownCreatureOrPreparedPlan'), count: int(1, 2), situations: int(1), requiresPlanRemainsFaceDown: bool,
      onActionNotResolved: text, noCast: bool, ordered: bool, resolveConsequencesBetween: bool, ifSecondLeftPlay: text,
    },
  },
  rewardHolding: { required: ['outcome', 'winner', 'holdingName'], properties: { outcome: enumOf('secured', 'worldConcluded'), winner: side, holdingName: text } },
  satisfyClause: {
    // challenge.ts keys on the type only.
    required: [],
    properties: { choice: text, chosenAt: text, appliedAt: text, externalSlot: enumOf('used', 'reserved'), retargetable: bool },
  },
  situationDefinition: {
    required: ['tier', 'finalPosition', 'holdPosition', 'tightFrom', 'securedAward', 'worldAward', 'hardRoutes'],
    properties: {
      tier: enumOf('minor', 'major'), finalPosition: enumOf('III', 'IV', 'V'), holdPosition: enumOf('II', 'III', 'IV', null),
      tightFrom: enumOf('II', 'III'), securedAward: int(0, 3), worldAward: int(0, 3),
      hardRoutes: closed({ approach: enumOf('A', 'B'), undertaking: enumOf('A', 'B'), securing: enumOf('A', 'B') }, ['approach', 'undertaking', 'securing']),
    },
  },
  specialistIntervention: { required: ['window', 'effect'], properties: { window: text, effect: text } },
  specialistToken: { required: ['position', 'name'], properties: { position: roman, name: text } },
  stun: { required: ['timing'], properties: { timing: text, cancellationPrevents: bool } },
  suppressContribution: {
    required: ['target'],
    properties: {
      target: enumOf('person', 'source'), capability, requiresRouteCapability: bool, scope: enumOf('toolOrGrog', 'carriedToolOrGrog'),
      fixedOnActivation: bool, needNotBeLeaderOrAllocated: bool, breakingSeparatePowerDoesNotCancel: bool, fixedOnInvocation: bool,
      toolMustBeUnused: bool, cannotTargetPlanOrUncarriedTool: bool,
    },
  },
  toolProfile: {
    // challenge.ts toolCapabilities reads `contribution`; an empty list would make the tool inert (N4).
    required: ['contribution', 'dayPassive'],
    properties: {
      contribution: clauses,
      dayPassive: {
        oneOf: [
          { type: 'null' },
          closed({ type: { const: 'dayActionPriceModifier' }, action: enumOf('deployTool'), cheap: int(1), costs: text }, ['type', 'action', 'cheap']),
        ],
      },
      note: str,
    },
  },
};

/** Every primitive type the dataset may use, sorted (the effect-DSL vocabulary). */
export const PRIMITIVE_TYPE_LIST: readonly string[] = Object.keys(PRIMITIVE_PAYLOADS).sort();

/** The closed JSON Schema of one primitive type (references resolve against card.schema.json `$defs`). */
export function primitiveSchema(type: string): Schema {
  const p = PRIMITIVE_PAYLOADS[type];
  if (!p) throw new Error(`unknown primitive type ${type}`);
  return {
    type: 'object',
    additionalProperties: false,
    required: ['type', ...p.required],
    properties: { type: { const: type }, ...p.properties },
    ...(p.extra ?? {}),
  };
}

/**
 * The generated `card.schema.json` `$defs.effect`: a `type` vocabulary plus one closed payload definition per type,
 * dispatched with if/then on `type` (nested `$defs` keep the generated block self-contained).
 */
export function effectSchema(): Schema {
  const defs: Record<string, Schema> = {};
  for (const t of PRIMITIVE_TYPE_LIST) defs[t] = primitiveSchema(t);
  return {
    $comment: 'GENERATED from packages/data/src/primitives.ts (npm run schema:primitives). Do not edit by hand.',
    type: 'object',
    required: ['type'],
    properties: { type: { enum: [...PRIMITIVE_TYPE_LIST] } },
    allOf: PRIMITIVE_TYPE_LIST.map((t) => ({
      if: { properties: { type: { const: t } }, required: ['type'] },
      then: { $ref: `#/$defs/effect/$defs/${t}` },
    })),
    $defs: defs,
  };
}
