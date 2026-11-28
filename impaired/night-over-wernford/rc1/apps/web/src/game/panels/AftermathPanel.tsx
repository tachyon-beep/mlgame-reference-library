import { useState } from 'react';
import { CmdButton, GateNote, type PanelProps } from '../controls.tsx';
import { legalInput } from '../gate.ts';
import { cardName, emptyHoldingZones, liveSituations, pieceName, situationLabel, situationName, worldRewardProblem } from '../model.ts';

const AFTERMATH_STEPS = ['Containment', 'Capture outcomes', 'Departures and awards', 'Hold', 'Situation-income cap', 'Capacity', 'Award and end check', 'Close the cycle'];

export function AftermathPanel(props: PanelProps) {
  const { state, seat, gate, send } = props;
  const am = state.aftermath;
  if (!am) return null;
  const discharge = gate('AftermathChoice:discharge');
  const strained = [...liveSituations(state).flatMap((s) => s.zone.powerSlot ? [s.zone.powerSlot] : []), ...(state.reserve ?? []).filter((r: any) => r.kind === 'power')].filter((p: any) => (p.strain ?? 0) > 0);
  return (
    <div className="form">
      <ol className="steprail" aria-label="Aftermath steps">
        {AFTERMATH_STEPS.map((label, i) => <li key={label} aria-current={am.step === i + 1 ? 'step' : undefined}>{am.step === i + 1 ? '▶ ' : ''}{label}</li>)}
      </ol>
      {am.step === 1 && (seat === 'world'
        ? <div className="form">
            <p>Discharge unused responses (1 response + 1 Supply removes 1 Strain). Remaining responses are lost when you end the step.</p>
            <div className="row">{strained.map((p: any) => <CmdButton key={p.id} gate={discharge} onClick={() => send({ type: 'AftermathChoice', choice: { kind: 'discharge', powerId: p.id } })}>Discharge {pieceName(p)} (Strain {p.strain})</CmdButton>)}</div>
            <CmdButton gate={gate('AftermathChoice:endStep1')} onClick={() => send({ type: 'AftermathChoice', choice: { kind: 'endStep1' } })}>End step 1</CmdButton>
            <GateNote gate={discharge} />
          </div>
        : <p className="muted">The World may discharge unused responses.</p>)}
      {am.decision && <Decision {...props} />}
    </div>
  );
}

