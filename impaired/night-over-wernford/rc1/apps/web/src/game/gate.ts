/**
 * Control gating. Every command control asks `gate(commandType, optionKey?)` whether it is
 * enabled and, if not, why. The server's `legal` descriptors (engine `legalCommands`, built by
 * dry-running candidate payloads through `reduce`) are authoritative: a control is enabled only
 * when its descriptor is, a disabled descriptor's `reason` is shown, and grouped descriptors'
 * `input.options` narrow individual cards / sources / Plans by key, and enumerated descriptors'
 * `input.payloads` / `input.rejected` (keyed by `input.dims`) narrow the chosen parameters — a
 * creature, Situation, stage/route, destination, profile, leader or capability — so a control is
 * never enabled for a value the engine would reject. The seat / phase rules in
 * `fallbackGate` apply only when no descriptors arrived (e.g. an older server).
 */
import type { AnyState, Viewer } from './model.ts';

export interface LegalDescriptor { commandType: string; enabled?: boolean; reason?: string; input?: any; actor?: string }
export interface Gate { enabled: boolean; reason?: string }
/** The parameters a control would send (command fields without `type`/`kind`); `''` means "not chosen yet". */
export type Params = Record<string, unknown>;
export type GateFn = (commandType: string, optionKey?: string, params?: Params) => Gate;

export const LEGAL_IS_AUTHORITATIVE = true;

const OK: Gate = { enabled: true };
const no = (reason: string): Gate => ({ enabled: false, reason });

const TROUPE_DAY = new Set(['Reconnoitre', 'Distil', 'Rest', 'Disperse']);
const WORLD_DAY = new Set(['SteerSituation', 'IntroduceSituation', 'RelocatePiece', 'ContainPower', 'DemobilisePower', 'RecruitSpecialist', 'SealRoute']);

/** Seat / phase / active-seat gating mirrored from the engine's command handlers. */
export function fallbackGate(state: AnyState, seat: Viewer, commandType: string): Gate {
  if (seat === 'observer') return no('Observers cannot act.');
  if (!state) return no('The game has not started.');
  const phase = state.phase?.kind;
  const stage = state.phase?.stage;
  const attempt = state.pending?.attempt;
  const nightAction = state.pending?.nightAction;
  const isTroupe = seat === 'troupe';
  const isWorld = seat === 'world';
  const [type, sub] = commandType.split(':');
  if (state.meta?.status === 'ended' || phase === 'ended') return no('The game has ended.');

  switch (type) {
    case 'PlaceOpeningSpecialist':
    case 'FinishOpeningPlacement':
      if (phase !== 'setup') return no('Only during setup.');
      if (!isWorld) return no('The World places opening specialists.');
      if (type === 'PlaceOpeningSpecialist' && (state.pending?.setup?.placementsLeft ?? 0) <= 0) return no('No opening placements remain.');
      return OK;
    case 'ChooseDawnRefill':
      if (phase !== 'dawn' || stage !== 'refill') return no('No refill window is open.');
      return isWorld ? OK : no('The World chooses refills.');
    case 'PlaceReservedPermanents':
      if (phase !== 'dawn' || stage !== 'recovery' || !state.pending?.recovery) return no('No recovery window is open.');
      if (!isWorld) return no('The World places reserved permanents.');
      return state.pending.recovery.placed ? no('Reserved permanents were already placed.') : OK;
    case 'RecoveryPlanDestinations': {
      const rec = state.pending?.recovery;
      if (phase !== 'dawn' || stage !== 'recovery' || !rec) return no('No recovery window is open.');
      if (!rec.placed) return no('The World must place reserved permanents first.');
      return rec.plans?.[seat] === null ? OK : no('Destinations already submitted.');
    }
    case 'Pass':
    case 'DayAction': {
      if (phase !== 'day') return no('Only during the Day.');
      if (state.activeSeat !== seat) return no('Not your turn.');
      if (type === 'Pass') return OK;
      if ((state.phase.actionsLeft?.[seat] ?? 0) <= 0) return no('No Day actions remain; you must pass.');
      if (sub && TROUPE_DAY.has(sub) && !isTroupe) return no('A Troupe action.');
      if (sub && WORLD_DAY.has(sub) && !isWorld) return no('A World action.');
      if (sub === 'SteerSituation' && state.players.world.dailySteerUsed) return no('Already Steered this Day.');
      return OK;
    }
    case 'SpendIntel': {
      if (!isTroupe) return no('Only the Troupe spends Intel.');
      const open = (phase === 'day' && state.activeSeat === 'troupe')
        || (phase === 'dusk' && stage === 'intel')
        || (phase === 'night' && attempt?.step === '1b' && state.activeSeat === 'troupe');
      return open ? OK : no('No Intel window is open.');
    }
    case 'SubmitDiscards':
      if (phase !== 'dusk' || stage !== 'discard') return no('Not the discard step.');
      return state.pending?.dusk?.submitted?.[seat] ? no('Discards already submitted.') : OK;
    case 'CommitEndeavour':
    case 'DeclineEndeavour':
      if (phase !== 'dusk') return no('Commit happens at Dusk.');
      if (!isTroupe) return no('The Troupe commits the endeavour.');
      return stage === 'discard' ? no('Complete the discard step first.') : OK;
    case 'NightAction':
      if (phase !== 'night' || attempt || nightAction) return no('No Night action can be declared now.');
      if (!isTroupe) return no('The Troupe declares Night actions.');
      return state.activeSeat === 'troupe' ? OK : no('Not your turn.');
    case 'InvokeReply':
    case 'DeclineReply':
      if (!isTroupe) return no('The Troupe holds the Reply window.');
      if (phase === 'night' && nightAction && !attempt) return OK;
      return attempt?.step === 3 ? OK : no('No Reply window is open.');
    case 'FinishStep1bIntel':
      if (attempt?.step !== '1b') return no('Not at step 1b.');
      return isTroupe ? OK : no('The Troupe closes its Intel window.');
    case 'DeclineIntervention':
    case 'DeclareIntervention':
      if (attempt?.step !== 2) return no('Not at the intervention step.');
      if (!isWorld) return no('The World holds the intervention window.');
      if (type === 'DeclareIntervention' && (state.players.world.resources?.responses ?? 0) < 1) return no('No response available.');
      return OK;
    case 'ResolveForcedChoice':
      if (attempt?.step !== '2b') return no('No forced choice is open.');
      return isTroupe ? OK : no('The Troupe chooses the forced effect.');
    case 'AllocateSources':
      if (attempt?.step !== 5) return no('No allocation window.');
      return isTroupe ? OK : no('The Troupe allocates sources.');
    case 'ConcedeOrFail':
      if (attempt?.step !== 7) return no('Not at step 7.');
      return isTroupe ? OK : no('The Troupe concedes or fails.');
    case 'AftermathChoice': {
      if (phase !== 'aftermath' || !state.aftermath) return no('Not the Aftermath.');
      if (sub === 'discharge' || sub === 'endStep1') {
        if (state.aftermath.step !== 1) return no('Not Aftermath step 1.');
        if (!isWorld) return no('The World discharges responses.');
        if (sub === 'discharge') {
          const r = state.players.world.resources ?? {};
          if ((r.responses ?? 0) < 1 || (r.supplies ?? 0) < 1) return no('Needs 1 response and 1 Supply.');
        }
        return OK;
      }
      const decision = state.aftermath.decision;
      if (!decision) return no('No Aftermath decision is open.');
      if (sub && decision.kind !== sub) return no('A different decision is open.');
      const owner = decision.kind === 'troupeReward' ? 'troupe' : 'world';
      return seat === owner ? OK : no(`The ${owner === 'troupe' ? 'Troupe' : 'World'} makes this decision.`);
    }
    case 'ConcedeMatch':
      return state.meta?.status === 'playing' ? OK : no('The match is not in progress.');
    default:
      return OK;
  }
}

