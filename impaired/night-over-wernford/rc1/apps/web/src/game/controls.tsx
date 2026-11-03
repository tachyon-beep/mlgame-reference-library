import { useId, useState, type ReactNode } from 'react';
import type { Gate, GateFn, LegalDescriptor } from './gate.ts';
import { intelItemsAt, liveSituations, resolveSituationId, situationLabel, type AnyState, type CardData } from './model.ts';

/** Reasons already shown once for the whole panel (turn, connection, in-flight); not repeated beside every button. */
const GLOBAL_REASONS = [/^Wait for your turn/, /^Not your turn/, /^Reconnecting/, /^Waiting for the server/, /^Observers cannot act/];

/**
 * A command button whose enabled state and reason come from a Gate. A disabled button keeps its
 * reason as a tooltip and, for touch and screen-reader users, as visible inline text linked by
 * `aria-describedby` (ux-spec §21 "reason in tooltip + inline text").
 */
export function CmdButton({ gate, extraDisabled, extraReason, onClick, children, className }: {
  gate: Gate; extraDisabled?: boolean; extraReason?: string; onClick: () => void; children: ReactNode; className?: string;
}) {
  const id = useId();
  const disabled = !gate.enabled || Boolean(extraDisabled);
  const reason = !gate.enabled ? gate.reason : extraDisabled ? extraReason : undefined;
  const inline = disabled && reason && !GLOBAL_REASONS.some((r) => r.test(reason));
  return <>
    <button className={className} disabled={disabled} title={reason} data-reason={reason} aria-describedby={inline ? id : undefined} onClick={onClick}>{children}</button>
    {inline && <span id={id} className="muted why">{reason}</span>}
  </>;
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

/** Live Situation picker labelled with printed names; `allowed` (from the engine's enumerated payloads) disables the rest. */
export function SituationSelect({ state, data, value, onChange, label, situations, placeholder, allowed }: {
  state: AnyState; data: CardData; value: string; onChange: (id: string) => void; label: string; situations?: any[]; placeholder?: string; allowed?: Set<string>;
}) {
  const list = situations ?? liveSituations(state);
  return (
    <select aria-label={label} value={value} onChange={(e) => onChange(e.target.value)}>
      {placeholder !== undefined && <option value="">{placeholder}</option>}
      {list.map((s: any) => { const ok = !allowed || allowed.has(s.id); return <option key={s.id} value={s.id} disabled={!ok}>{situationLabel(data, state, s)}{ok ? '' : ' — not legal'}</option>; })}
    </select>
  );
}

/** `disabled` for a picker option the engine's enumerated payloads exclude (undefined set = no information). */
export const notLegal = (allowed: Set<string> | undefined, value: string) => Boolean(allowed && !allowed.has(value));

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
