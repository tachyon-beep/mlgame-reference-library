import { useEffect, useMemo, useRef, useState } from 'react';
import { api, socketUrl, type Session, type TableInfo } from './api.ts';

type AnyState = any;

function useCardData() {
  const [data, setData] = useState<{ cards: any[]; situations: any[]; byId: Record<string, any> }>({ cards: [], situations: [], byId: {} });
  useEffect(() => {
    fetch('/api/data').then((r) => r.json()).then((d) => {
      const byId: Record<string, any> = {};
      for (const c of d.cards) byId[c.id] = c;
      for (const s of d.situations) byId[s.id] = s;
      setData({ cards: d.cards, situations: d.situations, byId });
    }).catch(() => undefined);
  }, []);
  return data;
}
function cardName(data: { byId: Record<string, any> }, id: string): string {
  return data.byId[id]?.rulesName ?? data.byId[id]?.name ?? id;
}
function situationName(data: { byId: Record<string, any> }, id: string): string {
  return data.byId[id]?.name ?? id;
}

interface SocketsResult {
  states: Record<string, any>;
  legal: Record<string, any[]>;
  events: Record<string, any[]>;
  connected: boolean;
  deadlineAt: string | null;
  error: string;
  sendTo: (seat: string, command: any) => void;
  setError: (message: string) => void;
}

function useGameSockets(session: Session): SocketsResult {
  const seats = useMemo(() => {
    if (session.seat === 'observer') return ['observer'];
    if (session.hotseat && session.worldToken) return ['troupe', 'world'];
    return [session.seat];
  }, [session.seat, session.hotseat, session.worldToken]);
  const [states, setStates] = useState<Record<string, any>>({});
  const [legal, setLegal] = useState<Record<string, any[]>>({});
  const [events, setEvents] = useState<Record<string, any[]>>({});
  const [error, setError] = useState('');
  const [connected, setConnected] = useState(false);
  const [deadlineAt, setDeadlineAt] = useState<string | null>(null);
  const sockets = useRef<Record<string, WebSocket>>({});
  const openSeats = useRef(new Set<string>());
  const seqs = useRef<Record<string, number>>({});

  useEffect(() => {
    let closed = false;
    const retryTimers: ReturnType<typeof setTimeout>[] = [];
    const tokens: Record<string, string> = {
      troupe: session.token,
      world: session.hotseat && session.worldToken ? session.worldToken : session.token,
      observer: session.token,
    };
    openSeats.current = new Set();
    function updateConnected() {
      setConnected(openSeats.current.size === seats.length);
    }
    function open(seat: string, attempt = 0): void {
      if (closed) return;
      const ws = new WebSocket(socketUrl(session.gameId, tokens[seat]!));
      sockets.current[seat] = ws;
      ws.onopen = () => { openSeats.current.add(seat); updateConnected(); };
      ws.onclose = () => {
        openSeats.current.delete(seat); updateConnected();
        if (closed) return;
        const delay = Math.min(8000, 500 * 2 ** Math.min(attempt, 4));
        retryTimers.push(setTimeout(() => open(seat, attempt + 1), delay));
      };
      ws.onerror = () => setError('connection error — reconnecting');
      ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        if (data.type === 'welcome' || data.type === 'events') {
          if (typeof data.seq === 'number') seqs.current[seat] = data.seq;
          setDeadlineAt(data.deadlineAt ?? null);
          setStates((prev) => ({ ...prev, [seat]: data.state }));
          setLegal((prev) => ({ ...prev, [seat]: data.legal ?? [] }));
          if (data.type === 'events') {
            setEvents((prev) => {
              const known = new Set((prev[seat] ?? []).map((e) => e.seq));
              return { ...prev, [seat]: [...(prev[seat] ?? []), ...(data.events ?? []).filter((e: any) => !known.has(e.seq))] };
            });
          }
        }
        if (data.type === 'error') setError(`${data.code}: ${data.message}`);
      };
    }
    for (const seat of seats) open(seat);
    (window as any).__NOW_CLOSE_SOCKETS__ = () => { for (const seat of seats) sockets.current[seat]?.close(); };
    return () => {
      closed = true;
      delete (window as any).__NOW_CLOSE_SOCKETS__;
      for (const timer of retryTimers) clearTimeout(timer);
      for (const seat of seats) sockets.current[seat]?.close();
    };
  }, [session.gameId, session.token, session.worldToken, session.hotseat, session.seat, seats]);

  const sendTo = (seat: string, command: any) => {
    const ws = sockets.current[seat];
    if (!ws || ws.readyState !== 1) { setError('Offline — command not sent. Reconnecting…'); return; }
    ws.send(JSON.stringify({ type: 'command', commandId: crypto.randomUUID(), expectedSeq: seqs.current[seat], command }));
  };
  return { states, legal, events, connected, deadlineAt, error, sendTo, setError };
}

