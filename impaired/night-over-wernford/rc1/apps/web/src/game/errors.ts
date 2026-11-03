/**
 * Player-facing copy for server/engine error frames (UX-ERR-01): what happened, that nothing was
 * spent or changed, and what to do next — never a raw `CODE: message`. The engine's own message is
 * kept (it is already player-worded and never carries hidden identifiers, protocol.md §5.3); the UI
 * explains no more than it says.
 */
const COPY: Record<string, (message: string) => string> = {
  ILLEGAL_COMMAND: (m) => `That move isn't allowed right now: ${m} Nothing was spent — adjust your choice and try again.`,
  ILLEGAL_TARGET: (m) => `That target can't be chosen: ${m} Nothing was spent — pick a different target.`,
  INSUFFICIENT_RESOURCE: (m) => `Not enough resources: ${m} Nothing was spent.`,
  WRONG_PHASE: (m) => `That action belongs to a different phase: ${m} The board shows the current phase.`,
  NOT_YOUR_TURN: (m) => `It isn't your decision yet: ${m} Wait for the other player.`,
  UNKNOWN_COMMAND: () => 'This client sent a command the server does not recognise. Nothing changed — reload the page to update the client.',
  BAD_REQUEST: (m) => `The server could not read that command (${m}). Nothing changed — try again, or reload if it repeats.`,
  RATE_LIMITED: () => 'Too many commands too quickly. Nothing changed — wait a moment and try again.',
  LEGACY_TABLE: (m) => `This table is view-only. ${m}`,
  INTERNAL_INVARIANT: () => 'The server could not save that command, so it was not applied. Nothing changed — try again in a moment.',
  SPECTATOR_LIMIT: () => 'This table already has the maximum number of observers.',
};

export function friendlyError(code: unknown, message: unknown): string {
  const m = String(message ?? '').trim();
  const text = /[.!?]$/.test(m) || !m ? m : `${m}.`;
  const f = COPY[String(code)];
  if (f) return f(text);
  return text ? `${text} Nothing changed.` : 'Something went wrong; nothing changed. Try again.';
}
