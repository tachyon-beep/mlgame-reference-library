import { isDevMode } from '../api.ts';
import { cardName, liveSituations, pieceName, situationName, type AnyState, type CardData } from './model.ts';

const ROMAN = ['0', 'I', 'II', 'III', 'IV', 'V'];

export function Board({ state, seat, data }: { state: AnyState; seat: string; data: CardData }) {
  const situations = liveSituations(state);
  const dev = isDevMode();
  return (
    <section className="boardwrap">
      <div className="players">
        {(['troupe', 'world'] as const).map((s) => {
          const p = state.players[s];
          const mine = s === seat;
          return (
            <div key={s} className={'player ' + (mine ? 'mine' : '')}>
              <div className="playerhead"><strong>{s === 'troupe' ? 'Troupe' : 'World'}{mine ? ' (you)' : ''}</strong> <span className="muted">{p.name}</span></div>
              <div className="stats">
                <span>Score <b>{p.score}</b></span>
                <span>Supplies <b>{p.resources.supplies}</b></span>
                <span>Vis {p.resources.vis}</span>
                <span>Responses {p.resources.responses}</span>
                <span>Hand {p.handCount ?? p.hand?.length ?? 0}</span>
                <span>Deck {p.deckCount ?? p.deck?.length ?? 0}</span>
                <span>Prepared Plans {(p.preparedPlans ?? []).length}</span>
              </div>
            </div>
          );
        })}
      </div>
      <div className="situations">
        {situations.map((sit: any) => (
          <article key={sit.id} className="situation" aria-label={situationName(data, state, sit.id)}>
            <div className="sittop"><strong>{ROMAN[sit.position] ?? sit.position}</strong> <span>{situationName(data, state, sit.id)}</span> <span className="pill">{sit.tier}</span></div>
            <div className="zonegrid">
              <div><span className="label">Power</span>{sit.zone.powerSlot ? <span>{pieceName(sit.zone.powerSlot)} {sit.zone.powerSlot.face === 'down' ? '(down)' : ''} · Strain {sit.zone.powerSlot.strain ?? 0}{sit.zone.powerSlot.broken ? ' · broken' : ''}{sit.zone.powerSlot.used ? ' · used' : ''}</span> : <span className="muted">power slot — empty</span>}</div>
              <div><span className="label">Support</span>{sit.zone.support.length ? sit.zone.support.map((r: any) => <span key={r.id} className="pill">{r.face === 'down' && r.rulesName === 'Hidden' ? `face-down ${r.kind}` : r.rulesName}{r.face === 'down' ? ' ?' : ''}{r.used ? ' · used' : ''}</span>) : null}<span className="muted">{4 - sit.zone.support.length}/4 free</span></div>
              <div><span className="label">Holding</span>{sit.zone.holding ? <span>{sit.zone.holding.rulesName} ({sit.zone.holding.controller})</span> : <span className="muted">empty</span>}</div>
              <div><span className="label">Seals</span>{sit.seals.length ? sit.seals.map((s: any, i: number) => <span key={i} className="pill">{s.stage}: route {s.route} sealed</span>) : <span className="muted">none</span>}</div>
              <div><span className="label">Intel</span>{state.players.troupe.resources?.intelBySituation?.[sit.id] ?? 0}</div>
              <div><span className="label">Plans</span>{(['troupe', 'world'] as const).flatMap((s) => (state.players[s].preparedPlans ?? []).filter((p: any) => p.mode === 'placed' && p.situationId === sit.id).map((p: any) => <span key={`${s}-${p.instanceId ?? p.marker}`} className="pill">{s === 'troupe' ? 'T' : 'W'}{p.marker}{p.knownIdentity ? (p.cardId && p.cardId !== 'hidden' ? ` · ${cardName(data, p.cardId)}` : ' · known') : ''}</span>))}</div>
              <div><span className="label">Attached</span>{sit.attached.length ? sit.attached.map((a: any) => <span key={a.id} className="pill">{pieceName(a)}</span>) : <span className="muted">none</span>}</div>
            </div>
          </article>
        ))}
      </div>
      {dev && <details className="raw"><summary>Raw state</summary><pre>{JSON.stringify(state, null, 2)}</pre></details>}
    </section>
  );
}
