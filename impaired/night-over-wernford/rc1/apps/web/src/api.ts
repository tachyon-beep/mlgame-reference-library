export type Seat = 'troupe' | 'world';

export interface Session {
  gameId: string;
  inviteCode?: string;
  token: string;
  seat: Seat | 'observer';
  name?: string;
  worldToken?: string;
  hotseat?: boolean;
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

const KEY = 'now.session.v1';

export function loadSession(): Session | null {
  try { return JSON.parse(localStorage.getItem(KEY) ?? 'null'); } catch { return null; }
}
export function saveSession(session: Session | null): void {
  if (session) localStorage.setItem(KEY, JSON.stringify(session));
  else localStorage.removeItem(KEY);
}

async function call<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(path, { headers: { 'content-type': 'application/json' }, ...init });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error((data as any).error ?? res.statusText);
  return data as T;
}

export const api = {
  async create(name: string, allowSpectators = false, timerSeconds = 0): Promise<{ gameId: string; inviteCode: string; seat: Seat; token: string }> {
    return call('/api/tables', { method: 'POST', body: JSON.stringify({ name, allowSpectators, timerSeconds }) });
  },
  async join(gameId: string, inviteCode: string, name: string): Promise<{ gameId: string; seat: Seat; token: string }> {
    return call(`/api/tables/${gameId}/join`, { method: 'POST', body: JSON.stringify({ inviteCode, name }) });
  },
  async start(gameId: string, token: string): Promise<unknown> {
    return call(`/api/tables/${gameId}/start`, { method: 'POST', body: JSON.stringify({ token }) });
  },
  async table(gameId: string): Promise<TableInfo> {
    return call(`/api/tables/${gameId}`);
  },
  async state(gameId: string, token: string): Promise<{ seq: number; state: any; legal: any[] }> {
    return call(`/api/tables/${gameId}/state?token=${encodeURIComponent(token)}`);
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
