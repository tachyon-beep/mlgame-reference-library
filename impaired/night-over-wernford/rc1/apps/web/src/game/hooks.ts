import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { isDevMode, socketUrl, type Session } from '../api.ts';
import type { CardData } from './model.ts';
import { friendlyError } from './errors.ts';
import { backoffDelay, CommandSlot, mergeEvents, seedLog } from './net.ts';

const CONNECTION_ERRORS = ['connection error — reconnecting', 'Offline — command not sent. Reconnecting…'];
/** Shown when the unconfirmed command is kept for a (user-confirmed) retry. */
export const STALE_NOTICE = 'The game moved on before your command was confirmed — the board has been refreshed. Check it, then retry your last action or choose again.';
/** Shown when no retry is offered (a retry already went stale, or the command is no longer legal). */
export const STALE_REVIEW_NOTICE = 'The game moved on before your command was confirmed — the board has been refreshed. Review the board and choose again.';
const staleNotice = (slot: CommandSlot) => (slot.dropped ? STALE_NOTICE : STALE_REVIEW_NOTICE);
export const RETRY_ALREADY_APPLIED = 'Your earlier command had already been applied — nothing was repeated.';
export const IN_FLIGHT_NOTICE = 'Still waiting for the server to confirm your last command.';
/** An in-flight command with no reply after this long is abandoned so the controls come back. */
const IN_FLIGHT_TIMEOUT_MS = 15_000;

export interface CardDataResult extends CardData { error: string; retry: () => void }

export function useCardData(): CardDataResult {
  const [data, setData] = useState<CardData>({ cards: [], situations: [], byId: {} });
  const [error, setError] = useState('');
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    let stop = false;
    setError('');
    fetch('/api/data').then((r) => {
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      return r.json();
    }).then((d) => {
      if (stop) return;
      const byId: Record<string, any> = {};
      for (const c of d.cards) byId[c.id] = c;
      for (const s of d.situations) byId[s.id] = s;
      setData({ cards: d.cards, situations: d.situations, byId });
    }).catch((e: Error) => { if (!stop) setError(`Card data failed to load (${e.message}). Card names may be missing.`); });
    return () => { stop = true; };
  }, [attempt]);
  const retry = useCallback(() => setAttempt((n) => n + 1), []);
  return { ...data, error, retry };
}

/** Test/dev hook to drop the sockets: installed only with `?dev=1` or when a test sets `window.__NOW_TEST__`. */
function socketHookAllowed(): boolean {
  try { return isDevMode() || Boolean((window as any).__NOW_TEST__); } catch { return false; }
}

export interface SocketsResult {
  states: Record<string, any>;
  /** Per-seat legal descriptors; undefined when the server sent none (the client then falls back to seat rules). */
  legal: Record<string, any[] | undefined>;
  events: Record<string, any[]>;
  connected: boolean;
  deadlineAt: string | null;
  error: string;
  /** The server rotated this seat's token (reclaimed elsewhere): stop reconnecting. */
  reclaimed: boolean;
  /** Per-seat: a command is in flight, so every command control for that seat is disabled. */
  inFlight: Record<string, boolean>;
  sendTo: (seat: string, command: any) => void;
  setError: (message: string) => void;
  /** Per-seat: a command was set aside unconfirmed (STALE_STATE / seq-advanced welcome) and may be retried once. */
  retryable: Record<string, boolean>;
  /** Per-seat: the command set aside for retry (so the UI can check it against the refreshed legal). */
  retryCommand: Record<string, any>;
  /** User-confirmed retry: resend the set-aside command with its SAME commandId and a fresh expectedSeq. */
  retry: (seat: string) => void;
  /** Forget the set-aside command. */
  discardRetry: (seat: string) => void;
}

