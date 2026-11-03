/**
 * Structural validation of untrusted commands (L-07). `reduce` is the authority boundary: a command that arrives
 * over the wire may be any JSON value, so every field a handler dereferences is shape-checked here first and a
 * malformed command is refused with ILLEGAL_COMMAND instead of throwing inside a handler.
 *
 * Only shape is checked (types, required fields, enum members). Extra keys are tolerated; rule legality stays in
 * the handlers.
 */

type FieldSpec =
  | 'string' | 'string?'
  | 'boolean' | 'boolean?'
  | 'stringArray' | 'stringArray?'
  | 'nullableString'
  | 'choices?'
  | { enum: readonly string[]; optional?: boolean }
  | { arrayOf: Record<string, FieldSpec> }
  | { object: Record<string, FieldSpec>; optional?: boolean };

type Shape = Record<string, FieldSpec>;

const isObject = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v);
const isStringArray = (v: unknown): v is string[] => Array.isArray(v) && v.every((x) => typeof x === 'string');

/** Free-form card choices: JSON primitives or arrays of strings (what the effect resolvers read). */
function validChoiceValue(v: unknown): boolean {
  return v === undefined || v === null || typeof v === 'string' || typeof v === 'boolean'
    || (typeof v === 'number' && Number.isFinite(v)) || isStringArray(v);
}

function checkField(path: string, value: unknown, spec: FieldSpec): string | null {
  if (typeof spec === 'string') {
    const optional = spec.endsWith('?');
    if (optional && value === undefined) return null;
    switch (spec) {
      case 'string': case 'string?': return typeof value === 'string' ? null : `${path} must be a string`;
      case 'boolean': case 'boolean?': return typeof value === 'boolean' ? null : `${path} must be a boolean`;
      case 'stringArray': case 'stringArray?': return isStringArray(value) ? null : `${path} must be an array of strings`;
      case 'nullableString': return value === null || typeof value === 'string' ? null : `${path} must be a string or null`;
      case 'choices?': {
        if (value === null) return null;
        if (!isObject(value)) return `${path} must be an object`;
        for (const [k, v] of Object.entries(value)) if (!validChoiceValue(v)) return `${path}.${k} has an unsupported value`;
        return null;
      }
    }
  }
  if ('enum' in spec) {
    if (spec.optional && value === undefined) return null;
    return typeof value === 'string' && spec.enum.includes(value) ? null : `${path} must be one of ${spec.enum.join('|')}`;
  }
  if ('arrayOf' in spec) {
    if (!Array.isArray(value)) return `${path} must be an array`;
    for (let i = 0; i < value.length; i++) {
      const err = checkShape(`${path}[${i}]`, value[i], spec.arrayOf);
      if (err) return err;
    }
    return null;
  }
  if (spec.optional && value === undefined) return null;
  return checkShape(path, value, spec.object);
}

function checkShape(path: string, value: unknown, shape: Shape): string | null {
  if (!isObject(value)) return `${path} must be an object`;
  for (const [key, spec] of Object.entries(shape)) {
    const err = checkField(`${path}.${key}`, value[key], spec);
    if (err) return err;
  }
  return null;
}

const ROUTE = { enum: ['A', 'B'] } as const;
const RECON_MODE = { enum: ['intel', 'reveal'] } as const;

const DAY_ACTIONS: Record<string, Shape> = {
  GainSupplies: {},
  DrawCard: {},
  PreparePlan: { cardId: 'string', situationId: 'string' },
  ReclaimPlan: { planId: 'string' },
  PlayDayPlan: { cardId: 'string', choices: 'choices?' },
  DeployCard: { cardId: 'string', situationId: 'string?', targetId: 'string?', faceDown: 'boolean?' },
  HireGrog: { holdingId: 'string', choices: 'choices?' },
  Reconnoitre: { creatureId: 'string', situationId: 'string', mode: RECON_MODE, itemId: 'string?' },
  Distil: { creatureId: 'string' },
  Rest: { creatureId: 'string' },
  Disperse: { targetId: 'string', creatureId: 'string' },
  SteerSituation: { situationId: 'string' },
  IntroduceSituation: { queueCardId: 'string' },
  RelocatePiece: { pieceId: 'string', destinationSituationId: 'string' },
  ContainPower: { powerId: 'string' },
  DemobilisePower: { powerId: 'string' },
  RecruitSpecialist: { situationId: 'string', profileId: 'string', faceDown: 'boolean' },
  SealRoute: { situationId: 'string', stage: { enum: ['approach', 'undertaking', 'securing'] }, route: ROUTE },
  SpendIntel: { situationId: 'string', itemId: 'string' },
};

