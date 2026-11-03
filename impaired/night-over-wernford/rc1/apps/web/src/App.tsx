import { useEffect, useState } from 'react';
import { api, loadSession, saveSession, type Seat, type Session } from './api.ts';
import { ErrorBoundary } from './ErrorBoundary.tsx';
import { Game } from './Game.tsx';

type Tab = 'create' | 'join' | 'spectate' | 'reclaim';
const TABS: Tab[] = ['create', 'join', 'spectate', 'reclaim'];

const TAB_LABEL: Record<Tab, string> = { create: 'Create table', join: 'Join with invite', spectate: 'Spectate', reclaim: 'Reclaim seat' };
const ACTION_LABEL: Record<Tab, string> = { create: 'Create', join: 'Join', spectate: 'Watch', reclaim: 'Reclaim' };

export function App() {
  const [session, setSession] = useState<Session | null>(() => loadSession());
  const [tab, setTab] = useState<Tab>('create');
  const [name, setName] = useState('Player');
  const [invite, setInvite] = useState('');
  const [gameId, setGameId] = useState('');
  const [reclaimSeat, setReclaimSeat] = useState<Seat>('troupe');
  const [reclaimCode, setReclaimCode] = useState('');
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
        setSession({ gameId: created.gameId, inviteCode: created.inviteCode, token: created.token, reclaimCode: created.reclaimCode, worldToken: joined.token, worldReclaimCode: joined.reclaimCode, seat: 'troupe', name, hotseat: true });
      } else {
        setSession({ gameId: created.gameId, inviteCode: created.inviteCode, token: created.token, reclaimCode: created.reclaimCode, seat: created.seat, name });
      }
    } catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }
  async function join() {
    setBusy(true); setError('');
    try {
      const joined = await api.join(gameId.trim() || invite.trim(), invite.trim(), name || 'Player');
      setSession({ gameId: joined.gameId, inviteCode: invite.trim(), token: joined.token, reclaimCode: joined.reclaimCode, seat: joined.seat, name });
    } catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }
  async function spectate() {
    setBusy(true); setError('');
    try {
      const spec = await api.spectate((gameId || invite).trim());
      setSession({ gameId: spec.gameId, inviteCode: invite.trim(), token: spec.token, seat: 'observer', name: 'Observer' });
    } catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }
  async function reclaim() {
    setBusy(true); setError('');
    try {
      const code = reclaimCode.trim().toUpperCase();
      const got = await api.reclaim(gameId.trim(), reclaimSeat, code);
      // The server rotates the seat token; a server that also rotates the reclaim code returns the
      // new one (the old code is then spent), so store and surface it. Otherwise the code stays valid.
      const rotated = typeof got.reclaimCode === 'string' && got.reclaimCode.length > 0 && got.reclaimCode !== code;
      setSession({ gameId: got.gameId, token: got.token, seat: got.seat, reclaimCode: rotated ? got.reclaimCode : code, reclaimRotated: rotated || undefined, name });
    } catch (e) { setError((e as Error).message); } finally { setBusy(false); }
  }

  if (session) {
    const leave = () => { setSession(null); setGameId(''); setInvite(''); };
    return <ErrorBoundary label="game table" onReset={leave}><Game session={session} onLeave={leave} /></ErrorBoundary>;
  }

  const submit = tab === 'create' ? create : tab === 'join' ? join : tab === 'spectate' ? spectate : reclaim;

  return (
    <div className="lobby">
      <header className="hero">
        <h1>Night Over Wernford</h1>
        <p className="tag">RC1.0 · two-player table</p>
      </header>
      <div className="tabs" role="tablist" aria-label="Lobby" onKeyDown={(e) => {
        // Roving tabs: arrow keys / Home / End move between tabs (WAI-ARIA tabs pattern).
        const i = TABS.indexOf(tab);
        const next = e.key === 'ArrowRight' ? (i + 1) % TABS.length : e.key === 'ArrowLeft' ? (i + TABS.length - 1) % TABS.length : e.key === 'Home' ? 0 : e.key === 'End' ? TABS.length - 1 : -1;
        if (next < 0) return;
        e.preventDefault();
        setTab(TABS[next]!); setError('');
        document.getElementById(`tab-${TABS[next]}`)?.focus();
      }}>
        {TABS.map((t) => (
          <button key={t} id={`tab-${t}`} role="tab" aria-selected={tab === t} aria-controls="lobby-panel" tabIndex={tab === t ? 0 : -1}
            className={tab === t ? 'active' : ''} onClick={() => { setTab(t); setError(''); }}>{TAB_LABEL[t]}</button>
        ))}
      </div>
      <section className="card" id="lobby-panel" role="tabpanel" aria-labelledby={`tab-${tab}`}>
        {tab !== 'spectate' && <label>Display name<input value={name} onChange={(e) => setName(e.target.value)} maxLength={40} /></label>}
        {tab !== 'create' && <label>Game id<input value={gameId} onChange={(e) => setGameId(e.target.value)} placeholder="from the host" /></label>}
        {(tab === 'join' || tab === 'spectate') && <label>Invite code<input value={invite} onChange={(e) => setInvite(e.target.value.toUpperCase())} placeholder="e.g. A1B2C3" /></label>}
        {tab === 'reclaim' && <>
          <label>Seat<select value={reclaimSeat} onChange={(e) => setReclaimSeat(e.target.value as Seat)}><option value="troupe">Troupe</option><option value="world">World</option></select></label>
          <label>Reclaim code<input value={reclaimCode} onChange={(e) => setReclaimCode(e.target.value.toUpperCase())} placeholder="8-character code shown at the table" /></label>
          <p className="muted">Lost your tab? Enter the game id and the reclaim code shown at your table to take your seat back. Any other tab holding the seat stops working.</p>
        </>}
        {tab === 'create' && <><p className="muted">You will be the Troupe. Share the invite code with the World player.</p><label className="check"><input type="checkbox" checked={hotseat} onChange={(e) => setHotseat(e.target.checked)} /> Hot-seat (both seats on this device)</label><label className="check"><input type="checkbox" checked={allowSpectators} onChange={(e) => setAllowSpectators(e.target.checked)} /> Allow spectators</label><label>Turn timer (seconds, 0 = off)<input type="number" min={0} max={300} step={1} value={timerSeconds} onChange={(e) => setTimerSeconds(Math.max(0, Math.min(300, Math.floor(Number(e.target.value)) || 0)))} /></label></>}
        {tab === 'join' && <p className="muted">Join as the World. Ask the host for the game id and invite code.</p>}
        {tab === 'spectate' && <p className="muted">Only works if the host enabled spectators.</p>}
        <button className="primary" disabled={busy} onClick={submit}>
          {busy ? 'Working…' : ACTION_LABEL[tab]}
        </button>
        {error && <p className="error">{error}</p>}
      </section>
    </div>
  );
}
