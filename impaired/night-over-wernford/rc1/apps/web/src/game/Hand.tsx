import { useEffect, useRef, useState } from 'react';
import { familyLabel, hasDayAction, rulesText, windowLabel } from './board.ts';
import { Dialog } from './Dialog.tsx';
import { makeGate, type LegalDescriptor } from './gate.ts';
import { cardName, resolveSituationId, type AnyState, type CardData } from './model.ts';
import { HandCardActions } from './panels/DayPanel.tsx';

const WINDOW_ICON: Record<string, string> = { Reply: '↩', Intervention: '⚡', 'Day only': '☀', 'Day action': '☀', 'Deploy (Day)': '⬇', 'Attach (Day)': '🔗' };

/**
 * The viewer's own hand as compact tiles. Choosing a tile opens one zoom dialog with the full
 * rules text and that card's Day actions (the only composer), gated exactly like the Actions panel.
 */
export function Hand({ state, seat, data, legal, send, connected, busy, dayTarget = '' }: {
  state: AnyState; seat: string; data: CardData; legal: LegalDescriptor[] | undefined; send: (c: any) => void; connected: boolean; busy: boolean;
  /** The Actions panel's Day target Situation: the zoom's composers default to it. */
  dayTarget?: string;
}) {
  const [selected, setSelected] = useState<{ index: number; cardId: string; length: number } | null>(null);
  const region = useRef<HTMLElement>(null);
  const lost = useRef(false);
  const handNow: string[] = (seat === 'troupe' || seat === 'world') ? (state.players[seat]?.hand ?? []) : [];
  // The zoomed copy left the hand (played, prepared, deployed, discarded) — or the hand shrank, so
  // the index may now point at another copy: close the zoom rather than jump to a different card.
  const stale = Boolean(selected && (handNow[selected.index] !== selected.cardId || handNow.length < selected.length));
  useEffect(() => { if (stale) { lost.current = true; setSelected(null); } }, [stale]);
  // After the zoom unmounts, focus the hand region (the tile that opened it may be gone).
  useEffect(() => { if (!selected && lost.current) { lost.current = false; region.current?.focus(); } }, [selected]);
  if (seat !== 'troupe' && seat !== 'world') {
    return <section className="card hand"><h2>Hand</h2><p className="muted">Observers see hand sizes only.</p></section>;
  }
  const hand: string[] = state.players[seat]?.hand ?? [];
  const other = seat === 'troupe' ? 'world' : 'troupe';
  const otherCount = state.players[other]?.handCount ?? state.players[other]?.hand?.length ?? 0;
  const open = selected && !stale ? selected : null;
  return (
    <section className="card hand" aria-label="Your hand" ref={region} tabIndex={-1}>
      <h2>Your hand · {hand.length}</h2>
      {hand.length === 0 && <p className="muted">No cards in hand.</p>}
      <ul className="handtiles">
        {hand.map((id, i) => {
          const def = data.byId[id];
          const w = windowLabel(def);
          return (
            <li key={`${id}-${i}`}>
              <button type="button" className="handtile" data-family={def?.family ?? ''} aria-haspopup="dialog" onClick={() => setSelected({ index: i, cardId: id, length: hand.length })}>
                <span className="tilename">{cardName(data, id)}</span>
                <span className="tilemeta">
                  <span>{familyLabel(def)}</span>
                  {def?.cost != null && <span className="cost" title="Cost in Supplies">⛁ {def.cost}</span>}
                </span>
                {w && <span className="tilewin">{WINDOW_ICON[w] ?? '•'} {w}</span>}
              </button>
            </li>
          );
        })}
      </ul>
      <p className="muted small">{other === 'world' ? 'World' : 'Troupe'} holds {otherCount} card{otherCount === 1 ? '' : 's'} (hidden).</p>
      {open && <CardZoom state={state} seat={seat} data={data} legal={legal} send={send} connected={connected} busy={busy} cardId={open.cardId} index={open.index} defaultSituationId={resolveSituationId(state, dayTarget)} onClose={() => setSelected(null)} />}
    </section>
  );
}

function CardZoom({ state, seat, data, legal, send, connected, busy, cardId, index, defaultSituationId, onClose }: {
  state: AnyState; seat: 'troupe' | 'world'; data: CardData; legal: LegalDescriptor[] | undefined; send: (c: any) => void; connected: boolean; busy: boolean;
  cardId: string; index: number; defaultSituationId: string; onClose: () => void;
}) {
  const def = data.byId[cardId];
  const gate = makeGate(state, seat, legal, connected, busy);
  const isDay = state.phase?.kind === 'day';
  const isActive = state.activeSeat === seat;
  const actions = isDay && hasDayAction(def) ? <HandCardActions state={state} seat={seat} data={data} gate={gate} send={send} legal={legal} cardId={cardId} index={index} defaultSituationId={defaultSituationId} /> : null;
  const w = windowLabel(def);
  return (
    <Dialog className="modal" boxClassName="modalbox cardzoom" label={cardName(data, cardId)} onClose={onClose}>
      <div className="row spread"><h3 className="zoomname">{cardName(data, cardId)}</h3><button onClick={onClose}>Close</button></div>
      <p className="zoommeta">
        <span className="pill">{familyLabel(def)}</span>
        {def?.cost != null && <span className="pill">Cost {def.cost} Supplies</span>}
        {w && <span className="pill">{WINDOW_ICON[w] ?? '•'} {w}</span>}
        {def?.spell && <span className="pill">Spell</span>}
        {(def?.keywords ?? []).map((k: string) => <span key={k} className="pill">{k}</span>)}
      </p>
      {def?.window?.text && <p className="zoomwindow"><b>Window:</b> {def.window.text}</p>}
      <div className="cardtext">{rulesText(def)}</div>
      {def?.host && <p className="muted">Host: {String(def.host)}</p>}
      <h3 className="zoomh">Actions</h3>
      {isDay ? (
        <fieldset className="plain" disabled={!connected || !isActive}>
          {!isActive && <p className="muted">Wait for your Day turn to use this card.</p>}
          {actions ?? <p className="muted">This card has no Day action; it is used from the Actions panel when its window opens.</p>}
        </fieldset>
      ) : (
        <p className="muted">{w === 'Reply' || w === 'Intervention' ? `${w}s are offered in the Actions panel when their window opens.` : 'Cards are prepared, played and deployed during the Day.'}</p>
      )}
    </Dialog>
  );
}
