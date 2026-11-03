import { useEffect, useLayoutEffect, useRef } from 'react';
import { describeEventParts } from './describe.ts';
import type { AnyState, CardData } from './model.ts';

/** Rows kept in the live log; the full history is in Replay. */
export const LOG_ROWS = 80;

/** Chronological event log (oldest at top) that follows the latest row unless the reader scrolled up. */
export function EventLog({ events, data, state }: { events: any[]; data: CardData; state: AnyState }) {
  const list = useRef<HTMLDivElement>(null);
  const pinned = useRef(true);
  const rows = events.slice(-LOG_ROWS);
  const last = rows.length ? rows[rows.length - 1].seq : -1;
  useLayoutEffect(() => {
    const el = list.current;
    if (el && pinned.current) el.scrollTop = el.scrollHeight;
  }, [last]);
  useEffect(() => {
    const el = list.current;
    if (!el) return;
    const onScroll = () => { pinned.current = el.scrollHeight - el.scrollTop - el.clientHeight < 24; };
    el.addEventListener('scroll', onScroll, { passive: true });
    return () => el.removeEventListener('scroll', onScroll);
  }, []);
  return (
    <section className="card log">
      <h2>Event log</h2>
      <div className="loglist" ref={list} role="log" aria-live="polite" aria-relevant="additions" tabIndex={0} aria-label="Event log, oldest first">
        {rows.map((e) => { const { title, sentence } = describeEventParts(e, { data, state }); return <div key={e.seq}><span className="logtitle">{title}</span>{sentence ? <> — <span className="logtext">{sentence}</span></> : null}</div>; })}
      </div>
    </section>
  );
}
