import { useEffect, useMemo, useRef, useState } from 'react';
import { api, socketUrl, type Session, type TableInfo } from './api.ts';

type AnyState = any;

function useGameSocket(session: Session) {
  const [state, setState] = useState<AnyState>(null);
  const [legal, setLegal] = useState<any[]>([]);
  const [events, setEvents] = useState<any[]>([]);
  const [error, setError] = useState('');
  const [connected, setConnected] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    let closed = false;
    const ws = new WebSocket(socketUrl(session.gameId, session.token));
    wsRef.current = ws;
    ws.onopen = () => setConnected(true);
    ws.onclose = () => { if (!closed) setConnected(false); };
    ws.onerror = () => setError('connection error');
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.type === 'welcome') { setState(data.state); setLegal(data.legal ?? []); }
      if (data.type === 'events') {
        setState(data.state); setLegal(data.legal ?? []);
        setEvents((prev) => {
          const known = new Set(prev.map((e) => e.seq));
          return [...prev, ...(data.events ?? []).filter((e: any) => !known.has(e.seq))];
        });
      }
      if (data.type === 'error') setError(`${data.code}: ${data.message}`);
    };
    return () => { closed = true; ws.close(); };
  }, [session.gameId, session.token]);

  const send = (command: any) => {
    if (!wsRef.current || wsRef.current.readyState !== 1) { setError('Not connected.'); return; }
    wsRef.current.send(JSON.stringify({ type: 'command', command }));
  };
  return { state, legal, events, error, connected, send, setError };
}

export function Game({ session, onLeave }: { session: Session; onLeave: () => void }) {
  const { state, legal, events, error, connected, send, setError } = useGameSocket(session);
  const [table, setTable] = useState<TableInfo | null>(null);
  const [starting, setStarting] = useState(false);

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
        <button onClick={onLeave}>Leave</button>
      </header>
      {error && <div className="banner error" onClick={() => setError('')}>{error}</div>}
      {!state && (
        <section className="card waiting">
          <h2>Waiting for the table</h2>
          <p>Game id: <code>{session.gameId}</code></p>
          <p>Invite code: <code>{session.inviteCode ?? table?.inviteCode ?? '—'}</code></p>
          <p className="muted">Seats: Troupe {table?.seats.troupe ?? '—'} · World {table?.seats.world ?? '—'}</p>
          {session.seat === 'troupe' && <button className="primary" disabled={starting || !table?.seats.world} onClick={startGame}>{table?.seats.world ? 'Start game' : 'Waiting for the World player…'}</button>}
        </section>
      )}
      {state && (
        <div className="layout">
          <Board state={state} session={session} />
          <aside className="side">
            <CommandPanel state={state} legal={legal} session={session} send={send} />
              <EventLog events={events} />
          </aside>
        </div>
      )}
    </div>
  );
}

