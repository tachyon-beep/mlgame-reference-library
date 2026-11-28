import { useState } from 'react';
import { CmdButton, GateNote, IntelSpender, SituationSelect, notLegal, type PanelProps } from '../controls.tsx';
import { legalInput, legalValues } from '../gate.ts';
import {
  CAPS, allocationExternals, attemptReplyOptions, cardName, carriedSourceCapabilities, faceDownItemsAt, liveSituations, nightActionReplyOptions, pieceName,
  planKey, printedCapabilities, routeCapabilities, situationName, stunTargets, zonePieces, carriedMatchingSources, situationKeywords,
  nightCommittedPeople, nightLeaders, reconnoitrePeople, type NightPerson,
} from '../model.ts';

/** Leader-capability picker value for a leader who contributes nothing (manual ch. 5). */
const LEADER_NOTHING = '__nothing__';

export function NightPanel(props: PanelProps) {
  const { state } = props;
  const attempt = state.pending?.attempt;
  if (attempt) return <AttemptPanel {...props} />;
  if (state.pending?.nightAction) return <NightActionReply {...props} />;
  return <NightDeclaration {...props} />;
}

function committedOf(state: any): any[] {
  return (state.night?.party ?? []).map((id: string) => state.players.troupe.creatures.find((c: any) => c.id === id)).filter(Boolean);
}

