import { useCallback, useEffect, useRef, useState, type KeyboardEvent } from 'react';
import { api, type Session, type TableInfo } from './api.ts';
import { Board } from './game/Board.tsx';
import { hudView } from './game/board.ts';
import { Hand } from './game/Hand.tsx';
import { CommandPanel } from './game/CommandPanel.tsx';
import { Dialog, HotseatHideContext } from './game/Dialog.tsx';
import { describeEvent } from './game/describe.ts';
import { EventLog } from './game/EventLog.tsx';
import { STALE_NOTICE, STALE_REVIEW_NOTICE, useCardData, useGameSockets } from './game/hooks.ts';
import { retryGate } from './game/gate.ts';
import type { Viewer } from './game/model.ts';

export type Tab = 'board' | 'hand' | 'actions' | 'log';
const TABS: { id: Tab; label: string }[] = [{ id: 'board', label: 'Board' }, { id: 'hand', label: 'Hand' }, { id: 'actions', label: 'Actions' }, { id: 'log', label: 'Log' }];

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
  const announcement = useAnnouncement(gated ? null : state, viewSeat, deadlineSeconds, gated);
  // CLIENT-UX-VEC-76: after a reconnect, say where play resumed (the Challenge step, if any) until the next command.
  const [resumed, setResumed] = useState(false);
  const everConnected = useRef(false);
  const prevConnected = useRef(false);
  useEffect(() => {
    if (connected && !prevConnected.current && everConnected.current) setResumed(true);
    if (connected) everConnected.current = true;
    prevConnected.current = connected;
  }, [connected]);
  const send = (command: any) => { setResumed(false); sockets.sendTo(viewSeat, command); };
  // DEC-GAME-10: a set-aside command is offered for one confirmed retry only while the refreshed
  // legal descriptors still accept it; otherwise the notice says "review the board" and it is dropped.
  const retryCheck = retryGate(legal, sockets.retryCommand[viewSeat]);
  const offerRetry = Boolean(sockets.retryable[viewSeat]) && retryCheck.enabled;
  useEffect(() => {
    if (sockets.retryable[viewSeat] && legal && !retryCheck.enabled) sockets.discardRetry(viewSeat);
  }, [sockets.retryable[viewSeat], legal, retryCheck.enabled, viewSeat]);
  const hud = state ? hudView(data, state, viewSeat as Viewer) : null;
  const [tab, setTab] = useState<Tab>('board');
  const [dayTarget, setDayTarget] = useState('');
  /** Focus mode (phone): the tablist drives which pane shows; panes are tabpanels only then. */
  const focusMode = useMediaQuery('(max-width: 700px)');
  const paneProps = (id: Tab) => focusMode ? { role: 'tabpanel', 'aria-labelledby': `tab-${id}`, tabIndex: -1 } : {};
  const onTabKey = (e: KeyboardEvent) => {
    const i = TABS.findIndex((t) => t.id === tab);
    const next = e.key === 'ArrowRight' ? (i + 1) % TABS.length : e.key === 'ArrowLeft' ? (i + TABS.length - 1) % TABS.length : e.key === 'Home' ? 0 : e.key === 'End' ? TABS.length - 1 : -1;
    if (next < 0) return;
    e.preventDefault();
    setTab(TABS[next]!.id);
    document.getElementById(`tab-${TABS[next]!.id}`)?.focus();
  };
  // Focus mode (phone tabs): the decision panel opens itself when it becomes this viewer's decision (UX-TABLE-04).
  const wasMine = useRef(false);
  useEffect(() => {
    const mine = Boolean(hud?.mine);
    if (mine && !wasMine.current) setTab('actions');
    wasMine.current = mine;
  }, [hud?.mine, viewSeat]);
  // A different hot-seat viewer starts on the board (or on Actions when it is their decision).
  useEffect(() => { setTab(hud?.mine ? 'actions' : 'board'); setDayTarget(''); }, [viewSeat]);
  /** Skip link target (UX-A11Y-02): the first usable control in the action pane (Actions tab on phones). */
  const skipToAction = () => {
    setTab('actions');
    requestAnimationFrame(() => {
      const pane = document.getElementById('pane-actions');
      const first = pane?.querySelector<HTMLElement>('button:not([disabled]), select:not([disabled]), input:not([disabled])');
      (first ?? pane)?.focus();
    });
  };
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
    <HotseatHideContext.Provider value={session.hotseat && !gated ? hide : null}>
    <div className="game">
      {!gated && state && <a className="skiplink" href="#pane-actions" onClick={(e) => { e.preventDefault(); skipToAction(); }}>Skip to action</a>}
      <header className="gamebar">
        <div><strong>Night Over Wernford</strong> <span className="muted">RC1.0</span></div>
        <div className="muted">{session.seat === 'observer' ? 'Observer' : `Playing ${session.hotseat ? 'both seats' : session.seat}`} · {connected ? 'live' : 'offline'}</div>
        <div className="muted phasecode">{state ? `${state.phase.kind}${state.phase.stage ? ':' + state.phase.stage : ''} · cycle ${state.meta.cycle} · active ${state.activeSeat ?? '—'}` : 'not started'}</div>
        {session.hotseat && (
          <span className="row" role="group" aria-label="Hot-seat viewer">
            {(['troupe', 'world'] as const).map((s) => <button key={s} aria-pressed={viewSeat === s} onClick={() => switchSeat(s)}>{s === 'troupe' ? 'Troupe' : 'World'} view</button>)}
            <button onClick={hide}>Hide &amp; pass</button>
          </span>
        )}
        <span className="sr-only" role="status" aria-live="polite" data-testid="announcer">{announcement}</span>
        {deadlineSeconds !== null && <span className={'pill ' + (deadlineSeconds <= 10 ? 'turn' : '')}>⏱ {deadlineSeconds}s</span>}
        {state && <span className={'pill ' + (state.activeSeat === viewSeat ? 'turn' : '')}>{state.activeSeat === viewSeat ? 'Your turn' : state.activeSeat ? `Waiting for ${state.activeSeat}` : ''}</span>}
        {state && !gated && session.seat !== 'observer' && <button onClick={async () => { setReplayError(''); try { const r = await api.replay(session.gameId, viewSeat === 'world' && session.worldToken ? session.worldToken : session.token); setReplay(r); } catch (e) { setReplayError((e as Error).message); } }}>Replay</button>}
        {reclaimCodes.length > 0 && state && !gated && (
          <details className="reclaim"><summary>Seat recovery</summary>
            {reclaimCodes.map((r) => <p key={r.seat} className="muted">{r.seat} reclaim code: <code data-testid={`reclaim-${r.seat.toLowerCase()}`}>{r.code}</code></p>)}
            <p className="muted">Game id <code>{session.gameId}</code>. Keep these to retake your seat if this tab is lost.</p>
          </details>
        )}
        <button onClick={onLeave}>Leave</button>
        {hud && !gated && <div className={'hud' + (hud.mine ? ' mine' : '')} data-testid="hud"><strong>{hud.mine ? '▶ ' : '⌛ '}{hud.headline}</strong>{hud.detail && <span className="muted"> · {hud.detail}</span>}</div>}
      </header>
      {data.error && <div className="banner error" role="alert">{data.error} <button onClick={data.retry}>Retry</button></div>}
      {session.reclaimRotated && session.reclaimCode && !rotatedSeen && (
        <div className="banner warn" role="alert">Your seat-recovery code changed: <code data-testid="rotated-reclaim">{session.reclaimCode}</code> — the old code no longer works. Keep this one private. <button onClick={() => setRotatedSeen(true)}>Got it</button></div>
      )}
      {!connected && state && <div className="banner warn" role="status">Reconnecting… actions are read-only until the connection returns. <button onClick={() => location.reload()}>Force reload</button></div>}
      {replayError && <div className="banner error">{replayError}</div>}
      {resumed && connected && state && !gated && (
        <div className="banner info" role="status" data-testid="resumed" onClick={() => setResumed(false)}>
          {state.pending?.attempt ? `Resumed at step ${state.pending.attempt.step} of the Challenge (${state.pending.attempt.stage} stage) — nothing was repeated.` : 'Reconnected — the board is up to date and nothing was repeated.'}
        </div>
      )}
      {error && <div className="banner error" role="alert" aria-live="assertive" onClick={() => setError('')}>{error === STALE_NOTICE && !offerRetry ? STALE_REVIEW_NOTICE : error}</div>}
      {!gated && state && offerRetry && (
        <div className="banner warn" role="group" aria-label="Unconfirmed action">
          Your last action was not confirmed before the game moved on. Review the board, then
          {' '}<button disabled={!connected || Boolean(sockets.inFlight[viewSeat])} onClick={() => sockets.retry(viewSeat)}>Retry last action</button>
          {' '}<button onClick={() => sockets.discardRetry(viewSeat)}>Dismiss</button>
          <span className="muted"> A retry can never apply twice: if it already went through, nothing is repeated.</span>
        </div>
      )}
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
        <div className="layout" data-tab={tab}>
          <div className="tabbar" role="tablist" aria-label="Table sections" onKeyDown={onTabKey}>
            {TABS.map((t) => (
              <button key={t.id} type="button" role="tab" id={`tab-${t.id}`} aria-selected={tab === t.id} aria-controls={`pane-${t.id}`} tabIndex={tab === t.id ? 0 : -1} onClick={() => setTab(t.id)}>
                {t.label}{t.id === 'actions' && hud?.mine ? ' •' : ''}{t.id === 'hand' ? ` ${(state.players[viewSeat]?.hand ?? []).length || ''}`.trimEnd() : ''}
              </button>
            ))}
          </div>
          <div className="pane pane-board" id="pane-board" {...paneProps('board')}><Board state={state} seat={viewSeat} data={data} /></div>
          <aside className="side">
            <div className="pane pane-hand" id="pane-hand" {...paneProps('hand')}><Hand state={state} seat={viewSeat} data={data} legal={legal} send={send} connected={connected} busy={Boolean(sockets.inFlight[viewSeat])} dayTarget={dayTarget} /></div>
            <div className="pane pane-actions" id="pane-actions" tabIndex={-1} {...paneProps('actions')}><CommandPanel state={state} legal={legal} seat={viewSeat} send={send} data={data} connected={connected} busy={Boolean(sockets.inFlight[viewSeat])} dayTarget={dayTarget} setDayTarget={setDayTarget} /></div>
            <div className="pane pane-log" id="pane-log" {...paneProps('log')}><EventLog events={events} data={data} state={state} /></div>
          </aside>
        </div>
      )}
    </div>
    </HotseatHideContext.Provider>
  );
}

