import { useState, type ReactNode } from 'react';
import { CmdButton, IntelSpender, SituationSelect, notLegal, type PanelProps } from '../controls.tsx';
import { legalValues } from '../gate.ts';
import {
  CAPS, attachmentHosts, cardName, dayPlanNeeds, dispersableTargets, emptyHoldingZones, emptyPowerSlots, enhanceTargets,
  faceDownItemsAt, liveSituations, myPreparedPlans, pieceName, planKey, planLabel, recruitProfiles,
  recruitSituations, resolveSituationId, situationName,
} from '../model.ts';

const day = (kind: string) => `DayAction:${kind}`;

export function DayPanel(props: PanelProps) {
  const { state, seat, data, gate, send } = props;
  const [localSit, setLocalSit] = useState('');
  const actionSit = props.dayTarget ?? localSit;
  const setActionSit = props.setDayTarget ?? setLocalSit;
  const sitId = resolveSituationId(state, actionSit);
  const act = (action: any) => send({ type: 'DayAction', action });
  const isActive = state.activeSeat === seat;
  const left = state.phase.actionsLeft?.[seat] ?? 0;
  const myHand: string[] = state.players[seat]?.hand ?? [];
  return (
    <fieldset className="form" disabled={!isActive}>
      <p className="muted">{isActive ? `Your turn — one action or pass (${left} action${left === 1 ? '' : 's'} left).` : 'Waiting for the other player…'}</p>
      <div className="row">
        <CmdButton gate={gate('Pass')} onClick={() => send({ type: 'Pass' })}>Pass</CmdButton>
        <CmdButton gate={gate(day('GainSupplies'))} onClick={() => act({ kind: 'GainSupplies' })}>Gain Supplies</CmdButton>
        <CmdButton gate={gate(day('DrawCard'))} onClick={() => act({ kind: 'DrawCard' })}>Draw card</CmdButton>
      </div>
      <SituationSelect state={state} data={data} label="Target Situation" value={sitId} onChange={setActionSit} />
      <p className="muted handhint">{myHand.length ? `To play, prepare or deploy a card, choose it in your hand (${myHand.length} card${myHand.length === 1 ? '' : 's'}).` : 'No cards in hand.'}</p>
      <h3>Other Day actions</h3>
      {seat === 'world' ? <WorldActions {...props} sitId={sitId} /> : <TroupeActions {...props} sitId={sitId} />}
      <ReclaimRow {...props} />
    </fieldset>
  );
}