export function useGameSockets(session: Session): SocketsResult {
  const seats = useMemo(() => {
    if (session.seat === 'observer') return ['observer'];
    if (session.hotseat && session.worldToken) return ['troupe', 'world'];
    return [session.seat];
  }, [session.seat, session.hotseat, session.worldToken]);
  const [states, setStates] = useState<Record<string, any>>({});
  const [legal, setLegal] = useState<Record<string, any[] | undefined>>({});
  const [events, setEvents] = useState<Record<string, any[]>>({});
  const [error, setError] = useState('');
  const [connected, setConnected] = useState(false);
  const [reclaimed, setReclaimed] = useState(false);
  const [deadlineAt, setDeadlineAt] = useState<string | null>(null);
  const sockets = useRef<Record<string, WebSocket>>({});
  const seqs = useRef<Record<string, number>>({});
  /** One in-flight command per seat (see CommandSlot), resent only after a no-change reconnect. */
  const slots = useRef<Record<string, CommandSlot>>({});
  const slot = (seat: string) => (slots.current[seat] ??= new CommandSlot());
  const [inFlight, setInFlight] = useState<Record<string, boolean>>({});
  const [retryable, setRetryable] = useState<Record<string, boolean>>({});
  const [retryCommand, setRetryCommand] = useState<Record<string, any>>({});
  const timers = useRef<Record<string, ReturnType<typeof setTimeout> | undefined>>({});
  const syncBusy = useCallback((seat: string) => {
    const busy = slot(seat).busy;
    if (!busy && timers.current[seat]) { clearTimeout(timers.current[seat]); timers.current[seat] = undefined; }
    setInFlight((prev) => (Boolean(prev[seat]) === busy ? prev : { ...prev, [seat]: busy }));
    const can = Boolean(slot(seat).dropped);
    const dropped = slot(seat).dropped?.command;
    setRetryCommand((prev) => (prev[seat] === dropped ? prev : { ...prev, [seat]: dropped }));
    setRetryable((prev) => (Boolean(prev[seat]) === can ? prev : { ...prev, [seat]: can }));
  }, []);

  useEffect(() => {
    let closed = false;
    setReclaimed(false);
    setConnected(false);
    const retryTimers: ReturnType<typeof setTimeout>[] = [];
    /** Per-seat consecutive failed attempts; reset when a socket opens. */
    const attempts: Record<string, number> = {};
    const tokens: Record<string, string> = {
      troupe: session.token,
      world: session.hotseat && session.worldToken ? session.worldToken : session.token,
      observer: session.token,
    };
    // Each effect run owns its own open-seat set: a socket from an earlier run that closes late
    // must never mutate the current run's set (it checks `closed` first and returns).
    const openSet = new Set<string>();
    function updateConnected() {
      setConnected(openSet.size === seats.length);
    }
    function applySnapshot(seat: string, data: any) {
      if (typeof data.seq === 'number') seqs.current[seat] = data.seq;
      else if (typeof data.expectedSeq === 'number') seqs.current[seat] = data.expectedSeq;
      if ('deadlineAt' in data) setDeadlineAt(data.deadlineAt ?? null);
      if (data.state !== undefined) setStates((prev) => ({ ...prev, [seat]: data.state }));
      setLegal((prev) => ({ ...prev, [seat]: Array.isArray(data.legal) ? data.legal : undefined }));
    }
    function open(seat: string): void {
      if (closed) return;
      const ws = new WebSocket(socketUrl(session.gameId, tokens[seat]!));
      sockets.current[seat] = ws;
      ws.onopen = () => {
        if (closed) return;
        attempts[seat] = 0;
        openSet.add(seat); updateConnected();
        // A reconnect clears the transient connection banner (but not a rules error).
        setError((prev) => (CONNECTION_ERRORS.some((m) => prev.startsWith(m)) ? '' : prev));
      };
      ws.onclose = (ev) => {
        if (closed) return;
        openSet.delete(seat); updateConnected();
        if (ev.code === 4001) { setReclaimed(true); return; }
        const attempt = attempts[seat] ?? 0;
        attempts[seat] = attempt + 1;
        retryTimers.push(setTimeout(() => open(seat), backoffDelay(attempt)));
      };
      ws.onerror = () => { if (!closed) setError(CONNECTION_ERRORS[0]!); };
      ws.onmessage = (event) => {
        if (closed) return;
        let data: any;
        try { data = JSON.parse(event.data); } catch { return; }
        const cmd = slot(seat);
        if (data.type === 'welcome') {
          applySnapshot(seat, data);
          setEvents((prev) => ({ ...prev, [seat]: seedLog(prev[seat], data.state) }));
          // Resend an in-flight command only if nothing happened while we were away.
          const r = cmd.onWelcome(data.seq);
          if (r.resend && ws.readyState === 1) ws.send(r.resend);
          if (r.dropped) setError(staleNotice(cmd));
          syncBusy(seat);
          return;
        }
        const wasRetry = cmd.retrying && cmd.pending?.commandId === data.commandId;
        cmd.onMessage(data);
        syncBusy(seat);
        // A retried command the server had already applied answers with its original, empty outcome.
        if (wasRetry && data.type === 'events' && Array.isArray(data.events) && data.events.length === 0) setError(RETRY_ALREADY_APPLIED);
        if (data.type === 'events') {
          applySnapshot(seat, data);
          setEvents((prev) => ({ ...prev, [seat]: mergeEvents(prev[seat] ?? [], data.events ?? []) }));
          return;
        }
        if (data.type === 'error' && data.code === 'SEAT_RECLAIMED') { setReclaimed(true); return; }
        if (data.type === 'error' && data.code === 'STALE_STATE') {
          // Apply the attached snapshot; never auto-retry — the player may confirm a retry (see CommandSlot).
          applySnapshot(seat, data);
          setError(staleNotice(cmd));
          return;
        }
        if (data.type === 'error') setError(friendlyError(data.code, data.message));
      };
    }
    for (const seat of seats) open(seat);
    const hook = socketHookAllowed();
    if (hook) (window as any).__NOW_CLOSE_SOCKETS__ = () => { for (const seat of seats) sockets.current[seat]?.close(); };
    return () => {
      closed = true;
      if (hook) delete (window as any).__NOW_CLOSE_SOCKETS__;
      for (const timer of retryTimers) clearTimeout(timer);
      for (const seat of seats) sockets.current[seat]?.close();
    };
  }, [session.gameId, session.token, session.worldToken, session.hotseat, session.seat, seats]);

  const sendTo = (seat: string, command: any) => {
    const ws = sockets.current[seat];
    if (!ws || ws.readyState !== 1) { setError(CONNECTION_ERRORS[1]!); return; }
    const frame = slot(seat).send(command, seqs.current[seat]);
    if (!frame) { setError(IN_FLIGHT_NOTICE); return; }
    ws.send(frame);
    syncBusy(seat);
    if (timers.current[seat]) clearTimeout(timers.current[seat]);
    timers.current[seat] = setTimeout(() => { timers.current[seat] = undefined; slot(seat).abandon(); syncBusy(seat); }, IN_FLIGHT_TIMEOUT_MS);
  };
  const retry = (seat: string) => {
    const ws = sockets.current[seat];
    if (!ws || ws.readyState !== 1) { setError(CONNECTION_ERRORS[1]!); return; }
    const frame = slot(seat).retry(seqs.current[seat]);
    if (!frame) return;
    setError('');
    ws.send(frame);
    syncBusy(seat);
    if (timers.current[seat]) clearTimeout(timers.current[seat]);
    timers.current[seat] = setTimeout(() => { timers.current[seat] = undefined; slot(seat).abandon(); syncBusy(seat); }, IN_FLIGHT_TIMEOUT_MS);
  };
  const discardRetry = (seat: string) => { slot(seat).discard(); syncBusy(seat); };
  useEffect(() => () => { for (const t of Object.values(timers.current)) if (t) clearTimeout(t); }, []);
  return { states, legal, events, connected, deadlineAt, error, reclaimed, inFlight, sendTo, setError, retryable, retryCommand, retry, discardRetry };
}
