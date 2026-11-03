import { isDevMode } from '../api.ts';
import { capLabel, covenantView, crewView, situationAccessibleName, situationPanel, type CrewMember, type RouteCell, type SituationPanel } from './board.ts';
import { cardName, liveSituations, pieceIndex, pieceName, situationName, type AnyState, type CardData } from './model.ts';

const ROMAN = ['0', 'I', 'II', 'III', 'IV', 'V'];

export function Board({ state, seat, data }: { state: AnyState; seat: string; data: CardData }) {
  const situations = liveSituations(state);
  const dev = isDevMode();
  return (
    <section className="boardwrap" aria-label="Board">
      <div className="players">
        {(['troupe', 'world'] as const).map((s) => {
          const p = state.players[s];
          const mine = s === seat;
          return (
            <div key={s} className={'player ' + (mine ? 'mine' : '')}>
              <div className="playerhead"><strong>{s === 'troupe' ? '● Troupe' : '◎ World'}{mine ? ' (you)' : ''}</strong> <span className="muted">{p.name}</span></div>
              <div className="stats">
                <span>Score <b>{p.score}</b></span>
                <span>Supplies <b>{p.resources.supplies}</b></span>
                {s === 'troupe' ? <span>Vis {p.resources.vis}</span> : <span>Responses {p.resources.responses}</span>}
                <span>Hand {p.handCount ?? p.hand?.length ?? 0}</span>
                <span>Deck {p.deckCount ?? p.deck?.length ?? 0}</span>
                <span>Prepared Plans {(p.preparedPlans ?? []).length}/3</span>
                {s === 'world' && <span>Steer {p.dailySteerUsed ? 'used today' : 'available'}</span>}
              </div>
            </div>
          );
        })}
      </div>
      <div className="situations">
        {situations.map((sit: any) => <SituationCard key={sit.id} state={state} data={data} sit={sit} />)}
      </div>
      <TroupeStrip state={state} data={data} />
      <ReserveStrip state={state} data={data} />
      {dev && <details className="raw"><summary>Raw state</summary><pre>{JSON.stringify(state, null, 2)}</pre></details>}
    </section>
  );
}

function SituationCard({ state, data, sit }: { state: AnyState; data: CardData; sit: any }) {
  const name = situationName(data, state, sit.id);
  const panel = situationPanel(data, state, sit);
  const pieces = pieceIndex(state);
  const intel = state.players.troupe.resources?.intelBySituation?.[sit.id] ?? sit.intel ?? 0;
  const plans = (['troupe', 'world'] as const).flatMap((s) => (state.players[s].preparedPlans ?? []).filter((p: any) => p.mode === 'placed' && p.situationId === sit.id).map((p: any) => ({ s, p })));
  return (
    <article className={'situation' + (panel?.nightTarget ? ' target' : '') + (panel?.due ? ' due' : '')} aria-label={situationAccessibleName(data, state, sit, name)}>
      <div className="sittop">
        <strong title={`Position ${ROMAN[sit.position] ?? sit.position}`}>{ROMAN[sit.position] ?? sit.position}</strong>
        <span className="sitname">{name}</span>
        <span className="pill">{sit.tier}</span>
        {panel?.tight && <span className="flag tight" title="Tight: only each stage's hard route ◆ is open, unless a seal says otherwise">◆ Tight</span>}
        {panel?.due && <span className="flag due">⏰ Due</span>}
        {panel?.nightTarget && <span className="flag target">▶ Tonight</span>}
      </div>
      {panel && <PanelFacts panel={panel} />}
      {panel && <RouteGrid panel={panel} />}
      {panel?.effect && <p className="panelfx"><span className="label">Panel</span> {panel.effect}</p>}
      <div className="zonegrid">
        <div><span className="label">Power</span>{sit.zone.powerSlot ? <span>{pieceName(sit.zone.powerSlot)} {sit.zone.powerSlot.face === 'down' ? '(down)' : ''} · Strain {sit.zone.powerSlot.strain ?? 0}{sit.zone.powerSlot.broken ? ' · broken' : ''}{sit.zone.powerSlot.used ? ' · used' : ''}</span> : <span className="muted">power slot — empty</span>}</div>
        <div><span className="label">Support</span>{sit.zone.support.length ? sit.zone.support.map((r: any) => <span key={r.id} className="pill">{r.face === 'down' && r.rulesName === 'Hidden' ? `face-down ${r.kind}` : r.rulesName}{r.face === 'down' ? ' ?' : ''}{r.used ? ' · used' : ''}</span>) : null}<span className="muted">{4 - sit.zone.support.length}/4 free</span></div>
        <div><span className="label">Holding</span>{sit.zone.holding ? <span>{sit.zone.holding.rulesName} ({sit.zone.holding.controller})</span> : <span className="muted">empty</span>}</div>
        <div><span className="label">Intel</span><span>{intel > 0 ? '◉'.repeat(Math.min(intel, 2)) + ' ' : ''}{intel}</span></div>
        <div><span className="label">Seals</span>{sit.seals.length ? sit.seals.map((s: any, i: number) => <span key={i} className="pill">🛡 {s.stage}: route {s.route} sealed</span>) : <span className="muted">none</span>}</div>
        <div><span className="label">Plans</span>{plans.length ? plans.map(({ s, p }) => <span key={`${s}-${p.instanceId ?? p.marker}`} className="pill" title={`${s === 'troupe' ? 'Troupe' : 'World'} prepared Plan`}>{s === 'troupe' ? 'T' : 'W'}{p.marker}{p.knownIdentity ? (p.cardId && p.cardId !== 'hidden' ? ` · ${cardName(data, p.cardId)}` : ' · known') : ''}</span>) : <span className="muted">none</span>}</div>
        <div><span className="label">Attached</span>{sit.attached.length ? sit.attached.map((a: any) => <span key={a.id} className="pill">{pieceName(a)}{a.hostId && a.hostId !== sit.id && pieces.has(String(a.hostId)) ? ` → ${pieceName(pieces.get(String(a.hostId)))}` : ''}</span>) : <span className="muted">none</span>}</div>
      </div>
    </article>
  );
}