/** The Day actions for one hand card (Prepare / Play / Deploy), shown in the card's zoom. Returns null when the card has none. */
export function HandCardActions({ state, seat, data, gate, send, legal, cardId, index, defaultSituationId }: PanelProps & { cardId: string; index: number; defaultSituationId: string }) {
  const def = data.byId[cardId];
  const windowKind = def?.window?.kind;
  const family = def?.family;
  const [sit, setSit] = useState('');
  const [host, setHost] = useState('');
  const [powerFace, setPowerFace] = useState<'up' | 'down'>('up');
  const act = (action: any) => send({ type: 'DayAction', action });
  let controls: ReactNode = null;
  if (windowKind === 'dayOnly' || windowKind === 'dayAction') {
    controls = <DayPlanComposer state={state} seat={seat} data={data} gate={gate} send={send} cardId={cardId} index={index} />;
  } else if (family === 'tool') {
    controls = <CmdButton gate={gate(day('DeployCard'), cardId)} onClick={() => act({ kind: 'DeployCard', cardId })}>Deploy tool</CmdButton>;
  } else if (family === 'worldPower') {
    // Powers are Deployed from hand (manual ch. 3 Deploy, ch. 7), even though they print an intervention window.
    const slots = liveSituations(state).filter((s) => !s.zone.powerSlot || (s.zone.powerSlot.isToken && s.zone.powerSlot.controller === seat && s.zone.powerSlot.rulesName === def?.rulesName));
    const deployAt = legalValues(legal, day('DeployCard'), 'situationId', { cardId });
    const ok = (id: string) => !notLegal(deployAt, id);
    const sitId = slots.some((s) => s.id === sit) ? sit : slots.some((s) => s.id === defaultSituationId && ok(s.id)) ? defaultSituationId : (slots.find((s) => ok(s.id)) ?? slots[0])?.id ?? '';
    controls = <>
      <label className="field"><span>Deploy at (empty power slot)</span><SituationSelect state={state} data={data} situations={slots} allowed={deployAt} label={`Deploy ${cardName(data, cardId)} at`} value={sitId} onChange={setSit} /></label>
      {/* A World power Deployed from hand may enter face down (manual ch. 9); its identity stays private. */}
      <label className="field"><span>Face</span><select aria-label={`Deploy ${cardName(data, cardId)} face`} value={powerFace} onChange={(e) => setPowerFace(e.target.value as 'up' | 'down')}><option value="up">face up</option><option value="down">face down (hidden)</option></select></label>
      <CmdButton gate={gate(day('DeployCard'), cardId, { cardId, situationId: sitId, faceDown: powerFace === 'down' ? true : undefined })} extraDisabled={!sitId} extraReason="No free power slot." onClick={() => act({ kind: 'DeployCard', cardId, situationId: sitId, ...(powerFace === 'down' ? { faceDown: true } : {}) })}>Deploy power</CmdButton>
    </>;
  } else if (family === 'attachedPermanent') {
    const hostIds = legalValues(legal, day('DeployCard'), 'targetId', { cardId });
    const hosts = attachmentHosts(data, state, def).filter((h) => !notLegal(hostIds, h.id));
    const hostId = hosts.some((h) => h.id === host) ? host : '';
    controls = <>
      <label className="field"><span>Host</span><select aria-label={`Host for ${cardName(data, cardId)}`} value={hostId} onChange={(e) => setHost(e.target.value)}>
        <option value="">host ({String(def?.host ?? 'choose')})…</option>
        {hosts.map((h) => <option key={h.id} value={h.id}>{h.name}</option>)}
      </select></label>
      <CmdButton gate={gate(day('DeployCard'), cardId, { cardId, targetId: hostId })} extraDisabled={!hostId} extraReason="Choose a host." onClick={() => act({ kind: 'DeployCard', cardId, targetId: hostId })}>Deploy attachment</CmdButton>
    </>;
  } else if (windowKind === 'reply' || windowKind === 'intervention') {
    const sitId = resolveSituationId(state, sit, defaultSituationId);
    const prepareAt = legalValues(legal, day('PreparePlan'), 'situationId', { cardId });
    controls = <>
      <label className="field"><span>Prepare at Situation</span><SituationSelect state={state} data={data} allowed={prepareAt} label={`Prepare ${cardName(data, cardId)} at`} value={sitId} onChange={setSit} /></label>
      <CmdButton gate={gate(day('PreparePlan'), cardId, { cardId, situationId: sitId })} extraDisabled={!sitId} extraReason="Choose a Situation." onClick={() => act({ kind: 'PreparePlan', cardId, situationId: sitId })}>Prepare here</CmdButton>
    </>;
  }
  if (!controls) return null;
  return <div className="row composer">{controls}</div>;
}

