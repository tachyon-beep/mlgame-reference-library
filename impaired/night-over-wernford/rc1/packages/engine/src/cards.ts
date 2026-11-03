import type { GameEvent, GameState, PermanentKind, PermanentRef, PlayerState, PreparedPlan, Seat, SituationState } from './types.ts';

/** Remove exactly one copy of a definition from a hand, unlike filter(() => !== id). */
export function takeFromHand(player: PlayerState, cardId: string): boolean {
  const index = player.hand.indexOf(cardId);
  if (index < 0) return false;
  player.hand.splice(index, 1);
  return true;
}

/**
 * Remove one copy that leaves the hand publicly (played face up or discarded). When the hand holds
 * a copy whose identity is already public (`revealedHand`, CORE-036 / DEC-ENGINE-21), that revealed
 * copy is the one that leaves: the manual keeps it face up beside the hand "until it is played or
 * discarded". Hidden exits (Prepare face down) keep using hidden copies first.
 */
export function takeFromHandPublicly(player: PlayerState, cardId: string): boolean {
  if (!takeFromHand(player, cardId)) return false;
  dropRevealedCopies(player, [cardId]);
  return true;
}

/** Remove one `revealedHand` entry per listed id (when present) — revealed copies leave first on public exits. */
export function dropRevealedCopies(player: PlayerState, cardIds: readonly string[]): void {
  if (!player.revealedHand?.length) return;
  const revealed = [...player.revealedHand];
  for (const id of cardIds) {
    const i = revealed.indexOf(id);
    if (i >= 0) revealed.splice(i, 1);
  }
  if (revealed.length !== player.revealedHand.length) player.revealedHand = revealed;
}

/**
 * Find a prepared Plan by its per-copy instance id.
 *
 * A printed card id is only accepted as a handle when the viewer already knows the Plan's
 * identity (its owner, or anyone once it is revealed) and it picks out exactly one copy —
 * restricted to `situationId` when given. An opponent's hidden Plan can never be addressed by a
 * guessed card id, so a rejection is not an identity oracle (C2-9, C2-11).
 */
export function findPreparedPlan(player: PlayerState, id: string, opts: { viewer?: Seat; situationId?: string } = {}): PreparedPlan | undefined {
  const byInstance = player.preparedPlans.find((p) => p.instanceId === id);
  if (byInstance) return byInstance;
  const viewer = opts.viewer ?? player.seat;
  const candidates = player.preparedPlans.filter((p) => p.cardId === id
    && (viewer === player.seat || p.knownIdentity)
    && (opts.situationId === undefined || (p.mode === 'placed' && p.situationId === opts.situationId)));
  return candidates.length === 1 ? candidates[0] : undefined;
}

/** Event type announcing that a face-down permanent of this kind turned face up. */
export function revealEventType(kind: PermanentKind): string {
  switch (kind) {
    case 'power': return 'PowerRevealed';
    case 'specialist': return 'SpecialistRevealed';
    case 'grog': return 'GrogRevealed';
    default: return 'PermanentRevealed';
  }
}

/**
 * Attachments follow their host when it moves between zones or comes back from the reserve
 * (manual ch. 12 "Attach"). `from` is the zone the host left (null when it was held in the
 * reserve, where its attachments wait in `attachmentsHeld`). Call after the host is placed in `to`.
 */
export function moveHostAttachments(state: GameState, hostId: string, from: SituationState | null, to: SituationState, events: GameEvent[]): void {
  const host = [...to.zone.support, ...(to.zone.powerSlot ? [to.zone.powerSlot] : []), ...(to.zone.holding ? [to.zone.holding] : [])].find((p) => p.id === hostId);
  if (from && from !== to) {
    const moving = from.attached.filter((a) => a.hostId === hostId);
    from.attached = from.attached.filter((a) => a.hostId !== hostId);
    to.attached.push(...moving);
  }
  for (const att of host?.attachmentsHeld ?? []) {
    att.hostId = hostId;
    to.attached.push(att);
    events.push({ type: 'AttachmentRecovered', payload: { attachmentId: att.id, hostId }, visibility: 'public', seq: state.log.seq + events.length });
  }
  if (host) host.attachmentsHeld = [];
}

/**
 * Move a permanent into a Situation's zone, wherever it is now (another zone or the reserve), and
 * bring its attachments with it (E2-02, DEC-ENGINE-27). The single piece-move primitive for
 * Relocate, recovery placement, summoning and printed relocation: it removes the piece from its
 * current place, puts it in `to`'s power slot / holding slot / support row by kind, sets
 * `assignedTo`, and re-homes attachments via `moveHostAttachments`. Capacity, uniqueness and
 * payment are the caller's checks. Returns the zone the piece left (null from the reserve).
 */
export function movePieceTo(state: GameState, piece: PermanentRef, to: SituationState, events: GameEvent[]): SituationState | null {
  const from = state.situations.find((s) => s.zone.powerSlot?.id === piece.id || s.zone.holding?.id === piece.id || s.zone.support.some((r) => r.id === piece.id)) ?? null;
  if (from) {
    if (from.zone.powerSlot?.id === piece.id) from.zone.powerSlot = null;
    if (from.zone.holding?.id === piece.id) from.zone.holding = null;
    from.zone.support = from.zone.support.filter((r) => r.id !== piece.id);
  }
  state.reserve = state.reserve.filter((r) => r.id !== piece.id);
  if (piece.kind === 'power') to.zone.powerSlot = piece;
  else if (piece.kind === 'holding') to.zone.holding = piece;
  else to.zone.support.push(piece);
  piece.assignedTo = to.id;
  moveHostAttachments(state, piece.id, from, to, events);
  return from;
}
