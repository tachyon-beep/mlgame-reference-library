import { useState } from 'react';
import { CmdButton, GateNote, type PanelProps } from '../controls.tsx';
import { cardName, liveSituations, myPreparedPlans, pieceName, planLabel, reserveDestinations, situationLabel } from '../model.ts';

export function DawnPanel(props: PanelProps) {
  const { state } = props;
  if (state.phase.stage === 'refill') return <RefillPanel {...props} />;
  if (state.phase.stage === 'recovery') return <RecoveryPanel {...props} />;
  return <div className="form"><p className="muted">Dawn is resolving…</p></div>;
}

function RefillPanel({ state, seat, data, gate, send }: PanelProps) {
  const g = gate('ChooseDawnRefill');
  if (seat !== 'world') return <div className="form"><p className="muted">The World is choosing the next refill.</p></div>;
  return (
    <div className="form"><p>Choose the next refill.</p>
      <div className="row">{state.queue.slice(0, 2).map((q: string) => <CmdButton key={q} gate={g} onClick={() => send({ type: 'ChooseDawnRefill', queueCardId: q })}>{cardName(data, q)}</CmdButton>)}</div>
      <GateNote gate={g} />
    </div>
  );
}

function RecoveryPanel({ state, seat, data, gate, send }: PanelProps) {
  const [placements, setPlacements] = useState<Record<string, string>>({});
  const [planDest, setPlanDest] = useState<Record<string, string>>({});
  const placeGate = gate('PlaceReservedPermanents');
  const plansGate = gate('RecoveryPlanDestinations');
  const reserve: any[] = (state.reserve ?? []).filter((r: any) => ['power', 'specialist', 'grog', 'holding'].includes(r.kind));
  const unbound = myPreparedPlans(state, seat).filter((p: any) => p.mode === 'unbound');
  const chosen = Object.values(placements).filter(Boolean);
  const duplicate = reserve.some((r) => {
    const dest = placements[r.id];
    return dest && reserve.some((o) => o.id !== r.id && placements[o.id] === dest && (o.kind === r.kind) && r.kind !== 'specialist' && r.kind !== 'grog');
  });
  return (
    <div className="form">
      <h3>Recovery</h3>
      {seat === 'world' && !state.pending?.recovery?.placed && (
        <>
          <p className="muted">Place reserved permanents into live zones, or leave them in the reserve.</p>
          {reserve.length === 0 && <p className="muted">The reserve is empty.</p>}
          {reserve.map((r) => (
            <label key={r.id} className="check">{pieceName(r)} ({r.kind})
              <select aria-label={`Destination for ${pieceName(r)}`} value={placements[r.id] ?? ''} onChange={(e) => setPlacements({ ...placements, [r.id]: e.target.value })}>
                <option value="">stay in reserve</option>
                {reserveDestinations(state, r).map((s) => <option key={s.id} value={s.id}>{situationLabel(data, state, s)}</option>)}
              </select>
            </label>
          ))}
          <CmdButton gate={placeGate} extraDisabled={duplicate} extraReason="Two pieces cannot share one slot." onClick={() => send({ type: 'PlaceReservedPermanents', assignments: reserve.map((r) => ({ permanentId: r.id, situationId: placements[r.id] || null })) })}>
            {chosen.length ? `Place ${chosen.length} permanent(s)` : 'Leave reserve as is'}
          </CmdButton>
        </>
      )}
      {seat !== 'world' && !state.pending?.recovery?.placed && <p className="muted">The World is placing reserved permanents.</p>}
      {state.pending?.recovery?.placed && (
        <>
          <p className="muted">Choose a destination for each of your unbound Plans, or keep it unbound. Destinations stay secret until both seats submit.</p>
          {unbound.length === 0 && <p className="muted">You have no unbound Plans.</p>}
          {unbound.map((p: any) => (
            <label key={p.instanceId ?? p.cardId} className="check">{planLabel(data, state, p)}
              <select aria-label={`Destination for ${cardName(data, p.cardId)}`} value={planDest[p.instanceId ?? p.cardId] ?? ''} onChange={(e) => setPlanDest({ ...planDest, [p.instanceId ?? p.cardId]: e.target.value })}>
                <option value="">keep unbound</option>
                {liveSituations(state).map((s) => <option key={s.id} value={s.id}>{situationLabel(data, state, s)}</option>)}
              </select>
            </label>
          ))}
          {/* Plans are addressed by instance id: a card id is ambiguous when two copies are unbound. */}
          <CmdButton gate={plansGate} onClick={() => send({ type: 'RecoveryPlanDestinations', assignments: unbound.map((p: any) => ({ planId: p.instanceId ?? p.cardId, situationId: planDest[p.instanceId ?? p.cardId] || null })) })}>Submit Plan destinations</CmdButton>
          <GateNote gate={plansGate} />
        </>
      )}
    </div>
  );
}