/** True when the server sent descriptors for this seat (an acting seat always gets at least ConcedeMatch). */
export function hasLegal(legal: LegalDescriptor[] | undefined): legal is LegalDescriptor[] {
  return Array.isArray(legal) && legal.length > 0;
}

export function findLegal(legal: LegalDescriptor[] | undefined, commandType: string): LegalDescriptor | undefined {
  return (legal ?? []).find((x) => x.commandType === commandType);
}

/** A descriptor's viewer-safe `input` hints (choices, counts, examples), or undefined. */
export function legalInput(legal: LegalDescriptor[] | undefined, commandType: string): any {
  return findLegal(legal, commandType)?.input;
}

/** Keys of a grouped descriptor's accepted options (`input.options[].key`), or undefined when not grouped. */
export function legalOptionKeys(legal: LegalDescriptor[] | undefined, commandType: string): Set<string> | undefined {
  const options = findLegal(legal, commandType)?.input?.options;
  return Array.isArray(options) ? new Set(options.map((o: any) => String(o.key))) : undefined;
}

/** Example payload the engine accepted for one option key (or the descriptor's first example). */
export function legalExample(legal: LegalDescriptor[] | undefined, commandType: string, optionKey?: string): any {
  const input = findLegal(legal, commandType)?.input;
  if (optionKey === undefined) return input?.example;
  return (input?.options ?? []).find((o: any) => String(o.key) === optionKey)?.example;
}

const sameValue = (a: unknown, b: unknown) => JSON.stringify(a ?? null) === JSON.stringify(b ?? null);

/** A listed payload agrees with the chosen parameters on every enumerated key the caller has chosen. */
export function payloadMatches(payload: Params, params: Params, dims: string[]): boolean {
  return dims.every((k) => !(k in params) || params[k] === '' || sameValue(payload[k], params[k]));
}

