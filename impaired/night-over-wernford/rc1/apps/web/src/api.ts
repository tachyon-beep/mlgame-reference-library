export type Seat = 'troupe' | 'world';

export interface Session {
  gameId: string;
  inviteCode?: string;
  token: string;
  seat: Seat | 'observer';
  name?: string;
  /** Seat-recovery code; shown to the player so a lost tab can reclaim the seat. */
  reclaimCode?: string;
  worldToken?: string;
  worldReclaimCode?: string;
  hotseat?: boolean;
  /** The server issued a fresh reclaim code on reclaim (the old one is spent): tell the player. */
  reclaimRotated?: boolean;
}


export interface TableInfo {
  gameId: string;
  inviteCode: string;
  createdAt: string;
  seats: { troupe: string | null; world: string | null };
  started: boolean;
  phase: string;
  allowSpectators?: boolean;
}

/**
 * Seat tokens live in sessionStorage only (CLIENT-API-20 / UX-LOBBY-06): they survive a
 * refresh of this tab but never persist across browser sessions or other users of the
 * device. A lost tab recovers its seat with the reclaim code instead.
 */
export const SESSION_KEY = 'now.session.v1';

function storage(): Storage | null {
  try { return typeof sessionStorage === 'undefined' ? null : sessionStorage; } catch { return null; }
}

export function loadSession(): Session | null {
  // Drop any token an older build left in localStorage.
  try { localStorage.removeItem(SESSION_KEY); } catch { /* storage blocked */ }
  try { return JSON.parse(storage()?.getItem(SESSION_KEY) ?? 'null'); } catch { return null; }
}
export function saveSession(session: Session | null): void {
  const s = storage();
  if (!s) return;
  try {
    if (session) s.setItem(SESSION_KEY, JSON.stringify(session));
    else s.removeItem(SESSION_KEY);
  } catch { /* storage full or blocked: the session stays in memory only */ }
}

async function call<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(path, { headers: { 'content-type': 'application/json' }, ...init });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error((data as any).error ?? res.statusText);
  return data as T;
}

export const api = {
  async create(name: string, allowSpectators = false, timerSeconds = 0): Promise<{ gameId: string; inviteCode: string; seat: Seat; token: string; reclaimCode?: string }> {
    return call('/api/tables', { method: 'POST', body: JSON.stringify({ name, allowSpectators, timerSeconds }) });
  },
  async join(gameId: string, inviteCode: string, name: string): Promise<{ gameId: string; seat: Seat; token: string; reclaimCode?: string }> {
    return call(`/api/tables/${gameId}/join`, { method: 'POST', body: JSON.stringify({ inviteCode, name }) });
  },
  /** Newer servers rotate the reclaim code and return the replacement as `reclaimCode`. */
  async reclaim(gameId: string, seat: Seat, reclaimCode: string): Promise<{ gameId: string; seat: Seat; token: string; reclaimCode?: string }> {
    return call(`/api/tables/${gameId}/reclaim`, { method: 'POST', body: JSON.stringify({ seat, reclaimCode }) });
  },
  async start(gameId: string, token: string): Promise<unknown> {
    return call(`/api/tables/${gameId}/start`, { method: 'POST', body: JSON.stringify({ token }) });
  },
  async table(gameId: string): Promise<TableInfo> {
    return call(`/api/tables/${gameId}`);
  },
  async replay(gameId: string, token: string): Promise<{ seq: number; events: any[]; finalState: any }> {
    return call(`/api/tables/${gameId}/replay?token=${encodeURIComponent(token)}`);
  },
  async spectate(gameId: string): Promise<{ gameId: string; viewer: 'observer'; token: string; state: any }> {
    return call(`/api/tables/${gameId}/spectate`, { method: 'POST', body: '{}' });
  },
};

export function socketUrl(gameId: string, token: string): string {
  const proto = location.protocol === 'https:' ? 'wss' : 'ws';
  return `${proto}://${location.host}/api/tables/${gameId}/socket?token=${encodeURIComponent(token)}`;
}

/** Developer affordances (raw state, JSON command box) appear only with `?dev=1`. */
export function isDevMode(): boolean {
  try { return new URLSearchParams(location.search).get('dev') === '1'; } catch { return false; }
}