function NightDeclaration({ state, seat, data, gate, send, legal }: PanelProps) {
  const [routePick, setRoute] = useState<'A' | 'B'>('A');
  const [leaderPick, setLeader] = useState('');
  const [personPick, setPerson] = useState('');
  const [reconPick, setRecon] = useState('');
  const [anchorTarget, setAnchorTarget] = useState('');
  const [pairA, setPairA] = useState('');
  const [pairB, setPairB] = useState('');
  const [reconMode, setReconMode] = useState<'intel' | 'reveal'>('intel');
  const [revealItem, setRevealItem] = useState('');
  const activeSit = state.situations.find((s: any) => s.id === state.night?.targetSituationId);
  if (seat !== 'troupe') return <div className="form"><p className="muted">The Troupe is declaring its Night action{activeSit ? ` at ${situationName(data, state, activeSit.id)}` : ''}.</p></div>;
  // Each picker offers exactly the people its action may name (manual ch. 4); a stale pick is dropped.
  const leaders = nightLeaders(state);
  const committedPeople = nightCommittedPeople(state);
  const reconPeople = reconnoitrePeople(state);
  const pick = (list: NightPerson[], id: string) => (list.some((p) => p.id === id) ? id : '');
  const leader = pick(leaders, leaderPick);
  const person = pick(committedPeople, personPick);
  const recon = pick(reconPeople, reconPick);
  const options = (list: NightPerson[], allowed?: Set<string>) => list.map((p) => <option key={p.id} value={p.id} disabled={notLegal(allowed, p.id)}>{p.name}</option>);
  // Per-value legality from the engine's enumerated payloads (manual ch. 4 routes, seals, leaders).
  const challengeRoutes = legalValues(legal, 'NightAction:Challenge', 'route', leader ? { leaderId: leader } : {});
  const route = notLegal(challengeRoutes, routePick) ? (['A', 'B'] as const).find((r) => !notLegal(challengeRoutes, r)) ?? routePick : routePick;
  const challengeLeaders = legalValues(legal, 'NightAction:Challenge', 'leaderId', { route });
  const reconOk = legalValues(legal, 'NightAction:Reconnoitre', 'personId');
  const anchorTargets = activeSit ? zonePieces(activeSit).filter((r: any) => r.face === 'up' && r.kind !== 'holding' && (r.kind === 'grog' || data.byId[r.definitionId]?.anchor)) : [];
  const anchorRef = anchorTargets.find((r: any) => r.id === anchorTarget);
  const isGrog = anchorRef?.kind === 'grog';
  const grogPairOk = !isGrog || (pairA && pairB && pairA !== pairB);
  const revealItems = activeSit ? faceDownItemsAt(state, activeSit.id, 'troupe') : [];
  const reveal = revealItems.some((i) => i.id === revealItem) ? revealItem : '';
  const routesText = (() => {
    if (!activeSit) return null;
    const panel = data.byId[activeSit.definitionId]?.positions?.[activeSit.position - 1];
    const stage = state.night?.stage ?? 'approach';
    const routes = panel?.routes?.[stage];
    if (!routes) return null;
    const text = (r: any) => r?.closed ? 'closed' : (r?.capabilities ?? []).map((c: any) => `${c.capability} ${c.level}`).join(' AND ');
    const seal = activeSit.seals.find((s: any) => s.stage === stage);
    return `${stage} routes — A: ${text(routes.A)}; B: ${text(routes.B)}${seal ? ` (route ${seal.route} sealed)` : ''}`;
  })();
  return (
    <div className="form">
      <p className="muted">Night at {activeSit ? situationName(data, state, activeSit.id) : '—'}. Beats remaining: {state.night?.beatsRemaining}. Stage: {state.night?.stage}.</p>
      {routesText && <p className="muted">{routesText}</p>}
      <div className="row">
        <select aria-label="Challenge route" value={route} onChange={(e) => setRoute(e.target.value as 'A' | 'B')}>{(['A', 'B'] as const).map((r) => <option key={r} value={r} disabled={notLegal(challengeRoutes, r)}>Route {r}{notLegal(challengeRoutes, r) ? ' — not open' : ''}</option>)}</select>
        <select aria-label="Challenge leader" value={leader} onChange={(e) => setLeader(e.target.value)}><option value="">{leaders.length ? 'leader…' : 'no eligible leader'}</option>{options(leaders, challengeLeaders)}</select>
        <CmdButton className="primary" gate={gate('NightAction:Challenge', undefined, { route, leaderId: leader })} extraDisabled={!leader} extraReason="Choose a leader." onClick={() => send({ type: 'NightAction', action: { kind: 'Challenge', route, leaderId: leader } })}>Challenge</CmdButton>
      </div>
      <div className="row">
        <select aria-label="Anchor target" value={anchorTarget} onChange={(e) => setAnchorTarget(e.target.value)}><option value="">anchor target…</option>
          {anchorTargets.map((r: any) => <option key={r.id} value={r.id} disabled={!gate('NightAction:WorkAnchor', r.id).enabled}>{pieceName(r)}</option>)}
        </select>
        {isGrog && <>
          <select aria-label="Grog anchor capability 1" value={pairA} onChange={(e) => setPairA(e.target.value)}><option value="">first capability…</option>{CAPS.map((c) => <option key={c} value={c}>{c} 1</option>)}</select>
          <select aria-label="Grog anchor capability 2" value={pairB} onChange={(e) => setPairB(e.target.value)}><option value="">second capability…</option>{CAPS.filter((c) => c !== pairA).map((c) => <option key={c} value={c}>{c} 1</option>)}</select>
        </>}
        <CmdButton gate={gate('NightAction:WorkAnchor', anchorTarget || undefined, { targetId: anchorTarget, leaderId: leader })} extraDisabled={!leader || !anchorTarget || !grogPairOk} extraReason={!leader ? 'Choose a leader.' : !anchorTarget ? 'Choose an anchor target.' : 'Choose two different capabilities.'} onClick={() => send({ type: 'NightAction', action: { kind: 'WorkAnchor', targetId: anchorTarget, leaderId: leader, ...(isGrog ? { grogPair: { a: pairA, b: pairB } } : {}) } })}>Work anchor</CmdButton>
      </div>
      <div className="row">
        <select aria-label="Night action person" value={person} onChange={(e) => setPerson(e.target.value)}><option value="">committed person…</option>{options(committedPeople)}</select>
        <CmdButton gate={gate('NightAction:Regroup', undefined, { personId: person })} extraDisabled={!person} extraReason="Choose a committed person." onClick={() => send({ type: 'NightAction', action: { kind: 'Regroup', personId: person } })}>Regroup</CmdButton>
        <CmdButton gate={gate('NightAction:Withdraw', undefined, { personId: person })} extraDisabled={!person} extraReason="Choose a committed person." onClick={() => send({ type: 'NightAction', action: { kind: 'Withdraw', personId: person } })}>Withdraw</CmdButton>
      </div>
      <div className="row">
        <select aria-label="Reconnoitre person" value={recon} onChange={(e) => setRecon(e.target.value)}><option value="">{reconPeople.length ? 'person (party or home)…' : 'no one has available effort'}</option>{options(reconPeople, reconOk)}</select>
        <CmdButton gate={gate('NightAction:Reconnoitre', undefined, { personId: recon, mode: 'intel' })} extraDisabled={!recon} extraReason="Choose a person to Reconnoitre." onClick={() => send({ type: 'NightAction', action: { kind: 'Reconnoitre', personId: recon, mode: 'intel' } })}>Reconnoitre (Intel)</CmdButton>
      </div>
      <div className="row">
        <select aria-label="Night reveal target" value={reveal} onChange={(e) => { setRevealItem(e.target.value); setReconMode('reveal'); }}><option value="">{revealItems.length ? 'face-down item to reveal…' : 'nothing face down here'}</option>{revealItems.map((i) => <option key={i.id} value={i.id}>{i.name}</option>)}</select>
        <CmdButton gate={gate('NightAction:Reconnoitre', undefined, { personId: recon, mode: 'reveal' })} extraDisabled={!recon || !reveal || reconMode !== 'reveal'} extraReason={!recon ? 'Choose a person to Reconnoitre.' : 'Choose an item to reveal.'} onClick={() => send({ type: 'NightAction', action: { kind: 'Reconnoitre', personId: recon, mode: 'reveal', itemId: reveal } })}>Reconnoitre (reveal)</CmdButton>
      </div>
    </div>
  );
}