function Decision({ state, seat, data, gate, send, legal }: PanelProps) {
  const decision = state.aftermath.decision;
  const [discardHolding, setDiscardHolding] = useState('');
  const [rewardDest, setRewardDest] = useState<Record<number, string>>({});
  const [capPick, setCapPick] = useState<string[]>([]);
  const [sacPick, setSacPick] = useState<string[]>([]);
  const g = gate(`AftermathChoice:${decision.kind}`);
  const owner = decision.kind === 'troupeReward' ? 'troupe' : 'world';
  if (seat !== owner) return <p className="muted">Waiting for the {owner === 'troupe' ? 'Troupe' : 'World'}: {decision.kind === 'troupeReward' ? 'reward holding' : decision.kind === 'worldRewards' ? 'reward placement' : decision.kind === 'cap' ? 'income cap' : 'sacrifice'}.</p>;

  if (decision.kind === 'troupeReward') {
    const holdings: any[] = state.covenant.holdings ?? [];
    return (
      <div className="form">
        <h3>Reward: {cardName(data, decision.rewardDefinitionId)}</h3>
        <p>The covenant is full. Discard a holding to keep the reward, or lose it.</p>
        <select aria-label="Holding to discard" value={discardHolding} onChange={(e) => setDiscardHolding(e.target.value)}>
          <option value="">keep all holdings (lose the reward)</option>
          {holdings.map((h) => <option key={h.id} value={h.id}>discard {h.rulesName}</option>)}
        </select>
        <CmdButton gate={g} onClick={() => send({ type: 'AftermathChoice', choice: { kind: 'troupeReward', ...(discardHolding ? { discardHoldingId: discardHolding } : {}) } })}>{discardHolding ? 'Discard & gain reward' : 'Lose reward'}</CmdButton>
      </div>
    );
  }

  if (decision.kind === 'worldRewards') {
    const rewards: string[] = decision.rewards ?? [];
    const free = emptyHoldingZones(state);
    const reserveAllowed = rewards.length > free.length;
    const placements = rewards.map((_, i) => rewardDest[i] === undefined || rewardDest[i] === '' ? undefined : rewardDest[i] === 'reserve' ? null : rewardDest[i]);
    const problem = worldRewardProblem(state, rewards, placements);
    return (
      <div className="form">
        <h3>Place reward holdings</h3>
        <p className="muted">Each reward goes to a different free live zone; the reserve is only for rewards beyond the free zones.</p>
        {rewards.map((definitionId, i) => (
          <label key={i} className="check">{cardName(data, definitionId)}
            <select aria-label={`Destination for reward ${i + 1}`} value={rewardDest[i] ?? ''} onChange={(e) => setRewardDest({ ...rewardDest, [i]: e.target.value })}>
              <option value="">destination…</option>
              {free.map((s) => <option key={s.id} value={s.id} disabled={Object.entries(rewardDest).some(([k, v]) => Number(k) !== i && v === s.id)}>{situationLabel(data, state, s)}</option>)}
              {reserveAllowed && <option value="reserve">reserve</option>}
            </select>
          </label>
        ))}
        <CmdButton gate={g} extraDisabled={Boolean(problem)} extraReason={problem ?? undefined} onClick={() => send({ type: 'AftermathChoice', choice: { kind: 'worldRewards', placements: rewards.map((definitionId, i) => ({ definitionId, situationId: placements[i] ?? null })) } })}>Place rewards</CmdButton>
        {problem && <p className="muted">{problem}</p>}
      </div>
    );
  }

  if (decision.kind === 'cap') {
    const total = decision.candidates.filter((c: any) => capPick.includes(c.id)).reduce((n: number, c: any) => n + c.amount, 0);
    // The engine reports the maximal whole-award total it will accept.
    const required: number | undefined = legalInput(legal, 'AftermathChoice:cap')?.requiredTotal;
    return (
      <div className="form">
        <h3>Situation income cap</h3>
        <p>Select whole Situation-income awards, up to {decision.cap}, as close to the cap as possible{required !== undefined ? ` (the maximal total is ${required})` : ''}.</p>
        {decision.candidates.map((c: any) => <label key={c.id} className="check"><input type="checkbox" checked={capPick.includes(c.id)} onChange={(e) => setCapPick(e.target.checked ? [...capPick, c.id] : capPick.filter((x) => x !== c.id))} />{c.source === 'hold' ? 'Hold' : 'Conclusion'} {c.amount} — {situationName(data, state, c.situationId)}</label>)}
        <CmdButton gate={g} extraDisabled={total > decision.cap || (required !== undefined && total !== required)} extraReason={total > decision.cap ? 'Over the cap.' : `Choose whole awards totalling ${required}.`} onClick={() => { send({ type: 'AftermathChoice', choice: { kind: 'cap', pointIds: capPick } }); setCapPick([]); }}>Pay selected ({total}/{decision.cap})</CmdButton>
      </div>
    );
  }

  if (decision.kind === 'sacrifice') {
    return (
      <div className="form">
        <h3>Sacrifice</h3>
        <p>Choose exactly {decision.count} live Situation(s) to sacrifice.</p>
        {decision.situations.map((id: string) => <label key={id} className="check"><input type="checkbox" checked={sacPick.includes(id)} onChange={(e) => setSacPick(e.target.checked ? [...sacPick, id] : sacPick.filter((x) => x !== id))} />{situationName(data, state, id)}</label>)}
        <CmdButton gate={g} extraDisabled={sacPick.length !== decision.count} extraReason={`Choose exactly ${decision.count}.`} onClick={() => { send({ type: 'AftermathChoice', choice: { kind: 'sacrifice', situationIds: sacPick } }); setSacPick([]); }}>Sacrifice selected</CmdButton>
      </div>
    );
  }
  return null;
}
