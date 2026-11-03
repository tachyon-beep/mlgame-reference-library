import { createHash } from 'node:crypto';
import type { GameState, GameEvent, Seat } from './types.ts';

function redactPermanent(ref: any, viewer: Seat | 'observer'): any {
  if (!ref) return ref;
  const copy = { ...ref };
  if (copy.face === 'down' && viewer !== copy.controller) {
    copy.definitionId = 'hidden';
    copy.rulesName = 'Hidden';
  }
  return copy;
}

/** Project state for a viewer (seat or observer). Server/private fields are removed. */
export function project(state: GameState, viewer: Seat | 'observer'): any {
  const copy: any = structuredClone(state);
  copy.meta.seed = undefined;
  copy.aside = [];
  if (copy.pending.recovery) {
    const rec = copy.pending.recovery;
    for (const seat of ['troupe', 'world'] as Seat[]) {
      if (viewer !== seat && !rec.revealed && Array.isArray(rec.plans[seat])) {
        rec.plans[seat] = rec.plans[seat]!.map((plan: any) => ({ ...plan, planId: 'hidden' }));
      }
    }
  }
  copy.reserve = (copy.reserve ?? []).map((ref: any) => redactPermanent(ref, viewer));
  for (const seat of ['troupe', 'world'] as Seat[]) {
    const p: any = copy.players[seat];
    p.deck = [];
    p.handCount = state.players[seat].hand.length;
    p.deckCount = state.players[seat].deck.length;
    if (viewer !== seat) p.hand = [];
    p.preparedPlans = p.preparedPlans.map((plan: any) => viewer === seat || plan.knownIdentity
      ? plan
      : { ...plan, cardId: 'hidden' });
    p.creatures = p.creatures.map((ref: any) => redactPermanent(ref, viewer));
  }
  copy.situations = copy.situations.map((s: any) => ({
    ...s,
    zone: {
      ...s.zone,
      powerSlot: redactPermanent(s.zone.powerSlot, viewer),
      support: s.zone.support.map((r: any) => redactPermanent(r, viewer)),
      holding: s.zone.holding,
    },
    attached: s.attached.map((r: any) => redactPermanent(r, viewer)),
  }));
  copy.log.events = copy.log.events
    .filter((e: GameEvent) => e.visibility === 'public' || (typeof e.visibility === 'object' && e.visibility.seat === viewer))
    .map((e: GameEvent) => {
      if (e.type === 'GameStarted' && e.payload && typeof e.payload === 'object') {
        const payload = { ...(e.payload as any) };
        delete payload.seed;
        return { ...e, payload };
      }
      return e;
    });
  return copy;
}

function stable(value: unknown): string {
  if (value === null || typeof value !== 'object') return JSON.stringify(value);
  if (Array.isArray(value)) return `[${value.map(stable).join(',')}]`;
  return `{${Object.keys(value as object).sort().map((k) => `${JSON.stringify(k)}:${stable((value as any)[k])}`).join(',')}}`;
}

export function replayHash(state: GameState): string {
  return createHash('sha256').update(stable(state)).digest('hex');
}

export { stable };