function enumerated(legal: LegalDescriptor[] | undefined, commandType: string): { dims: string[]; payloads: Params[]; rejected: { payload: Params; reason: string }[]; complete: boolean } | undefined {
  const input = findLegal(legal, commandType)?.input;
  if (!input || !Array.isArray(input.dims) || !Array.isArray(input.payloads)) return undefined;
  return { dims: input.dims, payloads: input.payloads, rejected: Array.isArray(input.rejected) ? input.rejected : [], complete: input.payloadsComplete !== false };
}

/**
 * The legal values of one parameter given the others already chosen, from the engine's enumerated
 * payloads; undefined when the descriptor is not enumerated (callers then offer every value).
 */
export function legalValues(legal: LegalDescriptor[] | undefined, commandType: string, key: string, params: Params = {}): Set<string> | undefined {
  const e = enumerated(legal, commandType);
  if (!e || !e.complete) return undefined;
  const others = Object.fromEntries(Object.entries(params).filter(([k]) => k !== key));
  return new Set(e.payloads.filter((p) => payloadMatches(p, others, e.dims)).map((p) => p[key]).filter((v) => v !== undefined).map(String));
}

/** Gate a specific parameter choice: the engine's own rejection reason when no accepted payload matches. */
export function paramGate(legal: LegalDescriptor[] | undefined, commandType: string, params: Params): Gate {
  const e = enumerated(legal, commandType);
  if (!e) return OK;
  if (e.payloads.some((p) => payloadMatches(p, params, e.dims))) return OK;
  // A complete enumeration settles it. An incomplete one (probe budget hit) may lack the accepted
  // payload, so a listed rejection is trusted only when every enumerated parameter is chosen.
  const fullyChosen = e.dims.every((k) => k in params && params[k] !== '');
  const rejection = (e.complete || fullyChosen) ? e.rejected.find((r) => payloadMatches(r.payload, params, e.dims)) : undefined;
  if (rejection) return no(rejection.reason);
  return e.complete ? no('That choice is not legal right now.') : OK;
}

/** The descriptor key of a client command (mirrors the engine's `commandTypeKey`). */
export function commandKey(command: any): string {
  if (command?.type === 'DayAction') return `DayAction:${command.action?.kind}`;
  if (command?.type === 'NightAction') return `NightAction:${command.action?.kind}`;
  if (command?.type === 'AftermathChoice') return `AftermathChoice:${command.choice?.kind}`;
  return String(command?.type);
}

/** A command's parameters without its `type`/`kind` wrapper (the shape of `input.payloads`). */
export function commandParams(command: any): Params {
  const inner = command?.type === 'DayAction' || command?.type === 'NightAction' ? command.action : command?.type === 'AftermathChoice' ? command.choice : command;
  const { type: _t, kind: _k, ...rest } = inner ?? {};
  return rest;
}

/**
 * May a set-aside command be offered for retry (DEC-GAME-10)? Only if the refreshed descriptors still
 * accept it: its type is enabled and, where the engine enumerates parameters, they match an accepted
 * payload. (Whether the player still *wants* it is their call — the retry is never automatic.)
 */
export function retryGate(legal: LegalDescriptor[] | undefined, command: any): Gate {
  if (!command) return no('Nothing to retry.');
  if (!hasLegal(legal)) return OK;
  const d = findLegal(legal, commandKey(command));
  if (!d) return no('That action is not available any more.');
  if (d.enabled === false) return no(d.reason ?? 'That action is not legal any more.');
  const params = commandParams(command);
  const e = d.input && Array.isArray(d.input.dims) ? d.input.dims as string[] : null;
  return e ? paramGate(legal, d.commandType, Object.fromEntries(e.map((k) => [k, params[k]]))) : OK;
}

/** Build the gate for one viewer: the server's legal descriptors, or the seat rules when none arrived. */
export function makeGate(state: AnyState, seat: Viewer, legal: LegalDescriptor[] | undefined, connected = true, busy = false): GateFn {
  return (commandType: string, optionKey?: string, params?: Params) => {
    if (!connected) return no('Reconnecting… actions are read-only.');
    // One command in flight per seat: no control fires again until the server answers.
    if (busy) return no('Waiting for the server to confirm your last command…');
    if (seat === 'observer') return no('Observers cannot act.');
    if (LEGAL_IS_AUTHORITATIVE && hasLegal(legal)) {
      const d = findLegal(legal, commandType);
      if (!d) return no('Not available right now.');
      if (d.enabled === false) return no(d.reason ?? (d as any).disabledReason ?? 'Not legal right now.');
      if (optionKey !== undefined) {
        const keys = legalOptionKeys(legal, commandType);
        // Options are exhaustive per group; still, never disable a key on an enumeration the budget cut short.
        if (keys && !keys.has(optionKey) && d.input?.payloadsComplete !== false) return no('That choice is not legal right now.');
      }
      if (params) return paramGate(legal, commandType, params);
      return OK;
    }
    const fb = fallbackGate(state, seat, commandType);
    if (!fb.enabled) return fb;
    const d = findLegal(legal, commandType);
    if (d && d.enabled === false) return no(d.reason ?? 'Not legal right now.');
    return OK;
  };
}