/** Reply window after a declared Regroup / Reconnoitre, with the targets some Replies need. */
function NightActionReply({ state, seat, data, gate, send }: PanelProps) {
  const [planPick, setPlanPick] = useState('');
  const [targetId, setTargetId] = useState('');
  const na = state.pending.nightAction;
  if (seat !== 'troupe') return <div className="form"><p className="muted">The Troupe declared {na.kind === 'regroup' ? 'Regroup' : 'Reconnoitre'} and may reply.</p></div>;
  const options = nightActionReplyOptions(data, state);
  const chosen = options.find((o) => o.value === planPick);
  const replyName = chosen ? data.byId[chosen.cardId]?.rulesName : '';
  const sitId = state.night?.targetSituationId;
  const namesWritten = replyName === 'Names Written Before Nightfall';
  // Names Written names one *other* face-down Plan here (DEC-ENGINE-29): never the invoked Plan itself.
  const targets: { id: string; name: string }[] = namesWritten
    ? (['troupe', 'world'] as const).flatMap((s) => (state.players[s].preparedPlans ?? []).filter((p: any) => p.mode === 'placed' && p.situationId === sitId && !p.knownIdentity && planKey(p) !== planPick).map((p: any) => ({ id: planKey(p), name: `${s === 'troupe' ? 'your' : 'World'} prepared Plan #${p.marker}` })))
    : replyName === 'Take My Place at the Winch'
      ? committedOf(state).filter((c: any) => c.id !== na.personId).map((c: any) => ({ id: c.id, name: c.rulesName }))
      : [];
  const target = targets.some((t) => t.id === targetId) ? targetId : '';
  return (
    <div className="form">
      <p><strong>{na.kind === 'regroup' ? 'Regroup' : 'Reconnoitre'} declared.</strong> You may invoke one eligible Reply, or decline.</p>
      <div className="row">
        <CmdButton gate={gate('DeclineReply')} onClick={() => send({ type: 'DeclineReply' })}>Decline Reply</CmdButton>
        <select aria-label="Night Reply" value={planPick} onChange={(e) => { setPlanPick(e.target.value); setTargetId(''); }}>
          <option value="">{options.length ? 'eligible Reply…' : 'no eligible Reply'}</option>
          {options.map((o) => <option key={o.value} value={o.value} disabled={!gate('InvokeReply', o.value).enabled}>{o.label}</option>)}
        </select>
        {targets.length > 0 && <select aria-label="Reply target" value={target} onChange={(e) => setTargetId(e.target.value)}><option value="">target…</option>{targets.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}</select>}
        <CmdButton gate={gate('InvokeReply', planPick || undefined)} extraDisabled={!planPick || (namesWritten && !target)} extraReason={!planPick ? 'Choose a Reply.' : targets.length ? 'Name the face-down Plan it reveals.' : 'No other face-down Plan here to name.'} onClick={() => send({ type: 'InvokeReply', planId: planPick, ...(target ? { targetId: target } : {}) })}>Invoke Reply</CmdButton>
      </div>
    </div>
  );
}

