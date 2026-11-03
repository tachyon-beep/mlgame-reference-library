import { describeEvent } from './describe.ts';
import type { AnyState, CardData } from './model.ts';

export function EventLog({ events, data, state }: { events: any[]; data: CardData; state: AnyState }) {
  return (
    <section className="card log">
      <h2>Event log</h2>
      <div className="loglist" aria-live="polite">
        {events.slice(-80).reverse().map((e) => <div key={e.seq}>{describeEvent(e, { data, state })}</div>)}
      </div>
    </section>
  );
}