const NIGHT_ACTIONS: Record<string, Shape> = {
  Challenge: { route: ROUTE, leaderId: 'string' },
  Reconnoitre: { personId: 'string', mode: RECON_MODE, itemId: 'string?' },
  Regroup: { personId: 'string' },
  WorkAnchor: { targetId: 'string', leaderId: 'string', grogPair: { object: { a: 'string', b: 'string' }, optional: true } },
  Withdraw: { personId: 'string?' },
};

const AFTERMATH_CHOICES: Record<string, Shape> = {
  discharge: { powerId: 'string' },
  endStep1: {},
  troupeReward: { discardHoldingId: 'string?' },
  worldRewards: { placements: { arrayOf: { definitionId: 'string', situationId: 'nullableString' } } },
  cap: { pointIds: 'stringArray' },
  sacrifice: { situationIds: 'stringArray' },
};

const COMMANDS: Record<string, Shape> = {
  StartGame: { seed: 'string?' },
  PlaceOpeningSpecialist: { situationId: 'string', profileId: 'string', face: { enum: ['up', 'down'] } },
  FinishOpeningPlacement: {},
  DayAction: {},
  Pass: {},
  SpendIntel: { situationId: 'string', itemId: 'string' },
  ChooseDawnRefill: { queueCardId: 'string' },
  PlaceReservedPermanents: { assignments: { arrayOf: { permanentId: 'string', situationId: 'nullableString' } } },
  RecoveryPlanDestinations: { assignments: { arrayOf: { planId: 'string', situationId: 'nullableString' } } },
  SubmitDiscards: { cardIds: 'stringArray' },
  CommitEndeavour: { situationId: 'string', party: 'stringArray', carried: 'stringArray?' },
  DeclineEndeavour: {},
  AftermathChoice: {},
  NightAction: {},
  FinishStep1bIntel: {},
  DeclineIntervention: {},
  DeclareIntervention: {
    sourceKind: { enum: ['power', 'preparedPlan', 'handPlan', 'specialist', 'worldGrog', 'complicate'] },
    sourceId: 'string',
    payment: { enum: ['safe', 'overdrive'], optional: true },
    choices: 'choices?',
  },
  ResolveForcedChoice: { option: 'string' },
  DeclineReply: {},
  InvokeReply: { planId: 'string', capability: 'string?', targetId: 'string?' },
  AllocateSources: {
    leaderCapability: 'string?', assistantId: 'string?', assistantCapability: 'string?', externalId: 'string?',
    externalCapability: 'string?', boost: { enum: ['push', 'vis'], optional: true }, boostTargetId: 'string?',
    clauseAnswerCapability: 'string?',
  },
  ConcedeOrFail: { choice: { enum: ['concede', 'fail'] } },
  ConcedeMatch: {},
  Ping: {},
};

/** Nested discriminated unions: field name holding the tagged object, and the per-kind shapes. */
const NESTED: Record<string, { field: string; kinds: Record<string, Shape> }> = {
  DayAction: { field: 'action', kinds: DAY_ACTIONS },
  NightAction: { field: 'action', kinds: NIGHT_ACTIONS },
  AftermathChoice: { field: 'choice', kinds: AFTERMATH_CHOICES },
};

export type CommandShapeError = { code: 'UNKNOWN_COMMAND' | 'ILLEGAL_COMMAND'; message: string };

/** Returns null for a well-formed command, else the refusal to send back. Never throws. */
export function validateCommandShape(command: unknown): CommandShapeError | null {
  if (!isObject(command)) return { code: 'ILLEGAL_COMMAND', message: 'Malformed command: expected an object.' };
  const type = command.type;
  if (typeof type !== 'string') return { code: 'ILLEGAL_COMMAND', message: 'Malformed command: type must be a string.' };
  if (!Object.prototype.hasOwnProperty.call(COMMANDS, type)) return { code: 'UNKNOWN_COMMAND', message: 'Unknown command.' };
  const err = checkShape('command', command, COMMANDS[type]!);
  if (err) return { code: 'ILLEGAL_COMMAND', message: `Malformed command: ${err}.` };
  const nested = NESTED[type];
  if (nested) {
    const inner = command[nested.field];
    const path = `command.${nested.field}`;
    if (!isObject(inner)) return { code: 'ILLEGAL_COMMAND', message: `Malformed command: ${path} must be an object.` };
    const kind = inner.kind;
    if (typeof kind !== 'string' || !Object.prototype.hasOwnProperty.call(nested.kinds, kind)) {
      return { code: 'ILLEGAL_COMMAND', message: `Malformed command: ${path}.kind must be one of ${Object.keys(nested.kinds).join('|')}.` };
    }
    const innerErr = checkShape(path, inner, nested.kinds[kind]!);
    if (innerErr) return { code: 'ILLEGAL_COMMAND', message: `Malformed command: ${innerErr}.` };
  }
  return null;
}