/**
 * Text for the polite live region (CLIENT-UX-VEC-97): phase / turn changes, Night attempt-step and
 * Night-action changes (UX-A11Y-04), and the turn timer at 30 s and 10 s. While the hot-seat gate is
 * up it says only "Handoff required" (UX-HOTSEAT-05) — never the hidden screen's phase or turn.
 */
function useAnnouncement(state: any, viewSeat: string, deadlineSeconds: number | null, gated = false): string {
  const [message, setMessage] = useState('');
  const phase = state ? `${state.phase.kind}${state.phase.stage ? ' ' + state.phase.stage : ''}` : '';
  const turn = state ? (state.activeSeat === viewSeat ? 'your turn' : state.activeSeat ? `waiting for ${state.activeSeat}` : '') : '';
  const cycle = state?.meta?.cycle;
  const attempt = state?.pending?.attempt;
  const step = attempt ? attemptStepText(attempt, viewSeat) : state?.pending?.nightAction ? `Reply window open after a ${state.pending.nightAction.kind === 'regroup' ? 'Regroup' : 'Reconnoitre'}.` : '';
  const seatName = viewSeat === 'world' ? 'World' : 'Troupe';
  useEffect(() => {
    if (gated) { setMessage(`Handoff required — tap to continue as ${seatName}.`); return; }
    if (!state) return;
    setMessage(`Phase ${phase}, cycle ${cycle}${turn ? ` — ${turn}` : ''}.${step ? ` ${step}` : ''}`);
  }, [phase, turn, cycle, step, gated, seatName, Boolean(state)]);
  const lastMark = useRef<number | null>(null);
  useEffect(() => {
    const mark = deadlineSeconds === null ? null : deadlineSeconds <= 10 ? 10 : deadlineSeconds <= 30 ? 30 : null;
    if (mark !== null && mark !== lastMark.current && !gated) setMessage(`${mark} seconds left on the turn timer.`);
    lastMark.current = mark;
  }, [deadlineSeconds, gated]);
  return message;
}

