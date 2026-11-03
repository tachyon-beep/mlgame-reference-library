import { useState } from 'react';
import { CmdButton, GateNote, SituationSelect, type PanelProps } from '../controls.tsx';
import { cardName, liveSituations, recruitProfiles } from '../model.ts';
import type { LegalDescriptor } from '../gate.ts';

export function SetupPanel({ state, seat, data, gate, send, legal }: PanelProps & { legal: LegalDescriptor[] }) {
  const [specProfile, setSpecProfile] = useState('');
  const [specSit, setSpecSit] = useState('');
  const place = gate('PlaceOpeningSpecialist');
  const finish = gate('FinishOpeningPlacement');
  if (seat !== 'world') {
    return <div className="form"><p className="muted">The World is placing up to three opening specialists.</p></div>;
  }
  const descriptor = legal.find((d) => d.commandType === 'PlaceOpeningSpecialist');
  const profiles: string[] = descriptor?.input?.profiles ?? recruitProfiles(data).map((c: any) => c.id);
  const sitIds: string[] = descriptor?.input?.situations ?? liveSituations(state).map((s) => s.id);
  const situations = liveSituations(state).filter((s) => sitIds.includes(s.id));
  const profile = profiles.includes(specProfile) ? specProfile : profiles[0] ?? '';
  const sitId = situations.some((s) => s.id === specSit) ? specSit : situations[0]?.id ?? '';
  const left = state.pending?.setup?.placementsLeft ?? 0;
  return (
    <div className="form">
      <p className="muted">Place up to three opening specialists ({left} left), then finish placement. A face-down profile stays private.</p>
      <select aria-label="Opening specialist profile" value={profile} onChange={(e) => setSpecProfile(e.target.value)}>{profiles.map((p) => <option key={p} value={p}>{cardName(data, p)}</option>)}</select>
      <SituationSelect state={state} data={data} situations={situations} label="Opening specialist Situation" value={sitId} onChange={setSpecSit} />
      <div className="row">
        <CmdButton gate={place} extraDisabled={!profile || !sitId} onClick={() => send({ type: 'PlaceOpeningSpecialist', situationId: sitId, profileId: profile, face: 'down' })}>Place face down</CmdButton>
        <CmdButton gate={place} extraDisabled={!profile || !sitId} onClick={() => send({ type: 'PlaceOpeningSpecialist', situationId: sitId, profileId: profile, face: 'up' })}>Place face up</CmdButton>
        <CmdButton className="primary" gate={finish} onClick={() => send({ type: 'FinishOpeningPlacement' })}>Finish placement</CmdButton>
      </div>
      <GateNote gate={place} />
    </div>
  );
}