function AttemptPanel(props: PanelProps) {
  const { state, seat, gate, send } = props;
  const attempt = state.pending.attempt;
  const waiting = (who: string, what: string) => <p className="muted">Waiting for the {who} to {what}.</p>;
  return (
    <div className="form">
      <p className="muted">Attempt step {attempt.step} · stage {attempt.stage} · {attempt.kind}{attempt.requirements?.length ? ` · needs ${attempt.requirements.map((c: any) => `${c.capability} ${c.level}`).join(' AND ')}` : ''}.</p>
      {attempt.step === '1b' && (seat === 'troupe'
        ? <><IntelSpender {...props} defaultSituationId={attempt.situationId} /><CmdButton gate={gate('FinishStep1bIntel')} onClick={() => send({ type: 'FinishStep1bIntel' })}>Finish Intel window</CmdButton></>
        : waiting('Troupe', 'close its Intel window'))}
      {attempt.step === 2 && (seat === 'world' ? <InterventionComposer {...props} /> : waiting('World', 'intervene or decline'))}
      {attempt.step === '2b' && (seat === 'troupe'
        ? <div className="row">{(attempt.intervention?.forcedOptions ?? []).map((o: string) => <CmdButton key={o} gate={gate('ResolveForcedChoice', o)} onClick={() => send({ type: 'ResolveForcedChoice', option: o })}>{o}</CmdButton>)}</div>
        : waiting('Troupe', 'choose the forced effect'))}
      {attempt.step === 3 && (seat === 'troupe' ? <AttemptReply {...props} /> : waiting('Troupe', 'reply or decline'))}
      {attempt.step === 5 && (seat === 'troupe' ? <Allocation {...props} /> : waiting('Troupe', 'allocate sources'))}
      {attempt.step === 7 && (seat === 'troupe'
        ? <div className="row"><CmdButton gate={gate('ConcedeOrFail', 'concede')} onClick={() => send({ type: 'ConcedeOrFail', choice: 'concede' })}>Concede clauses</CmdButton><CmdButton gate={gate('ConcedeOrFail', 'fail')} onClick={() => send({ type: 'ConcedeOrFail', choice: 'fail' })}>Fail attempt</CmdButton></div>
        : waiting('Troupe', 'concede or fail'))}
    </div>
  );
}

function AttemptReply({ state, data, gate, send }: PanelProps) {
  const [planPick, setPlanPick] = useState('');
  const [capability, setCapability] = useState('');
  const options = attemptReplyOptions(data, state);
  const chosen = options.find((o) => o.value === planPick);
  const prims: any[] = chosen ? data.byId[chosen.cardId]?.behaviour?.primitives ?? [] : [];
  const satisfies = prims.some((p) => p.type === 'satisfyClause');
  const optionCaps = prims.filter((p) => p.type === 'contribute').flatMap((p) => (p.options ?? []).map((o: any) => String(o.capability)));
  // A clause-answer (satisfy) Reply names its clause at final allocation, from the current requirements.
  const capChoices = !satisfies && optionCaps.length > 1 ? optionCaps : [];
  return (
    <div className="form">
      <p className="muted">Reply window: prepared Plans at this Situation, or a Reply from hand at its printed cost.</p>
      <div className="row">
        <CmdButton gate={gate('DeclineReply')} onClick={() => send({ type: 'DeclineReply' })}>Decline Reply</CmdButton>
        <select aria-label="Reply Plan" value={planPick} onChange={(e) => { setPlanPick(e.target.value); setCapability(''); }}>
          <option value="">{options.length ? 'Reply…' : 'no Reply available here'}</option>
          {options.map((o) => <option key={o.value} value={o.value} disabled={!gate('InvokeReply', o.value).enabled}>{o.label}</option>)}
        </select>
        {capChoices.length > 0 && <select aria-label="Reply capability" value={capability} onChange={(e) => setCapability(e.target.value)}><option value="">capability…</option>{capChoices.map((c) => <option key={c} value={c}>{c}</option>)}</select>}
        {satisfies && <span className="muted">You name the clause it answers when you allocate.</span>}
        <CmdButton gate={gate('InvokeReply', planPick || undefined)} extraDisabled={!planPick} extraReason="Choose a Reply." onClick={() => send({ type: 'InvokeReply', planId: planPick, ...(capability ? { capability } : {}) })}>Invoke Reply</CmdButton>
      </div>
    </div>
  );
}