/** Builds PlayDayPlan `choices` from the card's printed primitives instead of guessing first options. */
function DayPlanComposer({ state, seat, data, gate, send, cardId, index }: PanelProps & { cardId: string; index: number }) {
  const card = data.byId[cardId];
  const needs = dayPlanNeeds(card);
  const [holdingName, setHoldingName] = useState('');
  const [zone, setZone] = useState('');
  const [mode, setMode] = useState('');
  const [holdingId, setHoldingId] = useState('');
  const [discardHoldingId, setDiscardHoldingId] = useState('');
  const [capability, setCapability] = useState('');
  const [discards, setDiscards] = useState<number[]>([]);
  const [reveals, setReveals] = useState<string[]>([]);
  const [powerId, setPowerId] = useState('');
  const [planId, setPlanId] = useState('');
  const [dest, setDest] = useState('');
  const hand: string[] = state.players[seat]?.hand ?? [];
  const holdings: any[] = state.covenant?.holdings ?? [];
  const enhances = mode === 'enhance' || (!mode && needs.mode && holdings.some((h) => h.controller === seat && h.rulesName === needs.createHoldingName));
  const replaceHolding = seat === 'troupe' && needs.gainsCovenantHolding && !enhances && holdings.length >= 4;
  const holdingTargets = enhanceTargets(data, state, card, seat);
  const revealItems = liveSituations(state).flatMap((s) => faceDownItemsAt(state, s.id, seat).map((i) => ({ ...i, name: `${i.name} at ${situationName(data, state, s.id)}` })));
  const worldPowers = liveSituations(state).flatMap((s) => s.zone.powerSlot?.controller === 'world' ? [{ ...s.zone.powerSlot, situationId: s.id }] : []);
  const troupePlans = (state.players.troupe.preparedPlans ?? []).filter((p: any) => p.mode === 'placed');

  const choices: Record<string, unknown> = {};
  const missing: string[] = [];
  if (needs.holdingNames) { if (holdingName) choices.holdingName = holdingName; else missing.push('holding'); }
  if (needs.holdingZone && mode !== 'enhance') { if (zone) choices.situationId = zone; else missing.push('zone'); }
  if (needs.mode && mode) choices.mode = mode;
  if (replaceHolding) {
    if (holdings.some((h) => h.id === discardHoldingId && h.controller === seat)) choices.discardHoldingId = discardHoldingId;
    else if (discardHoldingId) missing.push('holding to replace');
  }
  if (needs.enhanceHolding) { if (holdingId) choices.holdingId = holdingId; else missing.push('holding to enhance'); }
  if (needs.enhanceCapabilities?.length && (needs.enhanceHolding || mode === 'enhance')) {
    if (capability) choices.capability = capability; else if (needs.enhanceCapabilities.length > 1) missing.push('capability');
  }
  if (needs.discardCount) {
    if (discards.length === needs.discardCount) choices.discardCardIds = discards.map((i) => hand[i]);
    else missing.push(`${needs.discardCount} discard(s)`);
  }
  if (needs.revealCount) {
    const picked = reveals.slice(0, needs.revealCount).filter(Boolean);
    if (picked.length === needs.revealCount && new Set(picked).size === picked.length) choices.targetIds = picked; else missing.push(`${needs.revealCount} face-down item(s)`);
  }
  if (needs.movePower) { if (powerId && dest) { choices.powerId = powerId; choices.situationId = dest; } else missing.push('power and destination'); }
  if (needs.movePlan) { if (planId && dest) { choices.planId = planId; choices.situationId = dest; } else missing.push('Plan and destination'); }

  return (
    <span className="row composer">
      {needs.mode && <select aria-label={`${card?.rulesName} mode`} value={mode} onChange={(e) => setMode(e.target.value)}><option value="">create or enhance (auto)</option><option value="create">create</option><option value="enhance">enhance</option></select>}
      {needs.holdingNames && <select aria-label={`${card?.rulesName} holding`} value={holdingName} onChange={(e) => setHoldingName(e.target.value)}><option value="">holding…</option>{needs.holdingNames.map((n) => <option key={n} value={n}>{n}</option>)}</select>}
      {replaceHolding && <label>Optional holding to replace<select aria-label={`${card?.rulesName} replace holding`} value={discardHoldingId} onChange={(e) => setDiscardHoldingId(e.target.value)}><option value="">keep current holdings (decline new holding)</option>{holdings.filter((h) => h.controller === seat).map((h) => <option key={h.id} value={h.id}>{h.rulesName}</option>)}</select></label>}
      {needs.holdingZone && mode !== 'enhance' && <SituationSelect state={state} data={data} situations={emptyHoldingZones(state)} label={`${card?.rulesName} zone`} value={zone} onChange={setZone} placeholder="empty holding slot…" />}
      {needs.enhanceHolding && <select aria-label={`${card?.rulesName} target holding`} value={holdingId} onChange={(e) => setHoldingId(e.target.value)}><option value="">holding to enhance…</option>{holdingTargets.map((h) => <option key={h.id} value={h.id}>{h.name}</option>)}</select>}
      {needs.enhanceCapabilities && needs.enhanceCapabilities.length > 1 && (needs.enhanceHolding || mode === 'enhance') && <select aria-label={`${card?.rulesName} capability`} value={capability} onChange={(e) => setCapability(e.target.value)}><option value="">capability…</option>{needs.enhanceCapabilities.map((c) => <option key={c} value={c}>{c}</option>)}</select>}
      {needs.discardCount && <span className="checks" aria-label={`${card?.rulesName} discards`}>{hand.map((c, i) => i === index ? null : <label key={`${c}-${i}`} className="check"><input type="checkbox" checked={discards.includes(i)} onChange={(e) => setDiscards(e.target.checked ? [...discards, i] : discards.filter((x) => x !== i))} />discard {cardName(data, c)}</label>)}</span>}
      {needs.revealCount && Array.from({ length: needs.revealCount }, (_, k) => (
        <select key={k} aria-label={`${card?.rulesName} reveal ${k + 1}`} value={reveals[k] ?? ''} onChange={(e) => { const next = [...reveals]; next[k] = e.target.value; setReveals(next); }}>
          <option value="">face-down item {k + 1}…</option>
          {revealItems.map((i) => <option key={i.id} value={i.id}>{i.name}</option>)}
        </select>
      ))}
      {needs.movePower && <select aria-label={`${card?.rulesName} power`} value={powerId} onChange={(e) => setPowerId(e.target.value)}><option value="">power in play…</option>{worldPowers.map((p: any) => <option key={p.id} value={p.id}>{pieceName(p)} at {situationName(data, state, p.situationId)}</option>)}</select>}
      {needs.movePlan && <select aria-label={`${card?.rulesName} Plan`} value={planId} onChange={(e) => setPlanId(e.target.value)}><option value="">prepared Plan…</option>{troupePlans.map((p: any) => <option key={planKey(p)} value={planKey(p)}>{planLabel(data, state, p)}</option>)}</select>}
      {(needs.movePower || needs.movePlan) && <SituationSelect state={state} data={data} situations={needs.movePower ? emptyPowerSlots(state) : liveSituations(state)} label={`${card?.rulesName} destination`} value={dest} onChange={setDest} placeholder="destination…" />}
      <CmdButton gate={gate('DayAction:PlayDayPlan', cardId)} extraDisabled={missing.length > 0} extraReason={`Choose: ${missing.join(', ')}`} onClick={() => send({ type: 'DayAction', action: { kind: 'PlayDayPlan', cardId, choices } })}>Play</CmdButton>
    </span>
  );
}

