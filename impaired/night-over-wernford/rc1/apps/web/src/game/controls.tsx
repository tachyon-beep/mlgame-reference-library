import { useState, type ReactNode } from 'react';
import type { Gate, GateFn, LegalDescriptor } from './gate.ts';
import { intelItemsAt, liveSituations, resolveSituationId, situationLabel, type AnyState, type CardData } from './model.ts';

/** A command button whose enabled state and reason come from a Gate. */
export function CmdButton({ gate, extraDisabled, extraReason, onClick, children, className }: {
  gate: Gate; extraDisabled?: boolean; extraReason?: string; onClick: () => void; children: ReactNode; className?: string;
}) {
  const disabled = !gate.enabled || Boolean(extraDisabled);
  const reason = !gate.enabled ? gate.reason : extraDisabled ? extraReason : undefined;
  return <button className={className} disabled={disabled} title={reason} data-reason={reason} onClick={onClick}>{children}</button>;
}

/** A short visible note explaining why a section's controls are unavailable. */
export function GateNote({ gate }: { gate: Gate }) {
  if (gate.enabled || !gate.reason) return null;
  return <p className="muted gatenote">{gate.reason}</p>;
}

export interface PanelProps {
  state: AnyState;
  seat: 'troupe' | 'world';
  data: CardData;
  gate: GateFn;
  send: (command: any) => void;
  /** The seat's legal descriptors (undefined when the server sent none). */
  legal?: LegalDescriptor[];
  /** Day target Situation shared by the Actions panel and the hand-card zoom (one choice, two places). */
  dayTarget?: string;
  setDayTarget?: (id: string) => void;
}

/** Live Situation picker labelled with printed names. */
export function SituationSelect({ state, data, value, onChange, label, situations, placeholder }: {
  state: AnyState; data: CardData; value: string; onChange: (id: string) => void; label: string; situations?: any[]; placeholder?: string;
}) {
  const list = situations ?? liveSituations(state);
  return (
    <select aria-label={label} value={value} onChange={(e) => onChange(e.target.value)}>
      {placeholder !== undefined && <option value="">{placeholder}</option>}
      {list.map((s: any) => <option key={s.id} value={s.id}>{situationLabel(data, state, s)}</option>)}
    </select>
  );
}

/** Spend one Intel to reveal a face-down item: Day (own turn), Dusk Intel step, Night step 1b. */
export function IntelSpender({ state, data, gate, send, defaultSituationId }: PanelProps & { defaultSituationId?: string }) {
  const [intelSit, setIntelSit] = useState('');
  const [intelItem, setIntelItem] = useState('');
  const intel: Record<string, number> = state.players.troupe.resources?.intelBySituation ?? {};
  if (!Object.values(intel).some((n) => n > 0)) return null;
  const withIntel = liveSituations(state).filter((s) => (intel[s.id] ?? 0) > 0);
  const sitId = resolveSituationId({ situations: withIntel }, intelSit, defaultSituationId);
  const items = sitId ? intelItemsAt(data, state, sitId) : [];
  const item = items.some((i) => i.id === intelItem) ? intelItem : '';
  return (
    <div className="row">
      <select aria-label="Intel Situation" value={sitId} onChange={(e) => { setIntelSit(e.target.value); setIntelItem(''); }}>
        {withIntel.map((s: any) => <option key={s.id} value={s.id}>{situationLabel(data, state, s)} ({intel[s.id] ?? 0} Intel)</option>)}
      </select>
      <select aria-label="Intel target" value={item} onChange={(e) => setIntelItem(e.target.value)}>
        <option value="">{items.length ? 'face-down item…' : 'nothing face down here'}</option>
        {items.map((i) => <option key={i.id} value={i.id}>{i.name}</option>)}
      </select>
      <CmdButton gate={gate('SpendIntel')} extraDisabled={!item || !sitId} extraReason="Choose a face-down item." onClick={() => { send({ type: 'SpendIntel', situationId: sitId, itemId: item }); setIntelItem(''); }}>Spend Intel</CmdButton>
    </div>
  );
}
