import { createHash } from 'node:crypto';
import type { GameState, GameEvent, Seat } from './types.ts';

function hiddenPieceIds(state: GameState, viewer: Seat | 'observer'): Set<string> {
  const ids = new Set<string>();
  const add = (ref: any) => { if (ref && ref.face === 'down' && ref.controller !== viewer) ids.add(String(ref.id)); };
  for (const s of state.situations) {
    add(s.zone.powerSlot);
    for (const r of s.zone.support) add(r);
    for (const a of s.attached) add(a);
  }
  for (const r of state.reserve) add(r);
  for (const seat of ['troupe', 'world'] as Seat[]) for (const c of state.players[seat].creatures) add(c);
  return ids;
}

function sanitizeEventValue(value: any, hidden: Set<string>): any {
  if (Array.isArray(value)) return value.map((v) => sanitizeEventValue(v, hidden));
  if (!value || typeof value !== 'object') return value;
  const out: any = { ...value };
  const idKeys = ['permanentId', 'pieceId', 'powerId', 'tokenId', 'itemId', 'targetId', 'attachmentId'];
  const hiddenLinked = idKeys.some((k) => typeof out[k] === 'string' && hidden.has(out[k]));
  if (hiddenLinked) {
    if ('definitionId' in out) out.definitionId = 'hidden';
    if ('rulesName' in out) out.rulesName = 'Hidden';
  }
  for (const [k, v] of Object.entries(out)) if (v && typeof v === 'object') out[k] = sanitizeEventValue(v, hidden);
  return out;
}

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
      // Destinations are chosen secretly (manual ch. 10 recovery step 2): the opponent
      // learns only that this seat has submitted (non-null), not which Plans go where.
      if (viewer !== seat && !rec.revealed && Array.isArray(rec.plans[seat])) rec.plans[seat] = [];
    }
  }
  // Dusk discards are chosen face down and revealed together (manual, Dusk step 1):
  // until both seats have submitted, the opponent sees only how many were chosen.
  const dusk = copy.pending.dusk;
  if (dusk?.discarded && !(dusk.submitted?.troupe && dusk.submitted?.world)) {
    for (const seat of ['troupe', 'world'] as Seat[]) {
      if (viewer !== seat && Array.isArray(dusk.discarded[seat])) dusk.discarded[seat] = dusk.discarded[seat].map(() => 'hidden');
      if (viewer !== seat && dusk.revealedAfter?.[seat]) delete dusk.revealedAfter[seat];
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
  const hidden = hiddenPieceIds(state, viewer);
  copy.log.events = copy.log.events
    .filter((e: GameEvent) => e.visibility === 'public' || (typeof e.visibility === 'object' && e.visibility.seat === viewer))
    .map((e: GameEvent) => ({ ...e, payload: sanitizeEventValue(e.payload, hidden) }))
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

/** Values JSON drops from an object (and writes as `null` inside an array). */
const absent = (v: unknown) => v === undefined || typeof v === 'function' || typeof v === 'symbol';

/**
 * Canonical serialisation with sorted keys and JSON semantics: an `undefined`-valued key is
 * omitted exactly as `JSON.stringify` omits it, so a live state and its persisted JSON round-trip
 * serialise identically (E2-06, DEC-ENGINE-30). For a JSON-clean value the output is unchanged
 * from earlier builds, so hashes stored by the server stay valid.
 */
function stable(value: unknown): string {
  if (absent(value)) return 'null';
  if (value === null || typeof value !== 'object') return JSON.stringify(value);
  if (Array.isArray(value)) return `[${value.map(stable).join(',')}]`;
  const obj = value as Record<string, unknown>;
  return `{${Object.keys(obj).filter((k) => !absent(obj[k])).sort().map((k) => `${JSON.stringify(k)}:${stable(obj[k])}`).join(',')}}`;
}

/** SHA-256 of the canonical state; equal for a live state and its JSON round-trip. */
export function replayHash(state: GameState): string {
  return createHash('sha256').update(stable(state)).digest('hex');
}

export { stable };