function Allocation({ state, data, gate, send, legal }: PanelProps) {
  const attempt = state.pending.attempt;
  const committed = committedOf(state);
  const input = legalInput(legal, 'AllocateSources');
  const leaderRef = committed.find((c: any) => c.id === attempt.leaderId);
  // The engine lists the leader's printed capabilities, eligible assistants, external sources and
  // the current requirements; the printed card data is only a fallback when no descriptor arrived.
  // Without a descriptor (older server) only clauses of the current requirements can be matched (DEC-ENGINE-26).
  const clauseCaps = new Set<string>((attempt.requirements ?? []).map((c: any) => String(c.capability)));
  const matching = (caps: string[]) => caps.filter((c) => clauseCaps.has(c));
  const leaderCaps: string[] = Array.isArray(input?.leaderCapabilities) ? input.leaderCapabilities : matching(printedCapabilities(data, leaderRef?.definitionId));
  const [leaderPick, setLeaderCap] = useState('');
  // The engine lists only capabilities matching a current clause; the leader may contribute nothing.
  const leaderOk = legalValues(legal, 'AllocateSources', 'leaderCapability');
  const leaderCap = leaderPick === LEADER_NOTHING ? '' : leaderCaps.includes(leaderPick) ? leaderPick : leaderCaps.find((c) => !notLegal(leaderOk, c)) ?? leaderCaps[0] ?? '';
  const [assistant, setAssistant] = useState('');
  const [assistantCap, setAssistantCap] = useState('');
  const [external, setExternal] = useState('');
  const [externalCap, setExternalCap] = useState('');
  const [boost, setBoost] = useState('');
  const [boostTarget, setBoostTarget] = useState('');
  const [answerCap, setAnswerCap] = useState('');
  const assistantIds: string[] | undefined = Array.isArray(input?.assistants) ? input.assistants : undefined;
  const assistants = committed.filter((c: any) => c.id !== attempt.leaderId && (assistantIds ? assistantIds.includes(c.id) : true));
  const externals = allocationExternals(data, state, input);
  const pool = [...(state.equipment ?? []), ...(state.covenant?.grogs ?? [])];
  const externalRef = externals.find((x) => x.id === external);
  // The engine lists, per source, the capabilities it accepts (dry-run); the printed/offered list
  // narrowed to current clauses is only the no-descriptor fallback.
  const externalCaps: string[] = !externalRef ? [] : Array.isArray(input?.externalCapabilities?.[external]) ? input.externalCapabilities[external] : matching(externalRef.reply
    ? (attempt.reply?.capabilities ?? []).map((c: any) => String(c.capability))
    : carriedSourceCapabilities(data, pool.find((p: any) => p.id === external), state));
  const assistantRef = committed.find((c: any) => c.id === assistant);
  const assistantCaps: string[] = Array.isArray(input?.assistantCapabilities?.[assistant]) ? input.assistantCapabilities[assistant] : matching(printedCapabilities(data, assistantRef?.definitionId));
  const satisfy = attempt.reply?.mode === 'satisfy' && !attempt.reply?.cancelled;
  // A clause-answer Reply must name a capability clause in the *current* requirements.
  const assistantCapsOk = assistant ? legalValues(legal, 'AllocateSources', 'assistantCapability', { leaderCapability: leaderCap || undefined, assistantId: assistant }) : undefined;
  const allocParams = { leaderCapability: leaderCap || undefined, assistantId: assistant || undefined, assistantCapability: assistant ? assistantCap : undefined, ...(satisfy ? { clauseAnswerCapability: answerCap } : {}) };
  const requirementCaps: string[] = Array.isArray(input?.clauseAnswerCapabilities) ? [...new Set<string>(input.clauseAnswerCapabilities.map(String))] : Array.isArray(input?.requirements) ? [...new Set<string>(input.requirements.map((c: any) => String(c.capability)))] : routeCapabilities(data, state);
  return (
    <div className="form">
      <div className="row">
        <span>Leader {leaderRef?.rulesName ?? ''}</span>
        <select aria-label="Leader capability" value={leaderCap || LEADER_NOTHING} onChange={(e) => setLeaderCap(e.target.value)}>
          {leaderCaps.map((c) => <option key={c} value={c} disabled={notLegal(leaderOk, c)}>{c}</option>)}
          <option value={LEADER_NOTHING}>contributes nothing</option>
        </select>
      </div>
      <div className="row">
        <select aria-label="Assistant" value={assistant} onChange={(e) => { setAssistant(e.target.value); setAssistantCap(''); }}><option value="">no assistant</option>{assistants.map((c: any) => <option key={c.id} value={c.id}>{c.rulesName} (effort {c.effort ?? 0})</option>)}</select>
        {assistant && <select aria-label="Assistant capability" value={assistantCap} onChange={(e) => setAssistantCap(e.target.value)}><option value="">capability…</option>{assistantCaps.map((c) => <option key={c} value={c} disabled={notLegal(assistantCapsOk, c)}>{c}</option>)}</select>}
      </div>
      <div className="row">
        <select aria-label="External source" value={external} onChange={(e) => { setExternal(e.target.value); setExternalCap(''); }}><option value="">{externals.length ? 'no external source' : 'no carried source or Reply Plan'}</option>{externals.map((x) => <option key={x.id} value={x.id}>{x.name}</option>)}</select>
        {external && externalCaps.length > 0 && !(satisfy && externalRef?.reply) && <select aria-label="External capability" value={externalCap} onChange={(e) => setExternalCap(e.target.value)}><option value="">first offered capability</option>{externalCaps.map((c) => <option key={c} value={c}>{c}</option>)}</select>}
      </div>
      <div className="row">
        <select aria-label="Boost" value={boost} onChange={(e) => setBoost(e.target.value)}><option value="">no boost</option><option value="push">push (+1, Fatigue)</option><option value="vis">spend Vis (+1 Magic)</option></select>
        {boost && <select aria-label="Boost target" value={boostTarget} onChange={(e) => setBoostTarget(e.target.value)}><option value="">boost target…</option>{committed.map((c: any) => <option key={c.id} value={c.id}>{c.rulesName}</option>)}</select>}
      </div>
      {satisfy && <select aria-label="Clause answered by the Reply" value={answerCap} onChange={(e) => setAnswerCap(e.target.value)}><option value="">clause the Reply answers…</option>{requirementCaps.map((c) => <option key={c} value={c}>{c}</option>)}</select>}
      <CmdButton className="primary" gate={gate('AllocateSources', undefined, allocParams)} extraDisabled={(satisfy && !answerCap) || Boolean(assistant && !assistantCap)} extraReason={satisfy && !answerCap ? 'Choose the clause the Reply answers.' : 'Choose the assistant\'s capability.'} onClick={() => send({ type: 'AllocateSources', ...(leaderCap ? { leaderCapability: leaderCap } : {}), ...(assistant ? { assistantId: assistant, assistantCapability: assistantCap } : {}), ...(external ? { externalId: external, ...(externalCap ? { externalCapability: externalCap } : {}) } : {}), ...(boost ? { boost } : {}), ...(boost && boostTarget ? { boostTargetId: boostTarget } : {}), ...(satisfy && answerCap ? { clauseAnswerCapability: answerCap } : {}) })}>Allocate & pay</CmdButton>
    </div>
  );
}

