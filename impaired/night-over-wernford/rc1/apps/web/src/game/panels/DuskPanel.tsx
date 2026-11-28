import { useState } from 'react';
import { CmdButton, GateNote, IntelSpender, SituationSelect, type PanelProps } from '../controls.tsx';
import { legalValues } from '../gate.ts';
import { cardName } from '../model.ts';

export function DuskPanel(props: PanelProps) {
  const { state, seat } = props;
  if (state.phase.stage === 'discard') return <DiscardPanel {...props} />;
  if (seat !== 'troupe') return <div className="form"><p className="muted">The Troupe may spend Intel, then commits an endeavour or declines the Night.</p></div>;
  return <CommitPanel {...props} />;
}

function DiscardPanel({ state, seat, data, gate, send }: PanelProps) {
  const [pick, setPick] = useState<number[]>([]);
  const me = state.players[seat];
  const g = gate('SubmitDiscards');
  if (state.pending?.dusk?.submitted?.[seat]) return <div className="form"><p className="muted">Waiting for the other player to discard.</p></div>;
  const need = Math.max(0, me.hand.length - 7);
  return (
    <div className="form">
      <p>Discard down to seven cards (yours: {me.hand.length}; choose {need}).</p>
      {me.hand.map((cardId: string, i: number) => (
        <label key={`${cardId}-${i}`} className="check"><input type="checkbox" checked={pick.includes(i)} onChange={(e) => setPick(e.target.checked ? [...pick, i] : pick.filter((c) => c !== i))} />{cardName(data, cardId)}</label>
      ))}
      <CmdButton gate={g} extraDisabled={pick.length !== need} extraReason={`Choose exactly ${need}.`} onClick={() => { send({ type: 'SubmitDiscards', cardIds: pick.map((i) => me.hand[i]) }); setPick([]); }}>Submit discards</CmdButton>
      <GateNote gate={g} />
    </div>
  );
}

function CommitPanel(props: PanelProps) {
  const { state, data, gate, send, legal } = props;
  const [target, setTarget] = useState('');
  const [party, setParty] = useState<string[]>([]);
  const [carried, setCarried] = useState<string[]>([]);
  const troupe = state.players.troupe;
  const carriedItems = [...(state.equipment ?? []), ...(state.covenant?.grogs ?? [])];
  const commit = gate('CommitEndeavour', undefined, { situationId: target });
  const commitSits = legalValues(legal, 'CommitEndeavour', 'situationId');
  return (
    <div className="form">
      <p>Spend Intel if you like, then commit an endeavour or decline.</p>
      <IntelSpender {...props} defaultSituationId={target} />
      <SituationSelect state={state} data={data} allowed={commitSits} label="Commit target" value={target} onChange={setTarget} placeholder="target Situation…" />
      <div className="checks" aria-label="Party">{troupe.creatures.filter((c: any) => (c.effort ?? 0) > 0).map((c: any) => <label key={c.id} className="check"><input type="checkbox" checked={party.includes(c.id)} onChange={(e) => setParty(e.target.checked ? [...party, c.id].slice(0, 3) : party.filter((x) => x !== c.id))} />{c.rulesName} (effort {c.effort})</label>)}</div>
      <div className="checks" aria-label="Carried">{carriedItems.map((c: any) => <label key={c.id} className="check"><input type="checkbox" checked={carried.includes(c.id)} onChange={(e) => setCarried(e.target.checked ? [...carried, c.id].slice(0, 2) : carried.filter((x) => x !== c.id))} />carry {c.rulesName}</label>)}</div>
      <div className="row">
        <CmdButton className="primary" gate={commit} extraDisabled={!target || party.length < 1} extraReason="Choose a target and at least one person." onClick={() => send({ type: 'CommitEndeavour', situationId: target, party, carried })}>Commit Night</CmdButton>
        <CmdButton gate={gate('DeclineEndeavour')} onClick={() => send({ type: 'DeclineEndeavour' })}>Decline Night</CmdButton>
      </div>
      <GateNote gate={commit} />
    </div>
  );
}