function WorldActions({ state, data, gate, send, legal, sitId }: PanelProps & { sitId: string }) {
  const act = (action: any) => send({ type: 'DayAction', action });
  const [queuePick, setQueuePick] = useState('');
  const [sealStagePick, setSealStage] = useState<'approach' | 'undertaking' | 'securing'>('approach');
  const [sealRoutePick, setSealRoute] = useState<'A' | 'B'>('B');
  const [relocatePiece, setRelocatePiece] = useState('');
  const [relocateDest, setRelocateDest] = useState('');
  const [worldHolding, setWorldHolding] = useState('');
  const [hireCap, setHireCap] = useState('lore');
  const [profile, setProfile] = useState('');
  const [recruitSit, setRecruitSit] = useState('');
  const [recruitFace, setRecruitFace] = useState<'down' | 'up'>('down');
  const queue: string[] = state.queue.slice(0, 2);
  const queueId = queue.includes(queuePick) ? queuePick : queue[0] ?? '';
  const relocatables = [
    ...liveSituations(state).flatMap((s) => [...(s.zone.powerSlot?.controller === 'world' ? [s.zone.powerSlot] : []), ...s.zone.support.filter((r: any) => r.controller === 'world' && r.kind === 'specialist')].map((r: any) => ({ ...r, at: s.id }))),
    ...(state.reserve ?? []).filter((r: any) => r.kind === 'power' || r.kind === 'specialist').map((r: any) => ({ ...r, at: null })),
  ];
  const worldHoldings = liveSituations(state).flatMap((s) => s.zone.holding?.controller === 'world' ? [{ ...s.zone.holding, situationId: s.id }] : []);
  const holdingId = worldHoldings.some((h) => h.id === worldHolding) ? worldHolding : worldHoldings[0]?.id ?? '';
  const holdingCard = data.byId[worldHoldings.find((h) => h.id === holdingId)?.definitionId ?? ''];
  const recruitSits = recruitSituations(state);
  const rSit = recruitSits.some((s) => s.id === recruitSit) ? recruitSit : recruitSits.some((s) => s.id === sitId) ? sitId : recruitSits[0]?.id ?? '';
  const profiles = recruitProfiles(data);
  // A pick the engine would reject falls back to the first legal value (never a dead default).
  const sealStages = legalValues(legal, day('SealRoute'), 'stage', { situationId: sitId });
  const sealStage = notLegal(sealStages, sealStagePick) ? (['approach', 'undertaking', 'securing'] as const).find((st) => !notLegal(sealStages, st)) ?? sealStagePick : sealStagePick;
  const sealRoutes = legalValues(legal, day('SealRoute'), 'route', { situationId: sitId, stage: sealStage });
  const sealRoute = notLegal(sealRoutes, sealRoutePick) ? (['B', 'A'] as const).find((r) => !notLegal(sealRoutes, r)) ?? sealRoutePick : sealRoutePick;
  const relocateDests = relocatePiece ? legalValues(legal, day('RelocatePiece'), 'destinationSituationId', { pieceId: relocatePiece }) : undefined;
  const recruitProfilesOk = rSit ? legalValues(legal, day('RecruitSpecialist'), 'profileId', { situationId: rSit }) : undefined;
  const recruitSitsOk = legalValues(legal, day('RecruitSpecialist'), 'situationId');
  const queueOk = legalValues(legal, day('IntroduceSituation'), 'queueCardId');
  const powers = [...liveSituations(state).flatMap((s) => s.zone.powerSlot ? [{ ...s.zone.powerSlot, at: s.id }] : []), ...(state.reserve ?? []).filter((r: any) => r.kind === 'power').map((r: any) => ({ ...r, at: null }))];
  return (
    <div className="form">
      <div className="row">
        <CmdButton gate={gate(day('SteerSituation'), undefined, { situationId: sitId })} onClick={() => act({ kind: 'SteerSituation', situationId: sitId })}>Steer here</CmdButton>
        <select aria-label="Introduce Situation" value={queueId} onChange={(e) => setQueuePick(e.target.value)}>
          {queue.map((id) => <option key={id} value={id} disabled={notLegal(queueOk, id)}>{cardName(data, id)}</option>)}
        </select>
        <CmdButton gate={gate(day('IntroduceSituation'), undefined, { queueCardId: queueId })} extraDisabled={!queueId} onClick={() => act({ kind: 'IntroduceSituation', queueCardId: queueId })}>Introduce</CmdButton>
      </div>
      <div className="row">
        <select aria-label="Seal stage" value={sealStage} onChange={(e) => setSealStage(e.target.value as any)}>{(['approach', 'undertaking', 'securing'] as const).map((st) => <option key={st} value={st} disabled={notLegal(sealStages, st)}>{st[0]!.toUpperCase() + st.slice(1)}{notLegal(sealStages, st) ? ' — not sealable' : ''}</option>)}</select>
        <select aria-label="Seal route" value={sealRoute} onChange={(e) => setSealRoute(e.target.value as any)}>{(['A', 'B'] as const).map((r) => <option key={r} value={r} disabled={notLegal(sealRoutes, r)}>Route {r}</option>)}</select>
        <CmdButton gate={gate(day('SealRoute'), undefined, { situationId: sitId, stage: sealStage, route: sealRoute })} onClick={() => act({ kind: 'SealRoute', situationId: sitId, stage: sealStage, route: sealRoute })}>Seal route</CmdButton>
      </div>
      {relocatables.length > 0 && (
        <div className="row">
          <select aria-label="Relocate piece" value={relocatePiece} onChange={(e) => setRelocatePiece(e.target.value)}>
            <option value="">power/specialist…</option>
            {relocatables.map((r: any) => <option key={r.id} value={r.id}>{pieceName(r)}{r.face === 'down' ? ' (face down)' : ''} — {r.at ? situationName(data, state, r.at) : 'reserve'}</option>)}
          </select>
          <SituationSelect state={state} data={data} allowed={relocateDests} label="Relocate destination" value={relocateDest} onChange={setRelocateDest} placeholder="destination…" />
          <CmdButton gate={gate(day('RelocatePiece'), relocatePiece || undefined, { pieceId: relocatePiece, destinationSituationId: relocateDest })} extraDisabled={!relocatePiece || !relocateDest} extraReason="Choose a piece and destination." onClick={() => act({ kind: 'RelocatePiece', pieceId: relocatePiece, destinationSituationId: relocateDest })}>Relocate</CmdButton>
        </div>
      )}
      {worldHoldings.length > 0 && (
        <div className="row">
          <select aria-label="World holding" value={holdingId} onChange={(e) => setWorldHolding(e.target.value)}>
            {worldHoldings.map((h: any) => <option key={h.id} value={h.id}>{h.rulesName} — {situationName(data, state, h.situationId)}</option>)}
          </select>
          {holdingCard?.grogProfile?.capabilityChoice && <select aria-label="Hire capability" value={hireCap} onChange={(e) => setHireCap(e.target.value)}>{CAPS.map((c) => <option key={c} value={c}>{c}</option>)}</select>}
          <CmdButton gate={gate(day('HireGrog'), holdingId)} onClick={() => act({ kind: 'HireGrog', holdingId, ...(holdingCard?.grogProfile?.capabilityChoice ? { choices: { capability: hireCap } } : {}) })}>World Hire</CmdButton>
        </div>
      )}
      <div className="row">
        <SituationSelect state={state} data={data} situations={recruitSits} allowed={recruitSitsOk} label="Recruit at" value={rSit} onChange={setRecruitSit} placeholder={recruitSits.length ? undefined : 'no World holding with a free place'} />
        <select aria-label="Recruit profile" value={profile} onChange={(e) => setProfile(e.target.value)}><option value="">specialist…</option>{profiles.map((c: any) => <option key={c.id} value={c.id} disabled={notLegal(recruitProfilesOk, c.id)}>{c.rulesName}</option>)}</select>
        <select aria-label="Recruit face" value={recruitFace} onChange={(e) => setRecruitFace(e.target.value as 'down' | 'up')}><option value="down">face down (hidden)</option><option value="up">face up</option></select>
        <CmdButton gate={gate(day('RecruitSpecialist'), undefined, { situationId: rSit, profileId: profile })} extraDisabled={!profile || !rSit} extraReason={!rSit ? 'Recruit needs a World holding with a free support place.' : 'Choose a profile.'} onClick={() => act({ kind: 'RecruitSpecialist', situationId: rSit, profileId: profile, faceDown: recruitFace === 'down' })}>Recruit</CmdButton>
      </div>
      {powers.length > 0 && (
        <details><summary>Contain / Demobilise</summary>
          <div className="row">{powers.map((p: any) => <span key={p.id}>
            <CmdButton gate={gate(day('ContainPower'), undefined, { powerId: p.id })} extraDisabled={!(p.strain > 0)} extraReason="No Strain to contain." onClick={() => act({ kind: 'ContainPower', powerId: p.id })}>Contain {pieceName(p)}</CmdButton>
            <CmdButton gate={gate(day('DemobilisePower'), undefined, { powerId: p.id })} extraDisabled={(p.strain ?? 0) !== 0} extraReason="Only at Strain 0." onClick={() => act({ kind: 'DemobilisePower', powerId: p.id })}>Demobilise {pieceName(p)}</CmdButton>
          </span>)}</div>
        </details>
      )}
    </div>
  );
}