function Board({ state, session }: { state: AnyState; session: Session }) {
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
            <div className="sittop"><strong>{sit.position}</strong> <span>{sit.definitionId}</span> <span className="pill">{sit.tier}</span></div>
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

function CommandPanel({ state, legal, session, send }: { state: AnyState; legal: any[]; session: Session; send: (c: any) => void }) {
  const phase = state.phase;
  const seat = session.seat;
  const isActor = seat !== 'observer';
  const troupe = state.players.troupe;
  const world = state.players.world;
  const activeSit = state.situations.find((s: any) => s.id === state.night?.targetSituationId);
  const attempt = state.pending?.attempt;
  const [cardPick, setCardPick] = useState<string[]>([]);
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
  const [answerCap, setAnswerCap] = useState('');
  const [planPick, setPlanPick] = useState('');
  const [interventionSource, setInterventionSource] = useState('');
  const [payment, setPayment] = useState<'safe' | 'overdrive'>('safe');
  const [specProfile, setSpecProfile] = useState('');
  const [specSit, setSpecSit] = useState('');
  const [jsonCmd, setJsonCmd] = useState('');
  const setupLegal = legal.find((d) => d.commandType === 'PlaceOpeningSpecialist');
  const profiles: string[] = setupLegal?.input?.profiles ?? [];
  const setupSits: string[] = setupLegal?.input?.situations ?? [];
  const committed = (state.night?.party ?? []).map((id: string) => troupe.creatures.find((c: any) => c.id === id)).filter(Boolean);
  const myPlans = troupe.preparedPlans ?? [];
  const carriedItems = [...(state.equipment ?? []), ...(state.covenant?.grogs ?? [])];
  const held = state.covenant?.holdings ?? [];
  const canAct = isActor && (phase.kind !== 'day' || state.activeSeat === seat);
  const activePowers = (state.situations ?? []).flatMap((s: any) => s.zone.powerSlot ? [{ ...s.zone.powerSlot, situationId: s.id }] : []);
  const strains = [...activePowers, ...(state.reserve ?? []).filter((r: any) => r.kind === 'power')].filter((p: any) => (p.strain ?? 0) > 0);

  if (seat === 'observer') return <section className="card"><h2>Observer</h2><p className="muted">You are watching this table. Commands are disabled.</p></section>;

  return (
    <section className="card">
      <h2>Actions</h2>
      {phase.kind === 'setup' && (
        <div className="form">
          <p className="muted">World places up to three opening specialists, then finishes placement.</p>
          <select value={specProfile || profiles[0] || ''} onChange={(e) => setSpecProfile(e.target.value)}>{profiles.map((p) => <option key={p} value={p}>{p}</option>)}</select>
          <select value={specSit || setupSits[0] || ''} onChange={(e) => setSpecSit(e.target.value)}>{setupSits.map((p) => <option key={p} value={p}>{p}</option>)}</select>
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
        <div className="form">
          <p className="muted">{state.activeSeat === seat ? 'Your turn — one action or pass.' : 'Waiting for the other player…'}</p>
          <div className="row">
            <button onClick={() => send({ type: 'Pass' })}>Pass</button>
            <button onClick={() => send({ type: 'DayAction', action: { kind: 'GainSupplies' } })}>Gain Supplies</button>
            <button onClick={() => send({ type: 'DayAction', action: { kind: 'DrawCard' } })}>Draw card</button>
          </div>
          <details><summary>More Day actions (JSON)</summary><p className="muted">Use the advanced command box below for Steer, Introduce, Seal, Recruit, Hire, Prepare, Deploy, etc.</p></details>
        </div>
      )}

      {phase.kind === 'dusk' && phase.stage === 'discard' && (
        <div className="form">
          <p>Discard down to seven cards (yours: {troupe.hand.length}).</p>
          {troupe.hand.map((cardId: string, i: number) => (
            <label key={cardId + i} className="check"><input type="checkbox" checked={cardPick.includes(cardId)} onChange={(e) => setCardPick(e.target.checked ? [...cardPick, cardId] : cardPick.filter((c) => c !== cardId))} />{cardId}</label>
          ))}
          <button onClick={() => { send({ type: 'SubmitDiscards', cardIds: cardPick }); setCardPick([]); }}>Submit discards</button>
        </div>
      )}
      {phase.kind === 'dusk' && phase.stage !== 'discard' && seat === 'troupe' && (
        <div className="form">
          <p>Commit an endeavour or decline.</p>
          <select value={target} onChange={(e) => setTarget(e.target.value)}><option value="">target Situation…</option>{state.situations.filter((s: any) => s.live !== false).map((s: any) => <option key={s.id} value={s.id}>{s.id} — {s.definitionId} @ {s.position}</option>)}</select>
          <div className="checks">{troupe.creatures.filter((c: any) => (c.effort ?? 0) > 0).map((c: any) => <label key={c.id} className="check"><input type="checkbox" checked={party.includes(c.id)} onChange={(e) => setParty(e.target.checked ? [...party, c.id].slice(0, 3) : party.filter((x) => x !== c.id))} />{c.rulesName} (effort {c.effort})</label>)}</div>
          <div className="checks">{carriedItems.map((c: any) => <label key={c.id} className="check"><input type="checkbox" checked={carried.includes(c.id)} onChange={(e) => setCarried(e.target.checked ? [...carried, c.id].slice(0, 2) : carried.filter((x) => x !== c.id))} />{c.rulesName}</label>)}</div>
          <div className="row"><button className="primary" disabled={!target || party.length < 1} onClick={() => send({ type: 'CommitEndeavour', situationId: target, party, carried })}>Commit Night</button><button onClick={() => send({ type: 'DeclineEndeavour' })}>Decline Night</button></div>
        </div>
      )}

      {phase.kind === 'night' && !attempt && (
        <div className="form">
          <p>Night beats remaining: {state.night?.beatsRemaining}. Stage: {state.night?.stage}.</p>
          <div className="row"><select value={route} onChange={(e) => setRoute(e.target.value as 'A' | 'B')}><option value="A">Route A</option><option value="B">Route B</option></select>
            <select value={leader} onChange={(e) => setLeader(e.target.value)}><option value="">leader…</option>{committed.map((c: any) => <option key={c.id} value={c.id}>{c.rulesName}</option>)}</select>
            <button className="primary" disabled={!leader} onClick={() => send({ type: 'NightAction', action: { kind: 'Challenge', route, leaderId: leader } })}>Challenge</button>
          </div>
          <div className="row"><select value={leader} onChange={(e) => setLeader(e.target.value)}><option value="">person…</option>{committed.map((c: any) => <option key={c.id} value={c.id}>{c.rulesName}</option>)}</select>
            <button onClick={() => send({ type: 'NightAction', action: { kind: 'Regroup', personId: leader } })}>Regroup</button>
            <button onClick={() => send({ type: 'NightAction', action: { kind: 'Reconnoitre', personId: leader, mode: 'intel' } })}>Reconnoitre (Intel)</button>
            <button onClick={() => send({ type: 'NightAction', action: { kind: 'Withdraw', personId: leader } })}>Withdraw</button>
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
                {world.preparedPlans?.map((p: any) => <option key={p.cardId} value={`preparedPlan:${p.cardId}`}>prepared Plan: {p.cardId}</option>)}
                <option value="complicate:complicate">Complicate (+1 clause, 2 Supplies)</option>
              </select>
              <div className="row"><select value={payment} onChange={(e) => setPayment(e.target.value as 'safe' | 'overdrive')}><option value="safe">safe</option><option value="overdrive">overdrive</option></select>
                <button disabled={!interventionSource} onClick={() => { const [kind, id] = interventionSource.split(':'); send({ type: 'DeclareIntervention', sourceKind: kind, sourceId: id, payment }); }}>Declare intervention</button></div>
              <p className="muted">Some interventions require a named target (Stun, suppression, containment); use the advanced command box with a <code>choices</code> object.</p>
            </div>
          )}
          {attempt.step === '2b' && <div className="row">{(attempt.intervention?.forcedOptions ?? []).map((o: string) => <button key={o} onClick={() => send({ type: 'ResolveForcedChoice', option: o })}>{o}</button>)}</div>}
          {attempt.step === 3 && (
            <div className="form">
              <button onClick={() => send({ type: 'DeclineReply' })}>Decline Reply</button>
              <select value={planPick} onChange={(e) => setPlanPick(e.target.value)}><option value="">prepared Plan…</option>{myPlans.map((p: any) => <option key={p.cardId} value={p.cardId}>{p.cardId}</option>)}</select>
              <button disabled={!planPick} onClick={() => send({ type: 'InvokeReply', planId: planPick })}>Invoke Reply</button>
            </div>
          )}
          {attempt.step === 5 && (
            <div className="form">
              <input value={leaderCap} onChange={(e) => setLeaderCap(e.target.value)} list="caps" placeholder="leader capability" />
              <datalist id="caps">{CAPS.map((c) => <option key={c} value={c} />)}</datalist>
              <select value={assistant} onChange={(e) => setAssistant(e.target.value)}><option value="">assistant…</option>{committed.filter((c: any) => c.id !== attempt.leaderId).map((c: any) => <option key={c.id} value={c.id}>{c.rulesName}</option>)}</select>
              <input value={assistantCap} onChange={(e) => setAssistantCap(e.target.value)} list="caps" placeholder="assistant capability" />
              <select value={external} onChange={(e) => setExternal(e.target.value)}><option value="">external source…</option>{carriedItems.map((c: any) => <option key={c.id} value={c.id}>{c.rulesName}</option>)}{attempt.reply?.planId && <option value={attempt.reply.planId}>Reply Plan</option>}</select>
              <input value={externalCap} onChange={(e) => setExternalCap(e.target.value)} list="caps" placeholder="external capability" />
              <select value={boost} onChange={(e) => setBoost(e.target.value)}><option value="">no boost</option><option value="push">push (+1, Fatigue)</option><option value="vis">spend Vis (+1 Magic)</option></select>
              <input value={answerCap} onChange={(e) => setAnswerCap(e.target.value)} list="caps" placeholder="clause-answer capability (if required)" />
              <button className="primary" onClick={() => send({ type: 'AllocateSources', leaderCapability: leaderCap, ...(assistant ? { assistantId: assistant, assistantCapability: assistantCap } : {}), ...(external ? { externalId: external, externalCapability: externalCap } : {}), ...(boost ? { boost } : {}), ...(answerCap ? { clauseAnswerCapability: answerCap } : {}) })}>Allocate & pay</button>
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

      {phase.kind === 'ended' && <div className="form"><h3>Game over — {state.phase.result?.winner ?? 'ended'}</h3><pre>{JSON.stringify(state.phase.result, null, 2)}</pre></div>}

      <details><summary>Advanced command</summary>
        <textarea value={jsonCmd} onChange={(e) => setJsonCmd(e.target.value)} placeholder='{"type":"DayAction","action":{"kind":"SteerSituation","situationId":"s1"}}' />
        <button onClick={() => { try { send(JSON.parse(jsonCmd)); } catch { /* ignore */ } }}>Send JSON command</button>
      </details>
    </section>
  );
}

function EventLog({ events }: { events: any[] }) {
  return (
    <section className="card log">
      <h2>Event log</h2>
      <div className="loglist">
        {events.slice(-80).reverse().map((e) => <div key={e.seq}><b>{e.type}</b> {e.payload && Object.keys(e.payload).length ? <span className="muted">{JSON.stringify(e.payload)}</span> : null}</div>)}
      </div>
    </section>
  );
}
