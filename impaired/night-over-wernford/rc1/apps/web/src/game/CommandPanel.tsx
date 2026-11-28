import { useState } from 'react';
import { isDevMode } from '../api.ts';
import { CmdButton, type PanelProps } from './controls.tsx';
import { makeGate, type LegalDescriptor } from './gate.ts';
import type { AnyState, CardData } from './model.ts';
import { AftermathPanel } from './panels/AftermathPanel.tsx';
import { DawnPanel } from './panels/DawnPanel.tsx';
import { DayPanel } from './panels/DayPanel.tsx';
import { DuskPanel } from './panels/DuskPanel.tsx';
import { NightPanel } from './panels/NightPanel.tsx';
import { SetupPanel } from './panels/SetupPanel.tsx';

export function CommandPanel({ state, legal, seat, send, data, connected, busy = false, dayTarget, setDayTarget }: {
  state: AnyState; legal: LegalDescriptor[] | undefined; seat: string; send: (c: any) => void; data: CardData; connected: boolean;
  /** A command from this seat is in flight: every command control is disabled until the server answers. */
  busy?: boolean;
  dayTarget?: string; setDayTarget?: (id: string) => void;
}) {
  const [concedeConfirm, setConcedeConfirm] = useState(false);
  if (seat !== 'troupe' && seat !== 'world') return <section className="card"><h2>Observer</h2><p className="muted">You are watching this table. Commands are disabled.</p></section>;
  const gate = makeGate(state, seat, legal, connected, busy);
  const props: PanelProps = { state, seat, data, gate, send, legal, dayTarget, setDayTarget };
  const phase = state.phase.kind;
  return (
    <section className="card">
      <h2>Actions</h2>
      <fieldset className="plain" disabled={!connected} aria-disabled={!connected}>
        {!connected && <p className="muted" role="note">Reconnecting… actions are read-only.</p>}
        {connected && busy && <p className="muted" role="note" data-testid="in-flight">Waiting for the server…</p>}
        {phase === 'setup' && <SetupPanel {...props} />}
        {phase === 'dawn' && <DawnPanel {...props} />}
        {phase === 'day' && <DayPanel {...props} />}
        {phase === 'dusk' && <DuskPanel {...props} />}
        {phase === 'night' && <NightPanel {...props} />}
        {phase === 'aftermath' && <AftermathPanel {...props} />}
        {phase === 'ended' && (
          <div className="form">
            <h3>Game over — {state.phase.result?.winner === 'draw' ? 'draw' : state.phase.result?.winner === 'world' ? 'World wins' : state.phase.result?.winner === 'troupe' ? 'Troupe wins' : 'ended'}</h3>
            <p className="muted">Troupe {state.phase.result?.troupeScore ?? 0} — World {state.phase.result?.worldScore ?? 0}{state.phase.result?.reason ? ` · ${state.phase.result.reason}` : ''}</p>
          </div>
        )}
        {phase !== 'ended' && phase !== 'setup' && (
          <div className="row concede">
            <CmdButton gate={gate('ConcedeMatch')} extraDisabled={!concedeConfirm} extraReason="Tick confirm first." onClick={() => send({ type: 'ConcedeMatch' })}>Concede match</CmdButton>
            <label className="check"><input type="checkbox" checked={concedeConfirm} onChange={(e) => setConcedeConfirm(e.target.checked)} /> confirm</label>
          </div>
        )}
      </fieldset>
      {isDevMode() && <AdvancedCommand send={send} />}
    </section>
  );
}

function AdvancedCommand({ send }: { send: (c: any) => void }) {
  const [jsonCmd, setJsonCmd] = useState('');
  return (
    <details><summary>Advanced command</summary>
      <textarea aria-label="JSON command" value={jsonCmd} onChange={(e) => setJsonCmd(e.target.value)} placeholder='{"type":"DayAction","action":{"kind":"SteerSituation","situationId":"s1"}}' />
      <button onClick={() => { try { send(JSON.parse(jsonCmd)); } catch { /* malformed JSON is ignored */ } }}>Send JSON command</button>
    </details>
  );
}