function TroupeActions(props: PanelProps & { sitId: string }) {
  const { state, data, gate, send, legal, sitId } = props;
  const act = (action: any) => send({ type: 'DayAction', action });
  const [person, setPerson] = useState('');
  const [reconMode, setReconMode] = useState<'intel' | 'reveal'>('intel');
  const [revealItem, setRevealItem] = useState('');
  const [disperseTarget, setDisperseTarget] = useState('');
  const [hireCap, setHireCap] = useState('lore');
  const creatures: any[] = state.players.troupe.creatures ?? [];
  const personRef = creatures.find((c) => c.id === person);
  const revealItems = faceDownItemsAt(state, sitId, 'troupe');
  const reveal = revealItems.some((i) => i.id === revealItem) ? revealItem : '';
  const groups = dispersableTargets(data, state);
  const disperse = groups.some((g) => g.items.some((i) => i.id === disperseTarget)) ? disperseTarget : '';
  const held: any[] = state.covenant?.holdings ?? [];
  const needsEffort = !personRef || (personRef.effort ?? 0) < 1;
  return (
    <div className="form">
      <div className="row">
        <select aria-label="Day person" value={person} onChange={(e) => setPerson(e.target.value)}><option value="">person…</option>{creatures.map((c) => <option key={c.id} value={c.id}>{c.rulesName} (effort {c.effort ?? 0})</option>)}</select>
        <CmdButton gate={gate(day('Rest'), undefined, { creatureId: person })} extraDisabled={!person} extraReason="Choose a person." onClick={() => act({ kind: 'Rest', creatureId: person })}>Rest</CmdButton>
        <CmdButton gate={gate(day('Distil'), undefined, { creatureId: person })} extraDisabled={needsEffort} extraReason="Choose a person with effort." onClick={() => act({ kind: 'Distil', creatureId: person })}>Distil</CmdButton>
      </div>
      <div className="row">
        <select aria-label="Reconnoitre mode" value={reconMode} onChange={(e) => setReconMode(e.target.value as 'intel' | 'reveal')}><option value="intel">gain Intel</option><option value="reveal">reveal a face-down item</option></select>
        {reconMode === 'reveal' && <select aria-label="Reconnoitre reveal target" value={reveal} onChange={(e) => setRevealItem(e.target.value)}><option value="">{revealItems.length ? 'face-down item here…' : 'nothing face down here'}</option>{revealItems.map((i) => <option key={i.id} value={i.id}>{i.name}</option>)}</select>}
        <CmdButton gate={gate(day('Reconnoitre'), undefined, { creatureId: person, situationId: sitId, mode: reconMode })} extraDisabled={needsEffort || (reconMode === 'reveal' && !reveal)} extraReason={needsEffort ? 'Choose a person with effort.' : 'Choose an item to reveal.'} onClick={() => act({ kind: 'Reconnoitre', creatureId: person, situationId: sitId, mode: reconMode, ...(reconMode === 'reveal' ? { itemId: reveal } : {}) })}>Reconnoitre</CmdButton>
      </div>
      <div className="row">
        <select aria-label="Disperse target" value={disperse} onChange={(e) => setDisperseTarget(e.target.value)}>
          <option value="">{groups.length ? 'World piece…' : 'no World piece to disperse'}</option>
          {groups.map((g) => <optgroup key={g.situationId} label={g.label}>{g.items.map((i) => <option key={i.id} value={i.id}>{i.name}</option>)}</optgroup>)}
        </select>
        <CmdButton gate={gate(day('Disperse'), undefined, { creatureId: person, targetId: disperse })} extraDisabled={needsEffort || !disperse} extraReason={needsEffort ? 'Choose a person with effort.' : 'Choose a World piece.'} onClick={() => act({ kind: 'Disperse', creatureId: person, targetId: disperse })}>Disperse</CmdButton>
      </div>
      {held.length > 0 && (
        <div className="row">
          {held.some((h) => data.byId[h.definitionId]?.grogProfile?.capabilityChoice) && <select aria-label="Hire capability" value={hireCap} onChange={(e) => setHireCap(e.target.value)}>{CAPS.map((c) => <option key={c} value={c}>{c}</option>)}</select>}
          {held.map((h: any) => <CmdButton key={h.id} gate={gate(day('HireGrog'), h.id)} onClick={() => act({ kind: 'HireGrog', holdingId: h.id, ...(data.byId[h.definitionId]?.grogProfile?.capabilityChoice ? { choices: { capability: hireCap } } : {}) })}>Hire at {h.rulesName}</CmdButton>)}
        </div>
      )}
      <IntelSpender {...props} defaultSituationId={sitId} />
    </div>
  );
}

function ReclaimRow({ state, seat, data, gate, send }: PanelProps) {
  const [pick, setPick] = useState('');
  const plans = myPreparedPlans(state, seat);
  if (!plans.length) return null;
  const value = plans.some((p: any) => planKey(p) === pick) ? pick : '';
  return (
    <div className="row">
      <select aria-label="Reclaim Plan" value={value} onChange={(e) => setPick(e.target.value)}>
        <option value="">prepared Plan…</option>
        {plans.map((p: any) => <option key={planKey(p)} value={planKey(p)}>{planLabel(data, state, p)}</option>)}
      </select>
      <CmdButton gate={gate(day('ReclaimPlan'), value || undefined)} extraDisabled={!value} extraReason="Choose a Plan." onClick={() => send({ type: 'DayAction', action: { kind: 'ReclaimPlan', planId: value } })}>Reclaim Plan</CmdButton>
    </div>
  );
}