function interventionInfo(data: any, state: any, source: string) {
  if (!source) return null;
  const [kind, id] = source.split(':');
  let defId = id ?? '';
  if (kind === 'power' || kind === 'specialist' || kind === 'worldGrog') {
    const piece = liveSituations(state).flatMap(zonePieces).find((p: any) => p.id === id);
    defId = piece?.definitionId ?? defId;
  }
  if (kind === 'preparedPlan') defId = (state.players.world.preparedPlans ?? []).find((p: any) => planKey(p) === id)?.cardId ?? defId;
  const card = data.byId[defId];
  const prims = (card?.behaviour?.primitives ?? []) as any[];
  const suppressPrim = prims.find((p) => p.type === 'suppressContribution');
  // Mirrors the engine: scope carriedToolOrGrog/toolOrGrog or target "source" names a carried tool/grog.
  const suppressCarried = Boolean(suppressPrim && (suppressPrim.scope === 'carriedToolOrGrog' || suppressPrim.scope === 'toolOrGrog' || suppressPrim.target === 'source'));
  const alternatePrim = kind === 'specialist' ? prims.find((p) => p.keywordAlternate?.requiresKeyword) : undefined;
  const activeSit = state.situations.find((s: any) => s.id === state.pending?.attempt?.situationId);
  return {
    card,
    stun: prims.some((p) => p.type === 'stun'),
    suppress: suppressPrim ? { scope: suppressCarried ? 'carriedToolOrGrog' : 'person' } : undefined,
    alternate: alternatePrim && situationKeywords(data, activeSit).has(String(alternatePrim.keywordAlternate.requiresKeyword)) ? alternatePrim.keywordAlternate : undefined,
    restrict: prims.find((p) => p.type === 'restrictRole'),
    contain: prims.find((p) => p.type === 'containStrain'),
    forcedAdvance: prims.some((p) => p.type === 'forcedChoice' && JSON.stringify(p).includes('advanceSituation')),
    raiseChoice: prims.some((p) => p.type === 'modifyRequirement' && p.operation === 'raise' && !p.capability) || prims.some((p) => p.type === 'modifyRequirement' && String(p.capability ?? '').startsWith('choice')),
    replace: prims.some((p) => p.type === 'modifyRequirement' && p.operation === 'replace'),
    exchange: prims.some((p) => p.type === 'modifyRequirement' && p.operation === 'exchangeLevels'),
  };
}