export function Game({ session, onLeave }: { session: Session; onLeave: () => void }) {
  const sockets = useGameSockets(session);
  const data = useCardData();
  const [viewSeat, setViewSeat] = useState<string>(session.seat === 'observer' ? 'observer' : session.hotseat ? 'troupe' : session.seat);
  const [covered, setCovered] = useState<boolean>(Boolean(session.hotseat));
  useEffect(() => { setViewSeat(session.seat === 'observer' ? 'observer' : session.hotseat ? 'troupe' : session.seat); setCovered(Boolean(session.hotseat)); }, [session.gameId, session.hotseat, session.seat]);
  useEffect(() => { if (session.hotseat) setCovered(true); }, [viewSeat, session.hotseat]);
  const state = sockets.states[viewSeat] ?? (session.hotseat ? null : (sockets.states[session.seat] ?? Object.values(sockets.states)[0] ?? null));
  const legal = sockets.legal[viewSeat] ?? [];
  const events = sockets.events[viewSeat] ?? [];
  const error = sockets.error;
  const connected = sockets.connected;
  const [now, setNow] = useState(Date.now());
  useEffect(() => { const t = setInterval(() => setNow(Date.now()), 1000); return () => clearInterval(t); }, []);
  const deadlineSeconds = sockets.deadlineAt ? Math.max(0, Math.ceil((new Date(sockets.deadlineAt).getTime() - now) / 1000)) : null;
  const setError = sockets.setError;
  const send = (command: any) => sockets.sendTo(viewSeat, command);
  const [table, setTable] = useState<TableInfo | null>(null);
  const [starting, setStarting] = useState(false);
  const [replay, setReplay] = useState<{ events: any[] } | null>(null);
  const [replayError, setReplayError] = useState('');

  useEffect(() => {
    let stop = false;
    async function poll() {
      try { const t = await api.table(session.gameId); if (!stop) setTable(t); } catch { /* ignore */ }
    }
    poll();
    const timer = setInterval(poll, 2500);
    return () => { stop = true; clearInterval(timer); };
  }, [session.gameId]);

  async function startGame() {
    setStarting(true); setError('');
    try { await api.start(session.gameId, session.token); } catch (e) { setError((e as Error).message); } finally { setStarting(false); }
  }

  return (
    <div className="game">
      <header className="gamebar">
        <div><strong>Night Over Wernford</strong> <span className="muted">RC1.0</span></div>
        <div className="muted">{session.seat === 'observer' ? 'Observer' : `Playing ${session.seat}`} · {connected ? 'live' : 'offline'}</div>
        <div className="muted">{state ? `${state.phase.kind}${state.phase.stage ? ':' + state.phase.stage : ''} · cycle ${state.meta.cycle} · active ${state.activeSeat ?? '—'}` : 'not started'}</div>
        {session.hotseat && (
          <span className="row" role="group" aria-label="Hot-seat viewer">
            {(['troupe','world'] as const).map((s) => <button key={s} aria-pressed={viewSeat === s} onClick={() => setViewSeat(s)}>{s === 'troupe' ? 'Troupe' : 'World'} view</button>)}
            {session.hotseat && <button onClick={() => setCovered(true)}>Hide board</button>}
          </span>
        )}
        {deadlineSeconds !== null && <span className={'pill ' + (deadlineSeconds <= 10 ? 'turn' : '')}>⏱ {deadlineSeconds}s</span>}
        {state && <span className={'pill ' + (state.activeSeat === viewSeat ? 'turn' : '')}>{state.activeSeat === viewSeat ? 'Your turn' : state.activeSeat ? `Waiting for ${state.activeSeat}` : ''}</span>}
        {state && <button onClick={async () => { setReplayError(''); try { const r = await api.replay(session.gameId, viewSeat === 'world' && session.worldToken ? session.worldToken : session.token); setReplay(r); } catch (e) { setReplayError((e as Error).message); } }}>Replay</button>}
        <button onClick={onLeave}>Leave</button>
      </header>
      {!connected && state && <div className="banner warn" role="status">Reconnecting… actions are read-only until the connection returns. <button onClick={() => location.reload()}>Force reload</button></div>}
      {replayError && <div className="banner error">{replayError}</div>}
      {error && <div className="banner error" role="alert" aria-live="assertive" onClick={() => setError('')}>{error}</div>}
      {replay && (
        <div className="modal" role="dialog" aria-modal="true" aria-label="Replay">
          <div className="modalbox">
            <div className="row spread"><h2>Replay — {replay.events.length} events</h2><button onClick={() => setReplay(null)}>Close</button></div>
            <div className="loglist">{replay.events.map((e: any) => <div key={e.seq}>#{e.seq} {describeEvent(e)}</div>)}</div>
          </div>
        </div>
      )}
      {session.hotseat && covered && state && (
        <section className="cover" role="dialog" aria-modal="true" aria-label="Pass the device">
          <div className="coverbox">
            <h2>Pass the device</h2>
            <p className="muted">The board is hidden. Hand the device to the <strong>{viewSeat === 'world' ? 'World' : 'Troupe'}</strong> player, then reveal their view.</p>
            {state && <p className="muted">Game phase: {state.phase.kind}{state.phase.stage ? ':' + state.phase.stage : ''} · active: {state.activeSeat ?? '—'}</p>}
            <button className="primary" onClick={() => setCovered(false)}>Show {viewSeat === 'world' ? 'World' : 'Troupe'} board</button>
          </div>
        </section>
      )}
      {!state && (

        <section className="card waiting">
          <h2>Waiting for the table</h2>
          <p>Game id: <code>{session.gameId}</code></p>
          <p>Invite code: <code>{session.inviteCode ?? table?.inviteCode ?? '—'}</code></p>
          <p className="muted">Seats: Troupe {table?.seats.troupe ?? '—'} · World {table?.seats.world ?? '—'}</p>
          {session.seat === 'troupe' && <button className="primary" disabled={starting || !table?.seats.world} onClick={startGame}>{table?.seats.world ? 'Start game' : 'Waiting for the World player…'}</button>}
        </section>
      )}
      {(!session.hotseat || !covered) && state && (
        <div className="layout">
          <Board state={state} session={{ ...session, seat: viewSeat as any }} data={data} />
          <aside className="side">
            <CommandPanel state={state} legal={legal} session={{ ...session, seat: viewSeat as any }} send={send} data={data} />
              <EventLog events={events} />
          </aside>
        </div>
      )}
    </div>
  );
}

function Board({ state, session, data }: { state: AnyState; session: Session; data: any }) {
  const situations = (state.situations ?? []).filter((s: any) => s.live !== false);
  return (
    <section className="boardwrap">
      <div className="players">
        {(['troupe', 'world'] as const).map((seat) => {
          const p = state.players[seat];
          const mine = seat === session.seat;
          return (
            <div key={seat} className={'player ' + (mine ? 'mine' : '')}>
              <div className="playerhead"><strong>{seat === 'troupe' ? 'Troupe' : 'World'}</strong> <span className="muted">{p.name}</span></div>
              <div className="stats">
                <span>Score <b>{p.score}</b></span>
                <span>Supplies <b>{p.resources.supplies}</b></span>
                <span>Vis {p.resources.vis}</span>
                <span>Responses {p.resources.responses}</span>
                <span>Hand {p.handCount ?? p.hand?.length ?? 0}</span>
                <span>Deck {p.deckCount ?? p.deck?.length ?? 0}</span>
              </div>
            </div>
          );
        })}
      </div>
      <div className="situations">
        {situations.map((sit: any) => (
          <article key={sit.id} className="situation">
            <div className="sittop"><strong>{sit.position}</strong> <span>{situationName(data, sit.definitionId)}</span> <span className="pill">{sit.tier}</span></div>
            <div className="zonegrid">
              <div><span className="label">Power</span>{sit.zone.powerSlot ? <span>{sit.zone.powerSlot.rulesName} {sit.zone.powerSlot.face === 'down' ? '(down)' : ''} · Strain {sit.zone.powerSlot.strain ?? 0}{sit.zone.powerSlot.broken ? ' · broken' : ''}</span> : <span className="muted">empty</span>}</div>
              <div><span className="label">Support</span>{sit.zone.support.length ? sit.zone.support.map((r: any, i: number) => <span key={i} className="pill">{r.rulesName ?? r.definitionId}{r.face === 'down' ? ' ?' : ''}</span>) : <span className="muted">empty</span>}</div>
              <div><span className="label">Holding</span>{sit.zone.holding ? <span>{sit.zone.holding.rulesName}</span> : <span className="muted">empty</span>}</div>
              <div><span className="label">Seals</span>{sit.seals.length ? sit.seals.map((s: any, i: number) => <span key={i} className="pill">{s.stage}:{s.route}</span>) : <span className="muted">none</span>}</div>
              <div><span className="label">Intel</span>{sit.intel}</div>
              <div><span className="label">Attached</span>{sit.attached.length ? sit.attached.map((a: any, i: number) => <span key={i} className="pill">{a.rulesName}</span>) : <span className="muted">none</span>}</div>
            </div>
          </article>
        ))}
      </div>
      <details className="raw"><summary>Raw state</summary><pre>{JSON.stringify(state, null, 2)}</pre></details>
    </section>
  );
}

const CAPS = ['lockwork', 'stealth', 'influence', 'force', 'lore', 'magic'];

function CommandPanel({ state, legal, session, send, data }: { state: AnyState; legal: any[]; session: Session; send: (c: any) => void; data: any }) {
  const phase = state.phase;
  const seat = session.seat;
  const isActor = seat !== 'observer';
  const troupe = state.players.troupe;
  const world = state.players.world;
  const me = seat === 'world' ? world : troupe;
  const nightAction = state.pending?.nightAction;
  const activeSit = state.situations.find((s: any) => s.id === state.night?.targetSituationId);
  const attempt = state.pending?.attempt;
  const [cardPick, setCardPick] = useState<number[]>([]);
  const [target, setTarget] = useState('');
  const [party, setParty] = useState<string[]>([]);
  const [carried, setCarried] = useState<string[]>([]);
  const [leader, setLeader] = useState('');
  const [route, setRoute] = useState<'A' | 'B'>('A');
  const [leaderCap, setLeaderCap] = useState('lore');
  const [assistant, setAssistant] = useState('');
  const [assistantCap, setAssistantCap] = useState('');
  const [external, setExternal] = useState('');
  const [externalCap, setExternalCap] = useState('');
  const [boost, setBoost] = useState('');
  const [boostTarget, setBoostTarget] = useState('');
  const [answerCap, setAnswerCap] = useState('');
  const [planPick, setPlanPick] = useState('');
  const [interventionSource, setInterventionSource] = useState('');
  const [payment, setPayment] = useState<'safe' | 'overdrive'>('safe');
  const [specProfile, setSpecProfile] = useState('');
  const [specSit, setSpecSit] = useState('');
  const [actionSit, setActionSit] = useState('');
  const [person, setPerson] = useState('');
  const [profile, setProfile] = useState('');
  const [anchorTarget, setAnchorTarget] = useState('');
  const [hireCap, setHireCap] = useState('lore');
  const [choiceTargetId, setChoiceTargetId] = useState('');
  const [choicePowerId, setChoicePowerId] = useState('');
  const [choiceCapability, setChoiceCapability] = useState('');
  const [choiceCapability2, setChoiceCapability2] = useState('');
  const [choiceNewCapability, setChoiceNewCapability] = useState('');
  const [choiceSituationId, setChoiceSituationId] = useState('');
  const [jsonCmd, setJsonCmd] = useState('');
  const [intelSit, setIntelSit] = useState('');
  const [intelItem, setIntelItem] = useState('');
  const [reclaimPick, setReclaimPick] = useState('');
  const [relocatePiece, setRelocatePiece] = useState('');
  const [relocateDest, setRelocateDest] = useState('');
  const [disperseTarget, setDisperseTarget] = useState('');
  const [worldHolding, setWorldHolding] = useState('');
  const [queuePick, setQueuePick] = useState('');
  const [sealStage, setSealStage] = useState<'approach'|'undertaking'|'securing'>('approach');
  const [sealRoute, setSealRoute] = useState<'A'|'B'>('B');
  const [concedeConfirm, setConcedeConfirm] = useState(false);
  const [capPick, setCapPick] = useState<string[]>([]);
  const [sacPick, setSacPick] = useState<string[]>([]);
  const setupLegal = legal.find((d) => d.commandType === 'PlaceOpeningSpecialist');
  const profiles: string[] = setupLegal?.input?.profiles ?? [];
  const setupSits: string[] = setupLegal?.input?.situations ?? [];
  const committed = (state.night?.party ?? []).map((id: string) => troupe.creatures.find((c: any) => c.id === id)).filter(Boolean);
  const myPlans = troupe.preparedPlans ?? [];
  const carriedItems = [...(state.equipment ?? []), ...(state.covenant?.grogs ?? [])];
  const held = state.covenant?.holdings ?? [];
  const intelSituation = state.situations.find((s: any) => s.id === intelSit) ?? state.situations.find((s: any) => s.live !== false);
  const intelItems: { id: string; name: string }[] = intelSituation
    ? [
        ...(intelSituation.zone.powerSlot?.face === 'down' ? [{ id: intelSituation.zone.powerSlot.id, name: intelSituation.zone.powerSlot.rulesName }] : []),
        ...intelSituation.zone.support.filter((r: any) => r.face === 'down').map((r: any) => ({ id: r.id, name: r.rulesName })),
        ...(state.players.world.preparedPlans ?? []).filter((p: any) => p.mode === 'placed' && p.situationId === intelSituation.id && !p.knownIdentity).map((p: any) => ({ id: p.instanceId ?? p.cardId, name: `prepared Plan marker ${p.marker}` })),
      ]
    : [];
  const worldHoldings = state.situations.filter((s: any) => s.zone.holding?.controller === 'world').map((s: any) => ({ ...s.zone.holding, situationId: s.id }));
  const relocatables = [
    ...state.situations.flatMap((s: any) => [...(s.zone.powerSlot?.controller === 'world' ? [s.zone.powerSlot] : []), ...s.zone.support.filter((r: any) => r.controller === 'world' && (r.kind === 'power' || r.kind === 'specialist'))]),
    ...(state.reserve ?? []).filter((r: any) => r.kind === 'power' || r.kind === 'specialist'),
  ];
  const dispersables = activeSit
    ? activeSit.zone.support.filter((r: any) => r.kind === 'specialist' || r.kind === 'grog' || r.kind === 'attachedPermanent')
    : [];
  const canAct = isActor && (phase.kind !== 'day' || state.activeSeat === seat);
  const activePowers = (state.situations ?? []).flatMap((s: any) => s.zone.powerSlot ? [{ ...s.zone.powerSlot, situationId: s.id }] : []);
  const strains = [...activePowers, ...(state.reserve ?? []).filter((r: any) => r.kind === 'power')].filter((p: any) => (p.strain ?? 0) > 0);
  const zonePieces = (state.situations ?? []).flatMap((s: any) => [...(s.zone.powerSlot ? [s.zone.powerSlot] : []), ...s.zone.support]);
  const interventionInfo = (() => {
    if (!interventionSource) return null;
    const [kind, id] = interventionSource.split(':');
    let defId = id;
    if (kind === 'power' || kind === 'specialist' || kind === 'worldGrog') defId = zonePieces.find((p: any) => p.id === id)?.definitionId ?? id;
    const card = data.byId[defId];
    const prims = (card?.behaviour?.primitives ?? []) as any[];
    const stun = prims.some((p) => p.type === 'stun');
    const suppress = prims.find((p) => p.type === 'suppressContribution');
    const restrict = prims.find((p) => p.type === 'restrictRole');
    const contain = prims.find((p) => p.type === 'containStrain');
    const forcedAdvance = prims.some((p) => p.type === 'forcedChoice' && JSON.stringify(p).includes('advanceSituation'));
    const raiseChoice = prims.some((p) => p.type === 'modifyRequirement' && p.operation === 'raise' && !p.capability) || prims.some((p) => p.type === 'modifyRequirement' && String(p.capability ?? '').startsWith('choice'));
    const replace = prims.some((p) => p.type === 'modifyRequirement' && p.operation === 'replace');
    const exchange = prims.some((p) => p.type === 'modifyRequirement' && p.operation === 'exchangeLevels');
    return { card, stun, suppress, restrict, contain, forcedAdvance, raiseChoice };
  })();
  const requirementCapabilities: string[] = (() => {
    const def: any = activeSit ? data.byId[activeSit.definitionId] : undefined;
    const panel = def?.positions?.[activeSit.position - 1];
    const stage = attempt?.stage ?? 'approach';
    const route = attempt?.routeId ?? 'A';
    const caps = panel?.routes?.[stage]?.[route]?.capabilities;
    return Array.isArray(caps) ? caps.map((c: any) => String(c.capability)) : CAPS;
  })();
  function interventionChoices(): Record<string, unknown> {
    const info = interventionInfo;
    if (!info) return {};
    const choices: Record<string, unknown> = {};
    if (info.stun || info.suppress?.scope === 'person') choices.targetId = choiceTargetId || committed[0]?.id || troupe.creatures[0]?.id;
    if (info.suppress?.scope === 'carriedToolOrGrog') choices.targetId = choiceTargetId || carriedItems[0]?.id;
    if (info.restrict) { choices.targetId = choiceTargetId || committed[0]?.id; if (info.restrict.capability) choices.capability = choiceCapability || (state.pending?.attempt?.requirements?.[0]?.capability ?? 'lore'); }
    if (info.contain) choices.powerId = choicePowerId || [...activePowers, ...(state.reserve ?? [])].find((p: any) => (p.strain ?? 0) > 0)?.id;
    if (info.forcedAdvance) choices.situationId = choiceSituationId || state.situations.find((s: any) => s.live !== false)?.id;
    if (info.raiseChoice) choices.capability = choiceCapability || (state.pending?.attempt?.requirements?.[0]?.capability ?? 'lore');
    if (info.replace) { choices.replaceCapability = choiceCapability || requirementCapabilities[0]; choices.newCapability = choiceNewCapability; }
    if (info.exchange) { choices.firstCapability = choiceCapability || requirementCapabilities[0]; choices.secondCapability = choiceCapability2 || requirementCapabilities[1]; }
    if (interventionSource.startsWith('worldGrog:')) choices.capability = choiceCapability || requirementCapabilities[0];
    if (interventionSource.startsWith('complicate:')) choices.capability = choiceCapability || requirementCapabilities[0];
    return choices;
  }

  if (seat === 'observer') return <section className="card"><h2>Observer</h2><p className="muted">You are watching this table. Commands are disabled.</p></section>;

  return (
    <section className="card">
      <h2>Actions</h2>
      {phase.kind === 'setup' && (
        <div className="form">
          <p className="muted">World places up to three opening specialists, then finishes placement.</p>
          <select aria-label="Opening specialist profile" value={specProfile || profiles[0] || ''} onChange={(e) => setSpecProfile(e.target.value)}>{profiles.map((p) => <option key={p} value={p}>{p}</option>)}</select>
          <select aria-label="Opening specialist Situation" value={specSit || setupSits[0] || ''} onChange={(e) => setSpecSit(e.target.value)}>{setupSits.map((p) => <option key={p} value={p}>{p}</option>)}</select>
          <div className="row">
            <button onClick={() => send({ type: 'PlaceOpeningSpecialist', situationId: specSit || setupSits[0], profileId: specProfile || profiles[0], face: 'down' })}>Place face down</button>
            <button onClick={() => send({ type: 'PlaceOpeningSpecialist', situationId: specSit || setupSits[0], profileId: specProfile || profiles[0], face: 'up' })}>Place face up</button>
            <button className="primary" onClick={() => send({ type: 'FinishOpeningPlacement' })}>Finish placement</button>
          </div>
        </div>
      )}

      {phase.kind === 'dawn' && phase.stage === 'refill' && (
        <div className="form"><p>World chooses the next refill.</p>{state.queue.slice(0, 2).map((q: string) => <button key={q} onClick={() => send({ type: 'ChooseDawnRefill', queueCardId: q })}>{q}</button>)}</div>
      )}
      {phase.kind === 'dawn' && phase.stage === 'recovery' && (
        <div className="form"><p>Recovery: place reserved permanents / choose Plan destinations, or skip.</p>
          <button onClick={() => send({ type: 'PlaceReservedPermanents', assignments: [] })}>Leave reserve as is</button>
          <button onClick={() => send({ type: 'RecoveryPlanDestinations', assignments: [] })}>Leave Plans unbound</button>
        </div>
      )}

      {phase.kind === 'day' && (
        <fieldset className="form" disabled={!canAct || seat === 'observer'}>
          <p className="muted">{state.activeSeat === seat ? 'Your turn — one action or pass.' : 'Waiting for the other player…'}</p>
          <div className="row">
            <button onClick={() => send({ type: 'Pass' })}>Pass</button>
            <button onClick={() => send({ type: 'DayAction', action: { kind: 'GainSupplies' } })}>Gain Supplies</button>
            <button onClick={() => send({ type: 'DayAction', action: { kind: 'DrawCard' } })}>Draw card</button>
          </div>
          <select aria-label="Target Situation" value={actionSit || state.situations.find((s: any) => s.live !== false)?.id || ''} onChange={(e) => setActionSit(e.target.value)}>
            {state.situations.filter((s: any) => s.live !== false).map((s: any) => <option key={s.id} value={s.id}>{s.id} — {situationName(data, s.definitionId)} @ {s.position}</option>)}
          </select>
          <h3>Your hand</h3>
          {(() => {
            const myHand: string[] = state.players[seat]?.hand ?? [];
            const sit = actionSit || state.situations.find((s: any) => s.live !== false)?.id;
            function primsOf(cardId: string): any[] { return data.byId[cardId]?.behaviour?.primitives ?? []; }
            function smartChoices(cardId: string): Record<string, unknown> {
              const prims = primsOf(cardId);
              const create = prims.find((p: any) => p.type === 'createHolding');
              if (create) { const names = Array.isArray(create.choice) ? create.choice : [create.holdingName]; return { holdingName: names[0], situationId: sit }; }
              const gain = prims.find((p: any) => p.type === 'gainHolding');
              if (gain) return { holdingName: gain.choice?.[0] };
              const discard = prims.find((p: any) => p.type === 'discardCards');
              if (discard) return { discardCardIds: myHand.filter((c) => c !== cardId).slice(0, Number(discard.count ?? 1)) };
              return {};
            }
            return myHand.length ? myHand.map((id: string, i: number) => {
              const def = data.byId[id];
              const windowKind = def?.window?.kind;
              const family = def?.family;
              return (
                <div key={id + i} className="handrow">
                  <span>
                    <b>{cardName(data, id)}</b> <span className="pill">{family} {def?.cost != null ? `· ${def.cost}` : ''}</span>
                    <div className="cardtext muted">{def?.bodyText ?? def?.behaviour?.effect ?? ''}</div>
                  </span>
                  <span className="row">
                    {windowKind === 'dayOnly' && <button onClick={() => send({ type: 'DayAction', action: { kind: 'PlayDayPlan', cardId: id, choices: smartChoices(id) } })}>Play</button>}
                    {(windowKind === 'reply' || windowKind === 'intervention') && <button onClick={() => send({ type: 'DayAction', action: { kind: 'PreparePlan', cardId: id, situationId: sit } })}>Prepare here</button>}
                    {family === 'tool' && <button onClick={() => send({ type: 'DayAction', action: { kind: 'DeployCard', cardId: id } })}>Deploy tool</button>}
                    {family === 'worldPower' && <button onClick={() => send({ type: 'DayAction', action: { kind: 'DeployCard', cardId: id, situationId: sit } })}>Deploy power</button>}
                  </span>
                </div>
              );
            }) : <p className="muted">No cards in hand.</p>;
          })()}
          <h3>Other Day actions</h3>
          <div className="row">
            {seat === 'world' && <button onClick={() => send({ type: 'DayAction', action: { kind: 'SteerSituation', situationId: actionSit || state.situations.find((s: any) => s.live)?.id } })}>Steer here</button>}
            {seat === 'world' && <>
              <select aria-label="Introduce Situation" value={queuePick || state.queue[0] || ''} onChange={(e) => setQueuePick(e.target.value)}>
                {state.queue.slice(0, 2).map((id: string) => <option key={id} value={id}>{situationName(data, id)}</option>)}
              </select>
              <button onClick={() => send({ type: 'DayAction', action: { kind: 'IntroduceSituation', queueCardId: queuePick || state.queue[0] } })}>Introduce</button>
            </>}
            {seat === 'world' && <>
              <select aria-label="Seal stage" value={sealStage} onChange={(e) => setSealStage(e.target.value as any)}><option value="approach">Approach</option><option value="undertaking">Undertaking</option><option value="securing">Securing</option></select>
              <select aria-label="Seal route" value={sealRoute} onChange={(e) => setSealRoute(e.target.value as any)}><option value="A">Route A</option><option value="B">Route B</option></select>
              <button onClick={() => send({ type: 'DayAction', action: { kind: 'SealRoute', situationId: actionSit || state.situations.find((s: any) => s.live)?.id, stage: sealStage, route: sealRoute } })}>Seal route</button>
            </>}
          </div>
          {seat === 'troupe' && (me.resources?.intelBySituation && Object.values(me.resources.intelBySituation).some((n: any) => n > 0)) && (
            <div className="row">
              <select aria-label="Intel Situation" value={intelSit || actionSit || ''} onChange={(e) => setIntelSit(e.target.value)}>
                <option value="">Situation…</option>
                {state.situations.filter((s: any) => s.live !== false).map((s: any) => <option key={s.id} value={s.id}>{situationName(data, s.definitionId)} ({me.resources.intelBySituation[s.id] ?? 0} Intel)</option>)}
              </select>
              <select aria-label="Intel target" value={intelItem} onChange={(e) => setIntelItem(e.target.value)}>
                <option value="">face-down item…</option>
                {intelItems.map((i) => <option key={i.id} value={i.id}>{i.name}</option>)}
              </select>
              <button disabled={!intelItem || !(intelSit || actionSit)} onClick={() => send({ type: 'SpendIntel', situationId: intelSit || actionSit, itemId: intelItem })}>Spend Intel</button>
            </div>
          )}
          {myPlans.length > 0 && (
            <div className="row">
              <select aria-label="Reclaim Plan" value={reclaimPick} onChange={(e) => setReclaimPick(e.target.value)}>
                <option value="">prepared Plan…</option>
                {myPlans.map((p: any) => <option key={p.instanceId ?? p.cardId} value={p.instanceId ?? p.cardId}>{cardName(data, p.cardId)}</option>)}
              </select>
              <button disabled={!reclaimPick} onClick={() => send({ type: 'DayAction', action: { kind: 'ReclaimPlan', planId: reclaimPick } })}>Reclaim Plan</button>
            </div>
          )}
          {seat === 'world' && relocatables.length > 0 && (
            <div className="row">
              <select aria-label="Relocate piece" value={relocatePiece} onChange={(e) => setRelocatePiece(e.target.value)}>
                <option value="">power/specialist…</option>
                {relocatables.map((r: any) => <option key={r.id} value={r.id}>{r.rulesName}</option>)}
              </select>
              <select aria-label="Relocate destination" value={relocateDest} onChange={(e) => setRelocateDest(e.target.value)}>
                <option value="">destination…</option>
                {state.situations.filter((s: any) => s.live !== false).map((s: any) => <option key={s.id} value={s.id}>{situationName(data, s.definitionId)}</option>)}
              </select>
              <button disabled={!relocatePiece || !relocateDest} onClick={() => send({ type: 'DayAction', action: { kind: 'RelocatePiece', pieceId: relocatePiece, destinationSituationId: relocateDest } })}>Relocate</button>
            </div>
          )}
          <div className="row">
            <select value={person} onChange={(e) => setPerson(e.target.value)}><option value="">person…</option>{troupe.creatures.map((c: any) => <option key={c.id} value={c.id}>{c.rulesName} (effort {c.effort ?? 0})</option>)}</select>
            {seat === 'troupe' && <button disabled={!person} onClick={() => send({ type: 'DayAction', action: { kind: 'Reconnoitre', creatureId: person, situationId: actionSit || state.situations.find((s: any) => s.live)?.id, mode: 'intel' } })}>Reconnoitre</button>}
            {seat === 'troupe' && <button disabled={!person} onClick={() => send({ type: 'DayAction', action: { kind: 'Rest', creatureId: person } })}>Rest</button>}
            {seat === 'troupe' && <button disabled={!person} onClick={() => send({ type: 'DayAction', action: { kind: 'Distil', creatureId: person } })}>Distil</button>}
            {seat === 'troupe' && <>
              <select aria-label="Disperse target" value={disperseTarget} onChange={(e) => setDisperseTarget(e.target.value)}>
                <option value="">World piece here…</option>
                {dispersables.map((r: any) => <option key={r.id} value={r.id}>{r.rulesName}</option>)}
              </select>
              <button disabled={!person || !disperseTarget} onClick={() => send({ type: 'DayAction', action: { kind: 'Disperse', creatureId: person, targetId: disperseTarget } })}>Disperse</button>
            </>}
          </div>
          <div className="row">
            {held.length > 0 && <select value={hireCap} onChange={(e) => setHireCap(e.target.value)}>{CAPS.map((c) => <option key={c} value={c}>{c}</option>)}</select>}
            {held.map((h: any) => <button key={h.id} onClick={() => send({ type: 'DayAction', action: { kind: 'HireGrog', holdingId: h.id, choices: { capability: hireCap } } })}>Hire at {h.rulesName}</button>)}
            {seat === 'world' && worldHoldings.length > 0 && <>
              <select aria-label="World holding" value={worldHolding || worldHoldings[0]?.id || ''} onChange={(e) => setWorldHolding(e.target.value)}>
                {worldHoldings.map((h: any) => <option key={h.id} value={h.id}>{h.rulesName}</option>)}
              </select>
              <button onClick={() => send({ type: 'DayAction', action: { kind: 'HireGrog', holdingId: worldHolding || worldHoldings[0]?.id, choices: { capability: hireCap } } })}>World Hire</button>
            </>}
            {seat === 'world' && <select value={profile} onChange={(e) => setProfile(e.target.value)}><option value="">specialist…</option>{data.cards.filter((c: any) => c.family === 'specialist').map((c: any) => <option key={c.id} value={c.id}>{c.rulesName}</option>)}</select>}
            {seat === 'world' && <button disabled={!profile} onClick={() => send({ type: 'DayAction', action: { kind: 'RecruitSpecialist', situationId: actionSit || state.situations.find((s: any) => s.live)?.id, profileId: profile, faceDown: true } })}>Recruit</button>}
          </div>
          <details><summary>Contain / Demobilise</summary>
            <div className="row">{activePowers.map((p: any) => <span key={p.id}><button onClick={() => send({ type: 'DayAction', action: { kind: 'ContainPower', powerId: p.id } })}>Contain {p.rulesName}</button><button onClick={() => send({ type: 'DayAction', action: { kind: 'DemobilisePower', powerId: p.id } })}>Demobilise {p.rulesName}</button></span>)}</div>
          </details>
        </fieldset>
      )}

      {phase.kind === 'day' && isActor && (
        <div className="row">
          <button disabled={!concedeConfirm} onClick={() => send({ type: 'ConcedeMatch' })}>Concede match</button>
          <label className="check"><input type="checkbox" checked={concedeConfirm} onChange={(e) => setConcedeConfirm(e.target.checked)} /> confirm</label>
        </div>
      )}

      {phase.kind === 'dusk' && phase.stage === 'discard' && me && (
        <div className="form">
          <p>Discard down to seven cards (yours: {me.hand.length}).</p>
          {!me.hand.length && <p className="muted">No cards to discard.</p>}
          {me.hand.map((cardId: string, i: number) => (
            <label key={`${cardId}-${i}`} className="check"><input type="checkbox" checked={cardPick.includes(i)} onChange={(e) => setCardPick(e.target.checked ? [...cardPick, i] : cardPick.filter((c) => c !== i))} />{cardName(data, cardId)}</label>
          ))}
          <button disabled={me.hand.length <= 7 || cardPick.length !== me.hand.length - 7} onClick={() => { send({ type: 'SubmitDiscards', cardIds: cardPick.map((i) => me.hand[i]) }); setCardPick([]); }}>Submit discards</button>
        </div>
      )}
      {phase.kind === 'dusk' && phase.stage !== 'discard' && seat === 'troupe' && (
        <div className="form">
          <p>Commit an endeavour or decline.</p>
          <select aria-label="Commit target" value={target} onChange={(e) => setTarget(e.target.value)}><option value="">target Situation…</option>{state.situations.filter((s: any) => s.live !== false).map((s: any) => <option key={s.id} value={s.id}>{s.id} — {s.definitionId} @ {s.position}</option>)}</select>
          <div className="checks">{troupe.creatures.filter((c: any) => (c.effort ?? 0) > 0).map((c: any) => <label key={c.id} className="check"><input type="checkbox" checked={party.includes(c.id)} onChange={(e) => setParty(e.target.checked ? [...party, c.id].slice(0, 3) : party.filter((x) => x !== c.id))} />{c.rulesName} (effort {c.effort})</label>)}</div>
          <div className="checks">{carriedItems.map((c: any) => <label key={c.id} className="check"><input type="checkbox" checked={carried.includes(c.id)} onChange={(e) => setCarried(e.target.checked ? [...carried, c.id].slice(0, 2) : carried.filter((x) => x !== c.id))} />{c.rulesName}</label>)}</div>
          <div className="row"><button className="primary" disabled={!target || party.length < 1} onClick={() => send({ type: 'CommitEndeavour', situationId: target, party, carried })}>Commit Night</button><button onClick={() => send({ type: 'DeclineEndeavour' })}>Decline Night</button></div>
        </div>
      )}

      {phase.kind === 'night' && !attempt && nightAction && seat === 'troupe' && (
        <div className="form">
          <p><strong>{nightAction.kind === 'regroup' ? 'Regroup' : 'Reconnoitre'} declared.</strong> You may invoke one eligible Reply, or decline.</p>
          <div className="row">
            <button onClick={() => send({ type: 'DeclineReply' })}>Decline Reply</button>
            <select value={planPick} onChange={(e) => setPlanPick(e.target.value)}>
              <option value="">eligible Reply…</option>
              {myPlans.filter((p: any) => { const w = data.byId[p.cardId]?.window; return w?.kind === 'reply' && String(w.text ?? '').toLowerCase().includes(nightAction.kind); }).map((p: any) => <option key={p.instanceId ?? p.cardId} value={p.instanceId ?? p.cardId}>{cardName(data, p.cardId)}</option>)}
              {(troupe.hand ?? []).filter((c: string) => { const w = data.byId[c]?.window; return w?.kind === 'reply' && String(w.text ?? '').toLowerCase().includes(nightAction.kind); }).map((c: string, i: number) => <option key={`hand-${c}-${i}`} value={c}>hand: {cardName(data, c)} ({Number(data.byId[c]?.cost ?? 0)} Supplies)</option>)}
            </select>
            <button disabled={!planPick} onClick={() => send({ type: 'InvokeReply', planId: planPick })}>Invoke Reply</button>
          </div>
        </div>
      )}

      {phase.kind === 'night' && !attempt && !nightAction && seat === 'troupe' && state.activeSeat === 'troupe' && (
        <div className="form">
          <p className="muted">Night beats remaining: {state.night?.beatsRemaining}. Stage: {state.night?.stage}.</p>
          {activeSit && (() => {
            const def: any = data.byId[activeSit.definitionId];
            const panel = def?.positions?.[activeSit.position - 1];
            const stage = state.night?.stage ?? 'approach';
            const routes = panel?.routes?.[stage];
            if (!routes) return null;
            const text = (r: any) => (r.capabilities ?? []).map((c: any) => `${c.capability} ${c.level}`).join(' AND ');
            return <p className="muted">{stage} routes — A: {text(routes.A)}; B: {text(routes.B)}</p>;
          })()}
          <div className="row"><select aria-label="Challenge route" value={route} onChange={(e) => setRoute(e.target.value as 'A' | 'B')}><option value="A">Route A</option><option value="B">Route B</option></select>
            <select aria-label="Challenge leader" value={leader} onChange={(e) => setLeader(e.target.value)}><option value="">leader…</option>{committed.map((c: any) => <option key={c.id} value={c.id}>{c.rulesName}</option>)}</select>
            <button className="primary" disabled={!leader} onClick={() => send({ type: 'NightAction', action: { kind: 'Challenge', route, leaderId: leader } })}>Challenge</button>
          </div>
          <div className="row"><select value={anchorTarget} onChange={(e) => setAnchorTarget(e.target.value)}><option value="">anchor target…</option>
              {activeSit && [...(activeSit.zone.powerSlot ? [activeSit.zone.powerSlot] : []), ...activeSit.zone.support].filter((r: any) => r.face === 'up' && r.kind !== 'holding' && (r.kind === 'grog' || data.byId[r.definitionId]?.anchor)).map((r: any) => <option key={r.id} value={r.id}>{r.rulesName}</option>)}
            </select><button disabled={!leader || !anchorTarget} onClick={() => send({ type: 'NightAction', action: { kind: 'WorkAnchor', targetId: anchorTarget, leaderId: leader, ...(activeSit && [...(activeSit.zone.powerSlot ? [activeSit.zone.powerSlot] : []), ...activeSit.zone.support].find((r: any) => r.id === anchorTarget)?.kind === 'grog' ? { grogPair: { a: 'lore', b: 'influence' } } : {}) } })}>Work anchor</button></div>
          <div className="row"><select aria-label="Night action person" value={leader} onChange={(e) => setLeader(e.target.value)}><option value="">person…</option>{committed.map((c: any) => <option key={c.id} value={c.id}>{c.rulesName}</option>)}</select>
            <button disabled={!leader} onClick={() => send({ type: 'NightAction', action: { kind: 'Regroup', personId: leader } })}>Regroup</button>
            <button disabled={!leader} onClick={() => send({ type: 'NightAction', action: { kind: 'Reconnoitre', personId: leader, mode: 'intel' } })}>Reconnoitre (Intel)</button>
            <button disabled={!leader} onClick={() => send({ type: 'NightAction', action: { kind: 'Withdraw', personId: leader } })}>Withdraw</button>
          </div>
        </div>
      )}

      {phase.kind === 'night' && attempt && (
        <div className="form">
          <p className="muted">Attempt step {attempt.step} · stage {attempt.stage} · {attempt.kind}.</p>
          {attempt.step === '1b' && <button onClick={() => send({ type: 'FinishStep1bIntel' })}>Finish Intel window</button>}
          {attempt.step === 2 && seat === 'world' && (
            <div>
              <button onClick={() => send({ type: 'DeclineIntervention' })}>Decline intervention</button>
              <select value={interventionSource} onChange={(e) => setInterventionSource(e.target.value)}>
                <option value="">intervention source…</option>
                {activeSit?.zone?.powerSlot && <option value={`power:${activeSit.zone.powerSlot.id}`}>power: {activeSit.zone.powerSlot.rulesName}</option>}
                {activeSit?.zone?.support?.filter((r: any) => r.kind === 'specialist' || r.kind === 'grog').map((r: any) => <option key={r.id} value={`${r.kind === 'grog' ? 'worldGrog' : 'specialist'}:${r.id}`}>{r.rulesName}</option>)}
                {world.preparedPlans?.map((p: any) => <option key={p.instanceId ?? p.cardId} value={`preparedPlan:${p.instanceId ?? p.cardId}`}>prepared Plan: {p.knownIdentity ? cardName(data, p.cardId) : `marker ${p.marker}`}</option>)}
                {(world.hand ?? []).filter((c: string) => (data.byId[c] as any)?.window?.kind === 'intervention').map((c: string, i: number) => <option key={`worldhand-${c}-${i}`} value={`handPlan:${c}`}>hand: {cardName(data, c)} ({Number((data.byId[c] as any)?.cost ?? 0)} Supplies)</option>)}
                <option value="complicate:complicate">Complicate (+1 clause, 2 Supplies)</option>
              </select>
              {interventionInfo?.stun && <select aria-label="Stun target" value={choiceTargetId} onChange={(e) => setChoiceTargetId(e.target.value)}><option value="">Stun target…</option>{troupe.creatures.map((c: any) => <option key={c.id} value={c.id}>{c.rulesName}</option>)}</select>}
              {interventionInfo?.suppress && <select aria-label={interventionInfo.suppress.scope === 'person' ? 'Suppressed person' : 'Suppressed carried item'} value={choiceTargetId} onChange={(e) => setChoiceTargetId(e.target.value)}>
                <option value="">{interventionInfo.suppress.scope === 'person' ? 'suppressed person…' : 'suppressed carried item…'}</option>
                {(interventionInfo.suppress.scope === 'person' ? committed.map((c: any) => ({ id: c.id, name: c.rulesName })) : carriedItems.map((c: any) => ({ id: c.id, name: c.rulesName || cardName(data, c.definitionId) }))).map((o: any) => <option key={o.id} value={o.id}>{o.name}</option>)}
              </select>}
              {interventionInfo?.restrict && <><select aria-label="Restricted person" value={choiceTargetId} onChange={(e) => setChoiceTargetId(e.target.value)}><option value="">restricted person…</option>{committed.filter((c: any) => c.id !== attempt?.leaderId).map((c: any) => <option key={c.id} value={c.id}>{c.rulesName}</option>)}</select>
                <select aria-label="Restricted capability" value={choiceCapability} onChange={(e) => setChoiceCapability(e.target.value)}><option value="">restricted capability…</option>{CAPS.map((c) => <option key={c} value={c}>{c}</option>)}</select></>}
              {interventionInfo?.contain && <select aria-label="Contain power" value={choicePowerId} onChange={(e) => setChoicePowerId(e.target.value)}><option value="">power to contain…</option>{activePowers.concat((state.reserve ?? []).filter((r: any) => r.kind === 'power')).filter((p: any) => (p.strain ?? 0) > 0).map((p: any) => <option key={p.id} value={p.id}>{p.rulesName} (Strain {p.strain})</option>)}</select>}
              {interventionInfo?.forcedAdvance && <select aria-label="Advanced Situation" value={choiceSituationId} onChange={(e) => setChoiceSituationId(e.target.value)}><option value="">Situation to advance…</option>{state.situations.filter((s: any) => s.live !== false).map((s: any) => <option key={s.id} value={s.id}>{s.id} — {situationName(data, s.definitionId)} @ {s.position}</option>)}</select>}
              {interventionInfo?.raiseChoice && <select aria-label="Capability to raise" value={choiceCapability} onChange={(e) => setChoiceCapability(e.target.value)}><option value="">capability to raise…</option>{CAPS.map((c) => <option key={c} value={c}>{c}</option>)}</select>}
              {(interventionSource.startsWith('worldGrog:') || interventionSource.startsWith('complicate:')) && <select aria-label="Requirement to raise" value={choiceCapability} onChange={(e) => setChoiceCapability(e.target.value)}><option value="">requirement to raise…</option>{requirementCapabilities.map((c) => <option key={c} value={c}>{c}</option>)}</select>}
              {interventionInfo?.replace && <><select aria-label="Clause to replace" value={choiceCapability} onChange={(e) => setChoiceCapability(e.target.value)}><option value="">level-1 clause to replace…</option>{requirementCapabilities.map((c) => <option key={c} value={c}>{c}</option>)}</select><select aria-label="New capability" value={choiceNewCapability} onChange={(e) => setChoiceNewCapability(e.target.value)}><option value="">absent capability…</option>{CAPS.filter((c) => !requirementCapabilities.includes(c)).map((c) => <option key={c} value={c}>{c}</option>)}</select></>}
              {interventionInfo?.exchange && <><select aria-label="First clause" value={choiceCapability} onChange={(e) => setChoiceCapability(e.target.value)}><option value="">first clause…</option>{requirementCapabilities.map((c) => <option key={c} value={c}>{c}</option>)}</select><select aria-label="Second clause" value={choiceCapability2} onChange={(e) => setChoiceCapability2(e.target.value)}><option value="">second clause…</option>{requirementCapabilities.filter((c) => c !== (choiceCapability || requirementCapabilities[0])).map((c) => <option key={c} value={c}>{c}</option>)}</select></>}
              <div className="row"><select value={payment} onChange={(e) => setPayment(e.target.value as 'safe' | 'overdrive')}><option value="safe">safe</option><option value="overdrive">overdrive</option></select>
                <button disabled={!interventionSource} onClick={() => { const [kind, id] = interventionSource.split(':'); send({ type: 'DeclareIntervention', sourceKind: kind, sourceId: id, payment, choices: interventionChoices() }); }}>Declare intervention</button></div>
              <p className="muted">Targeted sources show the required named choices above; other bespoke cases can use the advanced command box.</p>
            </div>
          )}
          {attempt.step === '2b' && <div className="row">{(attempt.intervention?.forcedOptions ?? []).map((o: string) => <button key={o} onClick={() => send({ type: 'ResolveForcedChoice', option: o })}>{o}</button>)}</div>}
          {attempt.step === 3 && (
            <div className="form">
              <button onClick={() => send({ type: 'DeclineReply' })}>Decline Reply</button>
              <select value={planPick} onChange={(e) => setPlanPick(e.target.value)}><option value="">prepared Plan…</option>{myPlans.map((p: any) => <option key={p.instanceId ?? p.cardId} value={p.instanceId ?? p.cardId}>{cardName(data, p.cardId)}</option>)}
                {(troupe.hand ?? []).filter((c: string) => (data.byId[c] as any)?.window?.kind === 'reply').map((c: string, i: number) => <option key={`hand-${c}-${i}`} value={c}>hand: {cardName(data, c)} ({Number((data.byId[c] as any)?.cost ?? 0)} Supplies)</option>)}</select>
              <button disabled={!planPick} onClick={() => send({ type: 'InvokeReply', planId: planPick })}>Invoke Reply</button>
            </div>
          )}
          {attempt.step === 5 && (
            <div className="form">
              <input aria-label="Leader capability" value={leaderCap} onChange={(e) => setLeaderCap(e.target.value)} list="caps" placeholder="leader capability" />
              <datalist id="caps">{CAPS.map((c) => <option key={c} value={c} />)}</datalist>
              <select value={assistant} onChange={(e) => setAssistant(e.target.value)}><option value="">assistant…</option>{committed.filter((c: any) => c.id !== attempt.leaderId).map((c: any) => <option key={c.id} value={c.id}>{c.rulesName}</option>)}</select>
              <input value={assistantCap} onChange={(e) => setAssistantCap(e.target.value)} list="caps" placeholder="assistant capability" />
              <select value={external} onChange={(e) => setExternal(e.target.value)}><option value="">external source…</option>{carriedItems.map((c: any) => <option key={c.id} value={c.id}>{c.rulesName || cardName(data, c.definitionId)}</option>)}{attempt.reply?.planId && <option value={attempt.reply.planId}>Reply Plan</option>}</select>
              <input value={externalCap} onChange={(e) => setExternalCap(e.target.value)} list="caps" placeholder="external capability" />
              <select value={boost} onChange={(e) => setBoost(e.target.value)}><option value="">no boost</option><option value="push">push (+1, Fatigue)</option><option value="vis">spend Vis (+1 Magic)</option></select>
              {boost && <select aria-label="Boost target" value={boostTarget} onChange={(e) => setBoostTarget(e.target.value)}><option value="">boost target…</option>{committed.map((c: any) => <option key={c.id} value={c.id}>{c.rulesName}</option>)}</select>}
              <input value={answerCap} onChange={(e) => setAnswerCap(e.target.value)} list="caps" placeholder="clause-answer capability (if required)" />
              <button className="primary" onClick={() => send({ type: 'AllocateSources', leaderCapability: leaderCap, ...(assistant ? { assistantId: assistant, assistantCapability: assistantCap } : {}), ...(external ? { externalId: external, externalCapability: externalCap } : {}), ...(boost ? { boost } : {}), ...(boost && boostTarget ? { boostTargetId: boostTarget } : {}), ...(answerCap ? { clauseAnswerCapability: answerCap } : {}) })}>Allocate & pay</button>
            </div>
          )}
          {attempt.step === 7 && <div className="row"><button onClick={() => send({ type: 'ConcedeOrFail', choice: 'concede' })}>Concede clauses</button><button onClick={() => send({ type: 'ConcedeOrFail', choice: 'fail' })}>Fail attempt</button></div>}
        </div>
      )}

      {phase.kind === 'aftermath' && state.aftermath?.step === 1 && (
        <div className="form"><p>World may discharge responses (1 response + 1 Supply per Strain).</p>
          {strains.map((p: any) => <button key={p.id} onClick={() => send({ type: 'AftermathChoice', choice: { kind: 'discharge', powerId: p.id } })}>Discharge {p.rulesName}</button>)}
          <button onClick={() => send({ type: 'AftermathChoice', choice: { kind: 'endStep1' } })}>End step 1</button>
        </div>
      )}
      {phase.kind === 'aftermath' && state.aftermath?.decision && (
        <div className="form">
          <h3>Aftermath decision: {state.aftermath.decision.kind}</h3>
          {state.aftermath.decision.kind === 'troupeReward' && (
            <div>
              <p>The covenant is full. Discard a holding to keep the reward, or lose it.</p>
              <select value={target} onChange={(e) => setTarget(e.target.value)}>{state.covenant.holdings.map((h: any) => <option key={h.id} value={h.id}>{h.rulesName}</option>)}</select>
              <button onClick={() => send({ type: 'AftermathChoice', choice: { kind: 'troupeReward', ...(target ? { discardHoldingId: target } : {}) } })}>{target ? 'Discard & gain reward' : 'Lose reward'}</button>
              {!target && <button onClick={() => send({ type: 'AftermathChoice', choice: { kind: 'troupeReward' } })}>Lose reward</button>}
            </div>
          )}
          {state.aftermath.decision.kind === 'worldRewards' && (
            <div>
              <p>Place each reward holding into a free live zone, or the reserve. Use the buttons for quick defaults.</p>
              <button onClick={() => send({ type: 'AftermathChoice', choice: { kind: 'worldRewards', placements: state.aftermath.decision.rewards.map((definitionId: string) => ({ definitionId, situationId: null })) } })}>All to reserve</button>
              <button onClick={() => {
                const used = new Set<string>();
                const placements = state.aftermath.decision.rewards.map((definitionId: string) => {
                  const zone = state.situations.find((s: any) => s.live !== false && !s.zone.holding && !used.has(s.id));
                  if (zone) { used.add(zone.id); return { definitionId, situationId: zone.id }; }
                  return { definitionId, situationId: null };
                });
                send({ type: 'AftermathChoice', choice: { kind: 'worldRewards', placements } });
              }}>Place in first free zones</button>
            </div>
          )}
          {state.aftermath.decision.kind === 'cap' && (
            <div>
              <p>Select whole Situation-income awards, up to {state.aftermath.decision.cap}, as close to the cap as possible.</p>
              {state.aftermath.decision.candidates.map((c: any) => <label key={c.id} className="check"><input type="checkbox" checked={capPick.includes(c.id)} onChange={(e) => setCapPick(e.target.checked ? [...capPick, c.id] : capPick.filter((x) => x !== c.id))} />{c.source} {c.amount} ({c.situationId || c.id})</label>)}
              <button onClick={() => { send({ type: 'AftermathChoice', choice: { kind: 'cap', pointIds: capPick } }); setCapPick([]); }}>Pay selected ({state.aftermath.decision.candidates.filter((c: any) => capPick.includes(c.id)).reduce((n: number, c: any) => n + c.amount, 0)}/{state.aftermath.decision.cap})</button>
            </div>
          )}
          {state.aftermath.decision.kind === 'sacrifice' && (
            <div>
              <p>Choose exactly {state.aftermath.decision.count} live Situation(s) to sacrifice.</p>
              {state.aftermath.decision.situations.map((id: string) => <label key={id} className="check"><input type="checkbox" checked={sacPick.includes(id)} onChange={(e) => setSacPick(e.target.checked ? [...sacPick, id] : sacPick.filter((x) => x !== id))} />{id}</label>)}
              <button disabled={sacPick.length !== state.aftermath.decision.count} onClick={() => { send({ type: 'AftermathChoice', choice: { kind: 'sacrifice', situationIds: sacPick } }); setSacPick([]); }}>Sacrifice selected</button>
            </div>
          )}
        </div>
      )}

      {phase.kind === 'ended' && (
        <div className="form">
          <h3>Game over — {state.phase.result?.winner === 'draw' ? 'draw' : state.phase.result?.winner === 'world' ? 'World wins' : state.phase.result?.winner === 'troupe' ? 'Troupe wins' : 'ended'}</h3>
          <p className="muted">Troupe {state.phase.result?.troupeScore ?? 0} — World {state.phase.result?.worldScore ?? 0}{state.phase.result?.reason ? ` · ${state.phase.result.reason}` : ''}</p>
        </div>
      )}

      <details><summary>Advanced command</summary>
        <textarea value={jsonCmd} onChange={(e) => setJsonCmd(e.target.value)} placeholder='{"type":"DayAction","action":{"kind":"SteerSituation","situationId":"s1"}}' />
        <button onClick={() => { try { send(JSON.parse(jsonCmd)); } catch { /* ignore */ } }}>Send JSON command</button>
      </details>
    </section>
  );
}

function describeEvent(e: any): string {
  const type = String(e.type ?? '').replace(/([a-z])([A-Z])/g, '$1 $2');
  const p = e.payload ?? {};
  const bits: string[] = [];
  for (const key of ['seat','amount','count','capability','outcome','stage','position','reason','rulesName','definitionId','situationId','cardId','marker','intel','score']) {
    if (p[key] !== undefined && p[key] !== null && typeof p[key] !== 'object') bits.push(`${key}: ${p[key]}`);
  }
  return bits.length ? `${type} — ${bits.join(', ')}` : type;
}

function EventLog({ events }: { events: any[] }) {
  return (
    <section className="card log">
      <h2>Event log</h2>
      <div className="loglist">
        {events.slice(-80).reverse().map((e) => <div key={e.seq}>{describeEvent(e)}</div>)}
      </div>
    </section>
  );
}