function PanelFacts({ panel }: { panel: SituationPanel }) {
  return (
    <div className="panelfacts">
      <ol className="track" aria-label={`Track: at ${panel.positionLabel}, final ${panel.finalLabel ?? '?'}`}>
        {panel.track.map((t) => (
          <li key={t.index} className={(t.current ? 'current ' : '') + (t.past ? 'past ' : '')} aria-current={t.current ? 'step' : undefined}>
            {t.label}{t.final ? ' final' : ''}{t.hold ? ' · Hold' : ''}
          </li>
        ))}
      </ol>
      <div className="awards">
        <span title="Troupe Secured award (+1 per seal)">Secured {panel.securedAward ?? '—'}{panel.sealBonus ? ` +${panel.sealBonus} seal${panel.sealBonus === 1 ? '' : 's'}` : ''}{panel.securedReward ? ` + ${panel.securedReward}` : ''}</span>
        <span title="World conclusion award">World {panel.worldAward ?? '—'}{panel.worldReward ? ` + ${panel.worldReward}` : ''}</span>
        <span className={panel.holdEligible ? 'holdon' : ''}>{panel.hold}</span>
        {panel.tightFromLabel && <span>tight from {panel.tightFromLabel}</span>}
      </div>
    </div>
  );
}

function RouteGrid({ panel }: { panel: SituationPanel }) {
  return (
    <table className="routegrid">
      <caption className="sr-only">Routes at position {panel.positionLabel}</caption>
      <thead><tr><th scope="col"><span className="sr-only">Stage</span></th><th scope="col">Route A</th><th scope="col">Route B</th></tr></thead>
      <tbody>
        {panel.stages.map((row) => (
          <tr key={row.stage} className={(row.current ? 'current ' : '') + (row.cleared ? 'cleared' : '')}>
            <th scope="row">{row.cleared ? '✓ ' : row.current ? '▶ ' : ''}{row.label}</th>
            {row.routes.map((r) => <RouteTd key={r.route} r={r} />)}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

function RouteTd({ r }: { r: RouteCell }) {
  const tag = r.status === 'sealed' ? '🛡 Sealed' : r.status === 'closed' ? '🔒 Closed (tight)' : r.onlyOpen ? 'only open route' : '';
  return (
    <td className={`route ${r.status}${r.declared ? ' declared' : ''}`} data-route={r.route}>
      {r.hard && <span className="hard" title="Hard route">◆ </span>}
      <span className="clauses">{r.text || '—'}</span>
      {tag && <span className="routetag">{tag}</span>}
      {r.declared && <span className="routetag">▶ declared</span>}
    </td>
  );
}

function Pips({ value, max }: { value: number; max: number }) {
  const n = Math.max(max, value);
  return <span className="pips" aria-hidden="true">{Array.from({ length: n }, (_, i) => i < value ? '●' : '○').join('')}</span>;
}

function CrewCard({ c }: { c: CrewMember }) {
  return (
    <li className={'crewcard' + (c.where === 'party' ? ' party' : '')}>
      <div className="crewname"><strong>{c.name}</strong>{c.where && <span className="pill">{c.where === 'party' ? 'in party' : 'home'}</span>}</div>
      <div className="crewcaps">{c.capabilities.map((x) => `${capLabel(x.capability)} ${x.level}`).join(' · ')}</div>
      <div className="crewstate"><Pips value={c.effort} max={c.maxEffort} /> <span>effort {c.effort}/{c.maxEffort}</span>
        {c.fatigue && <span className="badge warn">Fatigued ({c.fatigue})</span>}
        {c.stunned && <span className="badge bad">✸ Stunned</span>}
      </div>
    </li>
  );
}

function TroupeStrip({ state, data }: { state: AnyState; data: CardData }) {
  const crew = crewView(data, state);
  const cov = covenantView(data, state);
  return (
    <section className="troupestrip" aria-label="Troupe crew and covenant">
      <h2>Troupe crew</h2>
      <ul className="crew">{crew.map((c) => <CrewCard key={c.id} c={c} />)}</ul>
      <div className="covenant">
        <div><span className="label">Holdings</span>{cov.holdings.length ? cov.holdings.map((h) => <span key={h.id} className="chip"><b>{h.name}</b> <span className="muted">{h.detail}</span></span>) : <span className="muted">none</span>} <span className="muted">{cov.holdings.length}/4</span></div>
        <div><span className="label">Grogs</span>{cov.grogs.length ? cov.grogs.map((g) => <span key={g.id} className="chip"><b>{g.name}</b> <span className="muted">{g.detail}</span>{g.badges.map((b) => <span key={b} className="badge">{b}</span>)}</span>) : <span className="muted">none waiting</span>} <span className="muted">{cov.grogs.length}/3</span></div>
        <div><span className="label">Equipment</span>{cov.equipment.length ? cov.equipment.map((t) => <span key={t.id} className="chip"><b>{t.name}</b> {t.detail && <span className="muted">{t.detail}</span>}{t.badges.map((b) => <span key={b} className="badge">{b}</span>)}</span>) : <span className="muted">no tools deployed</span>}</div>
      </div>
    </section>
  );
}

function ReserveStrip({ state, data }: { state: AnyState; data: CardData }) {
  const reserve: any[] = state.reserve ?? [];
  const queue: string[] = state.queue ?? [];
  return (
    <section className="reservestrip" aria-label="Queue and reserve">
      <div><span className="label">Queue</span>{queue.length ? queue.slice(0, 2).map((q, i) => <span key={`${q}-${i}`} className="chip">next {i + 1}: {data.byId[q]?.name ?? cardName(data, q)}</span>) : <span className="muted">queue empty</span>}</div>
      {queue.length > 0 && (
        <details className="queuelist"><summary>Full queue order ({queue.length})</summary>
          <ol>{queue.map((q, i) => <li key={`${q}-${i}`}>{data.byId[q]?.name ?? cardName(data, q)}{data.byId[q]?.tier ? <span className="muted"> · {data.byId[q].tier}</span> : null}</li>)}</ol>
        </details>
      )}
      <div><span className="label">Reserve</span>{reserve.length ? reserve.map((r) => <span key={r.id} className="chip">{pieceName(r)}{r.strain ? ` · Strain ${r.strain}` : ''}</span>) : <span className="muted">empty</span>}</div>
    </section>
  );
}