function InterventionComposer({ state, data, gate, send, legal }: PanelProps) {
  // Hand-Plan prices as the engine charges them now (printed + hand-play surcharge + live Cheap/Costly).
  const prices: Record<string, number> = legalInput(legal, 'DeclareIntervention')?.prices ?? {};
  const handPrice = (c: string) => {
    const engine = prices[`handPlan:${c}`];
    return typeof engine === 'number' ? `${engine} Suppl${engine === 1 ? 'y' : 'ies'}` : `printed ${Number(data.byId[c]?.cost ?? 0)} + hand surcharge`;
  };
  const [source, setSource] = useState('');
  const [payment, setPayment] = useState<'safe' | 'overdrive'>('safe');
  const [targetId, setTargetId] = useState('');
  const [powerId, setPowerId] = useState('');
  const [capability, setCapability] = useState('');
  const [capability2, setCapability2] = useState('');
  const [newCapability, setNewCapability] = useState('');
  const [situationId, setSituationId] = useState('');
  const [useAlternate, setUseAlternate] = useState(true);
  const attempt = state.pending.attempt;
  const world = state.players.world;
  const troupe = state.players.troupe;
  const activeSit = state.situations.find((s: any) => s.id === attempt.situationId);
  const committed = committedOf(state);
  const carriedItems = carriedMatchingSources(data, state);
  const stunnable = stunTargets(data, state);
  const srcOk = (key: string) => gate('DeclareIntervention', key).enabled;
  const reqCaps = routeCapabilities(data, state);
  const info = interventionInfo(data, state, source);
  const strained = [...liveSituations(state).flatMap((s) => s.zone.powerSlot ? [s.zone.powerSlot] : []), ...(state.reserve ?? []).filter((r: any) => r.kind === 'power')].filter((p: any) => (p.strain ?? 0) > 0);
  const isGrog = source.startsWith('worldGrog:');
  const isComplicate = source.startsWith('complicate:');
  const isPower = source.startsWith('power:');

  const choices: Record<string, unknown> = {};
  const missing: string[] = [];
  const need = (key: string, value: string, what: string) => { if (value) choices[key] = value; else missing.push(what); };
  if (info?.stun || info?.suppress?.scope === 'person' || info?.suppress?.scope === 'carriedToolOrGrog') need('targetId', targetId, 'target');
  if (info?.restrict) { need('targetId', targetId, 'restricted person'); if (info.restrict.capability) need('capability', capability, 'restricted capability'); }
  if (info?.contain) need('powerId', powerId, 'power to contain');
  if (info?.forcedAdvance) need('situationId', situationId, 'Situation');
  if (info?.raiseChoice || isGrog || isComplicate) need('capability', capability, 'requirement');
  if (info?.replace) { need('replaceCapability', capability, 'clause to replace'); need('newCapability', newCapability, 'new capability'); }
  if (info?.exchange) { need('firstCapability', capability, 'first clause'); need('secondCapability', capability2, 'second clause'); }
  if (info?.alternate && !useAlternate) choices.alternate = false;

  // Intervention sources keyed exactly like the engine's DeclareIntervention options (`kind:id`).
  const sources: { value: string; label: string }[] = [
    ...(activeSit?.zone?.powerSlot ? [{ value: `power:${activeSit.zone.powerSlot.id}`, label: `power: ${pieceName(activeSit.zone.powerSlot)}` }] : []),
    ...(activeSit?.zone?.support ?? []).filter((r: any) => r.controller === 'world' && (r.kind === 'specialist' || r.kind === 'grog')).map((r: any) => ({ value: `${r.kind === 'grog' ? 'worldGrog' : 'specialist'}:${r.id}`, label: `${r.kind}: ${pieceName(r)}` })),
    ...(world.preparedPlans ?? []).filter((p: any) => p.mode === 'placed' && p.situationId === attempt.situationId).map((p: any) => ({ value: `preparedPlan:${planKey(p)}`, label: `prepared: ${cardName(data, p.cardId)}` })),
    ...(world.hand ?? []).filter((c: string, i: number, all: string[]) => data.byId[c]?.window?.kind === 'intervention' && all.indexOf(c) === i).map((c: string) => ({ value: `handPlan:${c}`, label: `hand: ${cardName(data, c)} (${handPrice(c)})` })),
    { value: 'complicate:complicate', label: 'Complicate (+1 to a named clause, 2 Supplies)' },
  ];
  const declare = gate('DeclareIntervention', source || undefined);
  return (
    <div>
      <div className="row">
        <CmdButton gate={gate('DeclineIntervention')} onClick={() => send({ type: 'DeclineIntervention' })}>Decline intervention</CmdButton>
        <select aria-label="Intervention source" value={source} onChange={(e) => { setSource(e.target.value); setTargetId(''); setUseAlternate(true); setCapability(''); setCapability2(''); setNewCapability(''); }}>
          <option value="">intervention source…</option>
          {sources.map((o) => <option key={o.value} value={o.value} disabled={!srcOk(o.value)}>{o.label}{srcOk(o.value) ? '' : ' — not usable now'}</option>)}
        </select>
      </div>
      {info?.card && <p className="cardtext muted">{info.card.bodyText ?? info.card.effectText ?? ''}</p>}
      <div className="row">
        {info?.stun && <select aria-label="Stun target" value={targetId} onChange={(e) => setTargetId(e.target.value)}><option value="">{stunnable.length ? 'Stun target…' : 'no eligible Stun target'}</option>{stunnable.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}</select>}
        {info?.suppress && <select aria-label={info.suppress.scope === 'person' ? 'Suppressed person' : 'Suppressed carried item'} value={targetId} onChange={(e) => setTargetId(e.target.value)}>
          <option value="">{info.suppress.scope === 'person' ? 'suppressed person…' : 'suppressed carried item…'}</option>
          {(info.suppress.scope === 'person' ? committed.map((c: any) => ({ id: c.id, name: c.rulesName })) : carriedItems).map((o: any) => <option key={o.id} value={o.id}>{o.name}</option>)}
        </select>}
        {info?.alternate && <select aria-label="Arcane alternate" value={useAlternate ? 'alternate' : 'printed'} onChange={(e) => setUseAlternate(e.target.value === 'alternate')}>
          <option value="alternate">Arcane: add {(info.alternate.add ?? []).map((c: any) => `${c.capability} ${c.level}`).join(' and ')}</option>
          <option value="printed">printed addition only</option>
        </select>}
        {info?.restrict && <><select aria-label="Restricted person" value={targetId} onChange={(e) => setTargetId(e.target.value)}><option value="">restricted person…</option>{committed.filter((c: any) => c.id !== attempt.leaderId).map((c: any) => <option key={c.id} value={c.id}>{c.rulesName}</option>)}</select>
          {info.restrict.capability && <select aria-label="Restricted capability" value={capability} onChange={(e) => setCapability(e.target.value)}><option value="">restricted capability…</option>{CAPS.map((c) => <option key={c} value={c}>{c}</option>)}</select>}</>}
        {info?.contain && <select aria-label="Contain power" value={powerId} onChange={(e) => setPowerId(e.target.value)}><option value="">power to contain…</option>{strained.map((p: any) => <option key={p.id} value={p.id}>{pieceName(p)} (Strain {p.strain})</option>)}</select>}
        {info?.forcedAdvance && <SituationSelect state={state} data={data} label="Advanced Situation" value={situationId} onChange={setSituationId} placeholder="Situation to advance…" />}
        {info?.raiseChoice && !isGrog && <select aria-label="Capability to raise" value={capability} onChange={(e) => setCapability(e.target.value)}><option value="">capability to raise…</option>{CAPS.map((c) => <option key={c} value={c}>{c}</option>)}</select>}
        {(isGrog || isComplicate) && <select aria-label={isComplicate ? 'Complicate clause' : 'Requirement to raise'} value={capability} onChange={(e) => setCapability(e.target.value)}><option value="">requirement to raise…</option>{reqCaps.map((c) => <option key={c} value={c}>{c}</option>)}</select>}
        {info?.replace && <><select aria-label="Clause to replace" value={capability} onChange={(e) => setCapability(e.target.value)}><option value="">level-1 clause to replace…</option>{reqCaps.map((c) => <option key={c} value={c}>{c}</option>)}</select><select aria-label="New capability" value={newCapability} onChange={(e) => setNewCapability(e.target.value)}><option value="">absent capability…</option>{CAPS.filter((c) => !reqCaps.includes(c)).map((c) => <option key={c} value={c}>{c}</option>)}</select></>}
        {info?.exchange && <><select aria-label="First clause" value={capability} onChange={(e) => setCapability(e.target.value)}><option value="">first clause…</option>{reqCaps.map((c) => <option key={c} value={c}>{c}</option>)}</select><select aria-label="Second clause" value={capability2} onChange={(e) => setCapability2(e.target.value)}><option value="">second clause…</option>{reqCaps.filter((c) => c !== capability).map((c) => <option key={c} value={c}>{c}</option>)}</select></>}
      </div>
      <div className="row">
        {isPower && <select aria-label="Payment" value={payment} onChange={(e) => setPayment(e.target.value as 'safe' | 'overdrive')}><option value="safe">safe (2 Supplies)</option><option value="overdrive">overdrive (1 Supply, +1 Strain)</option></select>}
        <CmdButton gate={declare} extraDisabled={!source || missing.length > 0} extraReason={!source ? 'Choose a source.' : `Choose: ${missing.join(', ')}`} onClick={() => { const [kind, id] = source.split(':'); send({ type: 'DeclareIntervention', sourceKind: kind, sourceId: id, ...(isPower ? { payment } : {}), choices }); }}>Declare intervention</CmdButton>
      </div>
      <GateNote gate={declare} />
    </div>
  );
}
