import { useEffect, useState } from 'react';
import { api, loadSession, saveSession, type Session, type TableInfo } from './api.ts';
import { Game } from './Game.tsx';

type Tab = 'create' | 'join' | 'spectate';

export function App() {
  const [session, setSession] = useState<Session | null>(() => loadSession());
  const [tab, setTab] = useState<Tab>('create');
  const [name, setName] = useState('Player');
  const [invite, setInvite] = useState('');
  const [gameId, setGameId] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [allowSpectators, setAllowSpectators] = useState(false);
  const [hotseat, setHotseat] = useState(false);
  const [timerSeconds, setTimerSeconds] = useState(0);

  useEffect(() => { saveSession(session); }, [session]);

  async function create() {
    setBusy(true); setError('');
    try {
      const created = await api.create(name || 'Player', allowSpectators, timerSeconds);
      if (hotseat) {
        const joined = await api.join(created.gameId, created.inviteCode, 'World');
        setSession({ gameId: created.gameId, inviteCode: created.inviteCode, token: created.token, worldToken: joined.token, seat: 'troupe', name, hotseat: true });
      } else {
        setSession({ gameId: created.gameId, inviteCode: created.inviteCode, token: created.token, seat: created.seat, name });
      }
    } catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }
  async function join() {
    setBusy(true); setError('');
    try {
      const joined = await api.join(gameId.trim() || invite.trim(), invite.trim(), name || 'Player');
      setSession({ gameId: joined.gameId, inviteCode: invite.trim(), token: joined.token, seat: joined.seat, name });
    } catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }
  async function spectate() {
    setBusy(true); setError('');
    try {
      const spec = await api.spectate((gameId || invite).trim());
      setSession({ gameId: spec.gameId, inviteCode: invite.trim(), token: spec.token, seat: 'observer', name: 'Observer' });
    } catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }

  if (session) {
    return <Game session={session} onLeave={() => { setSession(null); setGameId(''); setInvite(''); }} />;
  }

  return (
    <div className="lobby">
      <header className="hero">
        <h1>Night Over Wernford</h1>
        <p className="tag">RC1.0 · two-player table</p>
      </header>
      <div className="tabs">
        {(['create', 'join', 'spectate'] as Tab[]).map((t) => (
          <button key={t} className={tab === t ? 'active' : ''} onClick={() => setTab(t)}>{t === 'create' ? 'Create table' : t === 'join' ? 'Join with invite' : 'Spectate'}</button>
        ))}
      </div>
      <section className="card" aria-label="Lobby form">
        <label>Display name<input value={name} onChange={(e) => setName(e.target.value)} maxLength={40} /></label>
        {tab !== 'create' && <label>Game id<input value={gameId} onChange={(e) => setGameId(e.target.value)} placeholder="from the host" /></label>}
        {tab !== 'create' && <label>Invite code<input value={invite} onChange={(e) => setInvite(e.target.value.toUpperCase())} placeholder="e.g. A1B2C3" /></label>}
        {tab === 'create' && <><p className="muted">You will be the Troupe. Share the invite code with the World player.</p><label className="check"><input type="checkbox" checked={hotseat} onChange={(e) => setHotseat(e.target.checked)} /> Hot-seat (both seats on this device)</label><label className="check"><input type="checkbox" checked={allowSpectators} onChange={(e) => setAllowSpectators(e.target.checked)} /> Allow spectators</label><label>Turn timer (seconds, 0 = off)<input type="number" min={0} max={300} value={timerSeconds} onChange={(e) => setTimerSeconds(Math.max(0, Math.min(300, Number(e.target.value) || 0)))} /></label></>}
        {tab === 'join' && <p className="muted">Join as the World. Ask the host for the game id and invite code.</p>}
        {tab === 'spectate' && <p className="muted">Only works if the host enabled spectators.</p>}
        <button className="primary" disabled={busy} onClick={tab === 'create' ? create : tab === 'join' ? join : spectate}>
          {busy ? 'Working…' : tab === 'create' ? 'Create' : tab === 'join' ? 'Join' : 'Watch'}
        </button>
        {error && <p className="error">{error}</p>}
      </section>
    </div>
  );
}

export function waitingTable(gameId: string, token: string): Promise<TableInfo> {
  return api.table(gameId).then(async (table) => table);
}
