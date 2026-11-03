import { useEffect, useMemo, useRef, useState } from 'react';
import { socketUrl, type Session } from '../api.ts';
import type { CardData } from './model.ts';

const CONNECTION_ERRORS = ['connection error — reconnecting', 'Offline — command not sent. Reconnecting…'];

export function useCardData(): CardData {
  const [data, setData] = useState<CardData>({ cards: [], situations: [], byId: {} });
  useEffect(() => {
    fetch('/api/data').then((r) => r.json()).then((d) => {
      const byId: Record<string, any> = {};
      for (const c of d.cards) byId[c.id] = c;
      for (const s of d.situations) byId[s.id] = s;
      setData({ cards: d.cards, situations: d.situations, byId });
    }).catch(() => undefined);
  }, []);
  return data;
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
  sendTo: (seat: string, command: any) => void;
  setError: (message: string) => void;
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
  const openSeats = useRef(new Set<string>());
  const seqs = useRef<Record<string, number>>({});

  useEffect(() => {
    let closed = false;
    setReclaimed(false);
    const retryTimers: ReturnType<typeof setTimeout>[] = [];
    const tokens: Record<string, string> = {
      troupe: session.token,
      world: session.hotseat && session.worldToken ? session.worldToken : session.token,
      observer: session.token,
    };
    // Each effect run owns its own open-seat set: a socket from an earlier run that closes late
    // must never mutate the current run's set (it checks `closed` first and returns).
    const openSet = new Set<string>();
    openSeats.current = openSet;
    function updateConnected() {
      setConnected(openSet.size === seats.length);
    }
    function open(seat: string, attempt = 0): void {
      if (closed) return;
      const ws = new WebSocket(socketUrl(session.gameId, tokens[seat]!));
      sockets.current[seat] = ws;
      ws.onopen = () => {
        if (closed) return;
        openSet.add(seat); updateConnected();
        // A reconnect clears the transient connection banner (but not a rules error).
        setError((prev) => (CONNECTION_ERRORS.some((m) => prev.startsWith(m)) ? '' : prev));
      };
      ws.onclose = (ev) => {
        if (closed) return;
        openSet.delete(seat); updateConnected();
        if (ev.code === 4001) { setReclaimed(true); return; }
        const delay = Math.min(8000, 500 * 2 ** Math.min(attempt, 4));
        retryTimers.push(setTimeout(() => open(seat, attempt + 1), delay));
      };
      ws.onerror = () => { if (!closed) setError(CONNECTION_ERRORS[0]!); };
      ws.onmessage = (event) => {
        let data: any;
        try { data = JSON.parse(event.data); } catch { return; }
        if (data.type === 'welcome' || data.type === 'events') {
          if (typeof data.seq === 'number') seqs.current[seat] = data.seq;
          setDeadlineAt(data.deadlineAt ?? null);
          setStates((prev) => ({ ...prev, [seat]: data.state }));
          setLegal((prev) => ({ ...prev, [seat]: Array.isArray(data.legal) ? data.legal : undefined }));
          if (data.type === 'events') {
            setEvents((prev) => {
              const known = new Set((prev[seat] ?? []).map((e) => e.seq));
              return { ...prev, [seat]: [...(prev[seat] ?? []), ...(data.events ?? []).filter((e: any) => !known.has(e.seq))] };
            });
          }
        }
        if (data.type === 'error' && data.code === 'SEAT_RECLAIMED') { setReclaimed(true); return; }
        if (data.type === 'error') setError(`${data.code}: ${data.message}`);
      };
    }
    for (const seat of seats) open(seat);
    (window as any).__NOW_CLOSE_SOCKETS__ = () => { for (const seat of seats) sockets.current[seat]?.close(); };
    return () => {
      closed = true;
      delete (window as any).__NOW_CLOSE_SOCKETS__;
      for (const timer of retryTimers) clearTimeout(timer);
      for (const seat of seats) sockets.current[seat]?.close();
    };
  }, [session.gameId, session.token, session.worldToken, session.hotseat, session.seat, seats]);

  const sendTo = (seat: string, command: any) => {
    const ws = sockets.current[seat];
    if (!ws || ws.readyState !== 1) { setError(CONNECTION_ERRORS[1]!); return; }
    ws.send(JSON.stringify({ type: 'command', commandId: crypto.randomUUID(), expectedSeq: seqs.current[seat], command }));
  };
  return { states, legal, events, connected, deadlineAt, error, reclaimed, sendTo, setError };
}
