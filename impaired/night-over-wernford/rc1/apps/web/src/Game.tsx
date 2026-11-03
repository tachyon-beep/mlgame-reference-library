import { useCallback, useEffect, useRef, useState } from 'react';
import { api, type Session, type TableInfo } from './api.ts';
import { Board } from './game/Board.tsx';
import { CommandPanel } from './game/CommandPanel.tsx';
import { Dialog } from './game/Dialog.tsx';
import { describeEvent } from './game/describe.ts';
import { EventLog } from './game/EventLog.tsx';
import { useCardData, useGameSockets } from './game/hooks.ts';

/** Hot-seat: a revealed board hides itself after this long without input (CLIENT-UX-VEC-93). */
export const HOTSEAT_IDLE_MS = 60_000;

export function Game({ session, onLeave }: { session: Session; onLeave: () => void }) {
  const sockets = useGameSockets(session);
  const data = useCardData();
  const [viewSeat, setViewSeat] = useState<string>(session.seat === 'observer' ? 'observer' : session.hotseat ? 'troupe' : session.seat);
  const [covered, setCovered] = useState<boolean>(Boolean(session.hotseat));
  useEffect(() => { setViewSeat(session.seat === 'observer' ? 'observer' : session.hotseat ? 'troupe' : session.seat); setCovered(Boolean(session.hotseat)); }, [session.gameId, session.hotseat, session.seat]);
  const [replay, setReplay] = useState<{ events: any[] } | null>(null);
  /** Hot-seat privacy gate is up: no seat-private surface (board, hand, log, replay) may render. */
  const gated = Boolean(session.hotseat) && covered;
  /** Cover the hot-seat board; the replay modal (seat-private log) closes with it. */
  const hide = useCallback(() => { setCovered(true); setReplay(null); sockets.setError(''); }, [sockets.setError]);
  /** Switching the hot-seat viewer covers the board in the same click (no flash of the other seat). */
  const switchSeat = (s: string) => { if (session.hotseat && s !== viewSeat) hide(); setViewSeat(s); };
  // Auto-hide a revealed hot-seat board after a period without input.
  useEffect(() => {
    if (!session.hotseat || covered) return;
    let timer = setTimeout(hide, HOTSEAT_IDLE_MS);
    const reset = () => { clearTimeout(timer); timer = setTimeout(hide, HOTSEAT_IDLE_MS); };
    const kinds = ['pointerdown', 'keydown', 'wheel', 'touchstart'] as const;
    for (const k of kinds) window.addEventListener(k, reset, { passive: true });
    return () => { clearTimeout(timer); for (const k of kinds) window.removeEventListener(k, reset); };
  }, [session.hotseat, covered, viewSeat, hide]);
  const state = sockets.states[viewSeat] ?? (session.hotseat ? null : (sockets.states[session.seat] ?? Object.values(sockets.states)[0] ?? null));
  const legal = sockets.legal[viewSeat];
  const events = sockets.events[viewSeat] ?? [];
  const { error, connected, reclaimed, setError } = sockets;
  const [rotatedSeen, setRotatedSeen] = useState(false);
  const [now, setNow] = useState(Date.now());
  useEffect(() => { const t = setInterval(() => setNow(Date.now()), 1000); return () => clearInterval(t); }, []);
  const deadlineSeconds = sockets.deadlineAt ? Math.max(0, Math.ceil((new Date(sockets.deadlineAt).getTime() - now) / 1000)) : null;
  const announcement = useAnnouncement(state, viewSeat, deadlineSeconds);
  const send = (command: any) => sockets.sendTo(viewSeat, command);
  const [table, setTable] = useState<TableInfo | null>(null);
  const [starting, setStarting] = useState(false);
  const [replayError, setReplayError] = useState('');
  const reclaimCodes = [
    ...(session.reclaimCode ? [{ seat: session.seat === 'world' ? 'World' : 'Troupe', code: session.reclaimCode }] : []),
    ...(session.hotseat && session.worldReclaimCode ? [{ seat: 'World', code: session.worldReclaimCode }] : []),
  ];

  useEffect(() => {
    let stop = false;
    async function poll() {
      try { const t = await api.table(session.gameId); if (!stop) setTable(t); } catch { /* ignore */ }
    }
    poll();
    const timer = setInterval(poll, 2500);
    return () => { stop = true; clearInterval(timer); };
  }, [session.gameId]);

  async function startGame() {
    setStarting(true); setError('');
    try { await api.start(session.gameId, session.token); } catch (e) { setError((e as Error).message); } finally { setStarting(false); }
  }

  if (reclaimed) {
    return (
      <div className="game">
        <section className="card waiting" role="alert">
          <h2>Seat reclaimed elsewhere</h2>
          <p>This seat was reclaimed with its recovery code in another tab or device, so this tab can no longer act or watch as that seat.</p>
          <button className="primary" onClick={onLeave}>Back to lobby</button>
        </section>
      </div>
    );
  }

  return (
    <div className="game">
      <header className="gamebar">
        <div><strong>Night Over Wernford</strong> <span className="muted">RC1.0</span></div>
        <div className="muted">{session.seat === 'observer' ? 'Observer' : `Playing ${session.hotseat ? 'both seats' : session.seat}`} · {connected ? 'live' : 'offline'}</div>
        <div className="muted">{state ? `${state.phase.kind}${state.phase.stage ? ':' + state.phase.stage : ''} · cycle ${state.meta.cycle} · active ${state.activeSeat ?? '—'}` : 'not started'}</div>
        {session.hotseat && (
          <span className="row" role="group" aria-label="Hot-seat viewer">
            {(['troupe', 'world'] as const).map((s) => <button key={s} aria-pressed={viewSeat === s} onClick={() => switchSeat(s)}>{s === 'troupe' ? 'Troupe' : 'World'} view</button>)}
            <button onClick={hide}>Hide board</button>
          </span>
        )}
        <span className="sr-only" role="status" aria-live="polite" data-testid="announcer">{announcement}</span>
        {deadlineSeconds !== null && <span className={'pill ' + (deadlineSeconds <= 10 ? 'turn' : '')}>⏱ {deadlineSeconds}s</span>}
        {state && <span className={'pill ' + (state.activeSeat === viewSeat ? 'turn' : '')}>{state.activeSeat === viewSeat ? 'Your turn' : state.activeSeat ? `Waiting for ${state.activeSeat}` : ''}</span>}
        {state && !gated && <button onClick={async () => { setReplayError(''); try { const r = await api.replay(session.gameId, viewSeat === 'world' && session.worldToken ? session.worldToken : session.token); setReplay(r); } catch (e) { setReplayError((e as Error).message); } }}>Replay</button>}
        {reclaimCodes.length > 0 && state && !gated && (
          <details className="reclaim"><summary>Seat recovery</summary>
            {reclaimCodes.map((r) => <p key={r.seat} className="muted">{r.seat} reclaim code: <code data-testid={`reclaim-${r.seat.toLowerCase()}`}>{r.code}</code></p>)}
            <p className="muted">Game id <code>{session.gameId}</code>. Keep these to retake your seat if this tab is lost.</p>
          </details>
        )}
        <button onClick={onLeave}>Leave</button>
      </header>
      {data.error && <div className="banner error" role="alert">{data.error} <button onClick={data.retry}>Retry</button></div>}
      {session.reclaimRotated && session.reclaimCode && !rotatedSeen && (
        <div className="banner warn" role="alert">Your seat-recovery code changed: <code data-testid="rotated-reclaim">{session.reclaimCode}</code> — the old code no longer works. Keep this one private. <button onClick={() => setRotatedSeen(true)}>Got it</button></div>
      )}
      {!connected && state && <div className="banner warn" role="status">Reconnecting… actions are read-only until the connection returns. <button onClick={() => location.reload()}>Force reload</button></div>}
      {replayError && <div className="banner error">{replayError}</div>}
      {error && <div className="banner error" role="alert" aria-live="assertive" onClick={() => setError('')}>{error}</div>}
      {replay && !gated && (
        <Dialog className="modal" boxClassName="modalbox" label="Replay" onClose={() => setReplay(null)}>
          <div className="row spread"><h2>Replay — {replay.events.length} events</h2><button onClick={() => setReplay(null)}>Close</button></div>
          <div className="loglist">{replay.events.map((e: any) => <div key={e.seq}>#{e.seq} {describeEvent(e, { data, state })}</div>)}</div>
        </Dialog>
      )}
      {gated && state && (
        <Dialog className="cover" boxClassName="coverbox" label="Pass the device">
          <h2>Pass the device</h2>
          <p className="muted">The board is hidden. Hand the device to the <strong>{viewSeat === 'world' ? 'World' : 'Troupe'}</strong> player, then reveal their view.</p>
          <p className="muted">Game phase: {state.phase.kind}{state.phase.stage ? ':' + state.phase.stage : ''} · active: {state.activeSeat ?? '—'}</p>
          <button className="primary" onClick={() => setCovered(false)}>Show {viewSeat === 'world' ? 'World' : 'Troupe'} board</button>
          <button onClick={() => setViewSeat(viewSeat === 'world' ? 'troupe' : 'world')}>Switch to the {viewSeat === 'world' ? 'Troupe' : 'World'} instead</button>
          <button onClick={onLeave}>Leave table</button>
        </Dialog>
      )}
      {!state && (
        <section className="card waiting">
          <h2>Waiting for the table</h2>
          <p>Game id: <code>{session.gameId}</code></p>
          <p>Invite code: <code>{session.inviteCode ?? table?.inviteCode ?? '—'}</code></p>
          {reclaimCodes.map((r) => <p key={r.seat} className="muted">{r.seat} reclaim code: <code data-testid={`waiting-reclaim-${r.seat.toLowerCase()}`}>{r.code}</code> — keep it private; it retakes your seat if this tab is lost.</p>)}
          <p className="muted">Seats: Troupe {table?.seats.troupe ?? '—'} · World {table?.seats.world ?? '—'}</p>
          {session.seat === 'troupe' && <button className="primary" disabled={starting || !table?.seats.world} onClick={startGame}>{table?.seats.world ? 'Start game' : 'Waiting for the World player…'}</button>}
        </section>
      )}
      {!gated && state && (
        <div className="layout">
          <Board state={state} seat={viewSeat} data={data} />
          <aside className="side">
            <CommandPanel state={state} legal={legal} seat={viewSeat} send={send} data={data} connected={connected} busy={Boolean(sockets.inFlight[viewSeat])} />
            <EventLog events={events} data={data} state={state} />
          </aside>
        </div>
      )}
    </div>
  );
}

/**
 * Text for the polite live region (CLIENT-UX-VEC-97): phase / turn changes, and the turn timer
 * at 30 s and 10 s. Only public information — it stays on while the hot-seat cover is up.
 */
function useAnnouncement(state: any, viewSeat: string, deadlineSeconds: number | null): string {
  const [message, setMessage] = useState('');
  const phase = state ? `${state.phase.kind}${state.phase.stage ? ' ' + state.phase.stage : ''}` : '';
  const turn = state ? (state.activeSeat === viewSeat ? 'your turn' : state.activeSeat ? `waiting for ${state.activeSeat}` : '') : '';
  const cycle = state?.meta?.cycle;
  useEffect(() => {
    if (!state) return;
    setMessage(`Phase ${phase}, cycle ${cycle}${turn ? ` — ${turn}` : ''}.`);
  }, [phase, turn, cycle, Boolean(state)]);
  const lastMark = useRef<number | null>(null);
  useEffect(() => {
    const mark = deadlineSeconds === null ? null : deadlineSeconds <= 10 ? 10 : deadlineSeconds <= 30 ? 30 : null;
    if (mark !== null && mark !== lastMark.current) setMessage(`${mark} seconds left on the turn timer.`);
    lastMark.current = mark;
  }, [deadlineSeconds]);
  return message;
}