const STEP_WHO: Record<string, [string, string]> = {
  '1b': ['troupe', 'spend Intel or finish'], '2': ['world', 'intervene or decline'], '2b': ['troupe', 'choose the forced effect'],
  '3': ['troupe', 'reply or decline'], '5': ['troupe', 'allocate sources'], '7': ['troupe', 'concede or fail'],
};
/** One sentence for the current Challenge step: which step, stage, and who acts. */
function attemptStepText(attempt: any, viewSeat: string): string {
  const who = STEP_WHO[String(attempt.step)];
  const actor = who ? (who[0] === viewSeat ? `you ${who[1]}` : `the ${who[0] === 'world' ? 'World' : 'Troupe'} must ${who[1]}`) : 'resolving';
  return `Challenge now at step ${attempt.step}, ${attempt.stage} stage — ${actor}.`;
}

/** Tracks a CSS media query (focus-mode layout). */
function useMediaQuery(query: string): boolean {
  const get = () => typeof window !== 'undefined' && typeof window.matchMedia === 'function' && window.matchMedia(query).matches;
  const [matches, setMatches] = useState(get);
  useEffect(() => {
    if (typeof window.matchMedia !== 'function') return;
    const mq = window.matchMedia(query);
    const on = () => setMatches(mq.matches);
    on(); mq.addEventListener('change', on);
    return () => mq.removeEventListener('change', on);
  }, [query]);
  return matches;
}
