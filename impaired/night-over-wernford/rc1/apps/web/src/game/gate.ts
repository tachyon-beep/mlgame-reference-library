/**
 * Control gating. Every command control asks `gate(commandType)` whether it is enabled and,
 * if not, why. Today the answer comes from seat / phase / active-seat rules mirrored from
 * the engine's handlers; the server's `legal` descriptors (`{commandType, enabled, reason?}`)
 * can only narrow that further. Once the engine's `legalCommands` is complete and
 * affordability-aware, flip `LEGAL_IS_AUTHORITATIVE` so an absent descriptor disables the
 * control too.
 */
import type { AnyState, Viewer } from './model.ts';

export interface LegalDescriptor { commandType: string; enabled?: boolean; reason?: string; input?: any; actor?: string }
export interface Gate { enabled: boolean; reason?: string }
export type GateFn = (commandType: string) => Gate;

export const LEGAL_IS_AUTHORITATIVE = false;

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

/** Build the gate for one viewer: fallback rules, narrowed by the server's legal descriptors. */
export function makeGate(state: AnyState, seat: Viewer, legal: LegalDescriptor[] | undefined, connected = true): GateFn {
  return (commandType: string) => {
    if (!connected) return no('Reconnecting… actions are read-only.');
    const fb = fallbackGate(state, seat, commandType);
    if (!fb.enabled) return fb;
    const d = (legal ?? []).find((x) => x.commandType === commandType);
    if (d && d.enabled === false) return no(d.reason ?? 'Not legal right now.');
    if (!d && LEGAL_IS_AUTHORITATIVE) return no('Not available right now.');
    return OK;
  };
}
