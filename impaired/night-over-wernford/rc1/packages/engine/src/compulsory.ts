import type { EngineContext, GameEvent, GameState, PermanentRef } from './types.ts';

/** Canonical Drive-event kinds (CRE-061). */
export type CompulsoryEvent =
  | 'troupeCast' | 'committedForce' | 'committedLore' | 'committedInfluence' | 'committedLockwork'
  | 'committedStealth' | 'committedMagic' | 'reconnoitre' | 'worldPlanInvoked' | 'troupeReveal'
  | 'carriedToolOrGrog' | 'paidIntervention';

export function driveTriggerFor(driveText: string | undefined): CompulsoryEvent | null {
  const t = (driveText ?? '').toLowerCase();
  if (!t) return null;
  if (t.includes('cast')) return 'troupeCast';
  if (t.includes('force contribution') || t.includes('committed force')) return 'committedForce';
  if (t.includes('lore contribution') || t.includes('committed lore')) return 'committedLore';
  if (t.includes('influence contribution') || t.includes('committed influence')) return 'committedInfluence';
  if (t.includes('lockwork contribution') || t.includes('committed lockwork')) return 'committedLockwork';
  if (t.includes('stealth contribution') || t.includes('committed stealth')) return 'committedStealth';
  if (t.includes('magic contribution') || t.includes('committed magic')) return 'committedMagic';
  if (t.includes('reconnoitre')) return 'reconnoitre';
  if (t.includes('world plan')) return 'worldPlanInvoked';
  if (t.includes('tool or grog')) return 'carriedToolOrGrog';
  if (t.includes('troupe reveal')) return 'troupeReveal';
  return null;
}

function emit(state: GameState, events: GameEvent[], type: string, payload: Record<string, unknown>): void {
  events.push({ type, payload: structuredClone(payload), visibility: 'public', seq: state.log.seq + events.length });
}

function powerAtSituation(state: GameState, situationId: string): PermanentRef | undefined {
  return state.situations.find((s) => s.id === situationId)?.zone.powerSlot ?? undefined;
}

/** Break algorithm CRE-071 (ordinary, with retreat). */
export function breakPower(ctx: EngineContext, state: GameState, power: PermanentRef, events: GameEvent[], opts: { cleanAnchor?: boolean } = {}): void {
  const sit = state.situations.find((s) => s.zone.powerSlot?.id === power.id);
  power.strain = 3;
  power.broken = true;
  if (power.face === 'down') { power.face = 'up'; emit(state, events, 'PowerRevealed', { permanentId: power.id }); }
  emit(state, events, 'PowerBroke', { powerId: power.id, definitionId: power.definitionId, cleanAnchor: Boolean(opts.cleanAnchor) });
  emit(state, events, 'StrainChanged', { powerId: power.id, strain: 3 });
  if (sit) {
    // The broken power's own ongoing obstruction ends; a pending/running intervention is cancelled.
    const attempt = state.pending.attempt;
    if (attempt?.intervention && attempt.intervention.sourceId === power.id && !attempt.intervention.cancelled) {
      attempt.intervention.cancelled = true;
      emit(state, events, 'InterventionCancelled', { sourceId: power.id, reason: 'break' });
    }
    if (!opts.cleanAnchor && sit.position > 1) {
      const from = sit.position; sit.position -= 1;
      emit(state, events, 'SituationMovedByBreak', { situationId: sit.id, from, to: sit.position });
      emit(state, events, 'PanelChanged', { situationId: sit.id, position: sit.position });
    }
  }
  emit(state, events, 'BreakResolved', { powerId: power.id, situationId: sit?.id, cancelledEffects: true });
}

/**
 * Resolve every compulsory Drive matching an event, in creation order, until stable.
 * Never opens windows or grants extra actions (NIGHT-070 / CRE-062).
 */
export function runCompulsoryChain(ctx: EngineContext, state: GameState, events: GameEvent[], situationId: string, event: CompulsoryEvent): void {
  let guard = 0;
  while (guard++ < 8) {
    const power = powerAtSituation(state, situationId);
    if (!power || power.kind !== 'power') return;
    if (power.broken || (power.strain ?? 0) >= 3) return;
    if (power.driveFired) return;
    const card = ctx.data.findCard((c) => c.id === power.definitionId);
    const trigger = driveTriggerFor(String(card?.drive ?? ''));
    if (!trigger || trigger !== event) return;
    power.driveFired = true;
    if (power.face === 'down') { power.face = 'up'; emit(state, events, 'PowerRevealed', { permanentId: power.id }); }
    const before = power.strain ?? 0;
    power.strain = Math.min(3, before + 1) as 0 | 1 | 2 | 3;
    emit(state, events, 'DriveFired', { powerId: power.id, situationId, event, strainBefore: before, strainAfter: power.strain });
    emit(state, events, 'StrainChanged', { powerId: power.id, strain: power.strain });
    if (power.strain >= 3) {
      breakPower(ctx, state, power, events);
      // A break may reveal/record additional matching compulsory events; the drive is now spent,
      // so continue the loop (no second fire from the same event).
    }
    return;
  }
}

/** Convenience for tests and callers: run the chain for each committed capability in order. */
export function runCommittedContributionChain(ctx: EngineContext, state: GameState, events: GameEvent[], situationId: string, capabilities: string[]): void {
  for (const cap of capabilities) {
    const event = (`committed${cap.charAt(0).toUpperCase()}${cap.slice(1)}`) as CompulsoryEvent;
    runCompulsoryChain(ctx, state, events, situationId, event);
  }
}
