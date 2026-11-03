/**
 * Pure networking helpers for the game socket: command ids, reconnect backoff, the per-seat
 * pending-command slot and event-log merging. No React, no sockets — `hooks.ts` wires these up.
 */

/** RFC 4122 v4 id. `crypto.randomUUID` only exists in secure contexts (not plain-HTTP LAN play). */
export function uuid(c: Pick<Crypto, 'getRandomValues'> & { randomUUID?: () => string } | undefined = globalThis.crypto): string {
  if (c && typeof c.randomUUID === 'function') {
    try { return c.randomUUID(); } catch { /* insecure context: fall through */ }
  }
  const bytes = new Uint8Array(16);
  if (c && typeof c.getRandomValues === 'function') c.getRandomValues(bytes);
  else for (let i = 0; i < 16; i++) bytes[i] = Math.floor(Math.random() * 256);
  bytes[6] = (bytes[6]! & 0x0f) | 0x40;
  bytes[8] = (bytes[8]! & 0x3f) | 0x80;
  const hex = [...bytes].map((b) => b.toString(16).padStart(2, '0')).join('');
  return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`;
}

export const BACKOFF_BASE_MS = 500;
export const BACKOFF_MAX_MS = 8000;

/** Exponential reconnect delay with ±25% jitter; `attempt` 0 is the first retry. */
export function backoffDelay(attempt: number, random: () => number = Math.random): number {
  const base = Math.min(BACKOFF_MAX_MS, BACKOFF_BASE_MS * 2 ** Math.max(0, Math.min(attempt, 4)));
  return Math.round(base * (0.75 + random() * 0.5));
}

export interface PendingCommand { commandId: string; command: any; expectedSeq: number | undefined }

export function commandFrame(p: PendingCommand): string {
  return JSON.stringify({ type: 'command', commandId: p.commandId, expectedSeq: p.expectedSeq, command: p.command });
}

/**
 * One seat's in-flight command (CLI-P1-1). At most one command per seat is in flight: while
 * it is, `send` refuses (the UI disables every command control), so a double-click can never
 * produce two frames.
 *
 * It settles on a reply tagged with our commandId (the dedupe `events` reply), on any error
 * that is ours or untagged (only one command is in flight per socket), or on a broadcast that
 * advances `seq` past the `expectedSeq` it was sent with.
 *
 * On reconnect (`welcome`) it is resent with the SAME commandId only when nothing happened in
 * between (`welcome.seq === expectedSeq`); otherwise it is dropped and the player is told to
 * check the board.
 *
 * STALE_STATE is never auto-retried: the client applies the attached snapshot and shows a notice.
 * (CLIENT-UX-VEC-77 asks for a resend with a fresh expectedSeq; that was rejected because a
 * double-submitted command whose first copy applied would still be "legal" by type and would
 * apply twice.)
 */
export class CommandSlot {
  pending: PendingCommand | undefined;

  get busy(): boolean { return this.pending !== undefined; }

  /** Claim the slot and return the frame to send, or null when a command is already in flight. */
  send(command: any, expectedSeq: number | undefined, commandId: string = uuid()): string | null {
    if (this.pending) return null;
    this.pending = { commandId, command, expectedSeq };
    return commandFrame(this.pending);
  }

  /** Feed a non-welcome server message. Returns true when it settled the in-flight command. */
  onMessage(data: any): boolean {
    const p = this.pending;
    if (!p || !data) return false;
    const tagged = typeof data.commandId === 'string';
    if (tagged && data.commandId !== p.commandId) return false;
    if (data.type === 'error' || (data.type === 'events' && tagged)) { this.pending = undefined; return true; }
    if (data.type === 'events' && typeof data.seq === 'number' && (p.expectedSeq === undefined || data.seq > p.expectedSeq)) { this.pending = undefined; return true; }
    return false;
  }

  /** Feed a reconnect `welcome`: the frame to resend, or a notice that the command was dropped. */
  onWelcome(seq: number | undefined): { resend?: string; dropped?: boolean } {
    const p = this.pending;
    if (!p) return {};
    if (typeof seq === 'number' && seq === p.expectedSeq) return { resend: commandFrame(p) };
    this.pending = undefined;
    return { dropped: true };
  }

  /** Give up on the in-flight command (no reply arrived in time); the next welcome/snapshot resyncs. */
  abandon(): void { this.pending = undefined; }
}

/**
 * The seat's event log seeded from a `welcome` snapshot: the projected `state.log.events`
 * (the server only ever sends the seat's projection), keeping any later rows already held.
 */
export function seedLog(previous: any[] | undefined, welcomeState: any): any[] {
  const seeded = Array.isArray(welcomeState?.log?.events) ? welcomeState.log.events as any[] : [];
  return mergeEvents(seeded, previous ?? []);
}

/** Merge event batches by `seq` (dedupe, chronological). */
export function mergeEvents(a: any[], b: any[]): any[] {
  const bySeq = new Map<number, any>();
  for (const e of [...a, ...b]) if (e && typeof e.seq === 'number' && !bySeq.has(e.seq)) bySeq.set(e.seq, e);
  return [...bySeq.values()].sort((x, y) => x.seq - y.seq);
}
