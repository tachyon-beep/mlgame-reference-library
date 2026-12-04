import { h, Fragment, cx } from './h.js';
import { CAPS } from './glyphs.js';
import { Glyph, Capability, Route, Dial, Stamp, Track, ROMAN, parseClause, parseClauses, parseRoute, rich } from './marks.jsx';

const DECK = { crew: 'People Who Pick Up', world: 'Tonight on Channel 47' };
const WHEN = { tool: 'day', day: 'day', 'day plan': 'day', attachment: 'day', power: 'day', fixture: 'day', reply: 'night', plan: 'night', 'night plan': 'night' };
// How the type reads after the phase: a "Day" card is a Day Plan, a World "Plan" is a Night Plan.
const WHAT = { day: 'Plan', 'day plan': 'Plan', 'night plan': 'Plan' };
const zoom = (scale) => (scale && scale !== 1 ? { zoom: scale } : undefined);

function Band({ seat, id, cost, costLabel, title, titleClass = 'title-card' }) {
  return (
    <header className="tows-card__band">
      <div className="tows-card__ids">
        {seat && <Glyph name={seat} size={13} title={seat === 'world' ? 'World' : 'Crew'} />}
        {id && <span className="tows-card__id code">{id}</span>}
        {cost != null && (
          <span className="tows-card__cost figure" role="img" aria-label={(costLabel || 'Cost') + ' ' + cost}>{cost}</span>
        )}
      </div>
      <h3 className={cx('tows-card__title', titleClass)}>{title}</h3>
    </header>
  );
}

function Back({ seat, marker, deck, slip, scale, onTable, className }) {
  return (
    <article className={cx('tows-card', 'tows-card--' + seat, slip && 'tows-card--slip', 'is-facedown', onTable && 'is-on-table', className)} style={zoom(scale)}
      aria-label={(seat === 'world' ? 'World' : 'Crew') + ' card, face down' + (marker != null ? ', marker ' + marker : '')}>
      <span className="tows-card__frame" />
      <Glyph name={seat} size={slip ? 40 : 56} />
      <span className="tows-card__deck slug">{deck || DECK[seat]}</span>
      {marker != null && <span className="tows-card__marker figure">#{marker}</span>}
    </article>
  );
}

function Gives({ gives }) {
  if (!gives) return null;
  const options = (Array.isArray(gives) ? gives : String(gives).split(/\s*(?:\/|\bor\b)\s*/)).map(parseClause).filter(Boolean);
  return (
    <div className="tows-card__gives">
      {options.map((c, i) => (
        <Fragment key={i}>
          {i > 0 && <span className="tows-card__or slug">or</span>}
          <Capability kind={c.kind} level={c.level} size="lg" name={options.length === 1} />
        </Fragment>
      ))}
    </div>
  );
}

function Rows({ rows }) {
  if (!rows || !rows.length) return null;
  return (
    <dl className="tows-card__rows">
      {rows.map((r, i) => (
        <div className="tows-card__row" key={i}>
          <dt className="slug">{r.label}</dt>
          <dd className="rules">{r.clauses ? <Clauses clauses={r.clauses} /> : rich(r.text)}</dd>
        </div>
      ))}
    </dl>
  );
}

function Clauses({ clauses }) {
  return (
    <span className="tows-route__clauses">
      {parseClauses(clauses).map((c, i) => <Capability key={i} kind={c.kind} level={c.level} />)}
    </span>
  );
}

/** A draw-deck card for either seat. Text first; the 4:3 picture is optional. */
export function Card({
  seat = 'crew', id, title, cost, type, when, window: win, keywords = [], gives, rows, children, flavour,
  art, artAlt = '', deck, copies, revision, faceDown = false, marker, scale, onTable = false, grow = false, className,
}) {
  if (faceDown) return <Back seat={seat} marker={marker} deck={deck} scale={scale} onTable={onTable} className={className} />;
  const phase = when || WHEN[String(type || '').toLowerCase()];
  return (
    <article className={cx('tows-card', 'tows-card--' + seat, onTable && 'is-on-table', grow && 'can-grow', className)} style={zoom(scale)}>
      <Band seat={seat} id={id} cost={cost} costLabel="Cost in Supplies" title={title} />
      <div className="tows-card__type slug">
        <span className="tows-card__when">
          {phase && <Glyph name={phase} size={10} />}
          <span className="tows-card__what">{[phase, WHAT[String(type || '').toLowerCase()] || type, win].filter(Boolean).join(' · ')}</span>
        </span>
        {keywords.length > 0 && (
          <span className="tows-card__tags">
            {keywords.map((k) => <Stamp key={k} variant="tag">{k}</Stamp>)}
          </span>
        )}
      </div>
      {art && <div className="tows-card__art"><img src={art} alt={artAlt} /></div>}
      <div className="tows-card__body">
        <Gives gives={gives} />
        <Rows rows={rows} />
        {children != null && children !== false && <p className="tows-card__text rules">{rich(children)}</p>}
      </div>
      {flavour && <p className="tows-card__lore lore">{flavour}</p>}
      <footer className="tows-card__foot slug">
        <span>{deck || DECK[seat]}</span>
        <span>{[copies ? copies + '×' : null, revision].filter(Boolean).join(' · ')}</span>
      </footer>
    </article>
  );
}

/** One of the six friends: who they are, what they can do, how they are tonight. */
export function FriendCard({
  name, capabilities = [], line, tags = [], effort = 3, effortMax = 3, fatigue, stunned = false, committed = false,
  revision, scale, onTable = false, grow = false, className,
}) {
  const caps = parseClauses(capabilities);
  const pips = [];
  for (let i = 0; i < effortMax; i++) pips.push(i < effort);
  return (
    <article className={cx('tows-card', 'tows-card--crew', 'tows-friend', onTable && 'is-on-table', grow && 'can-grow', className)} style={zoom(scale)}>
      <Band seat="crew" id="Friend" title={name} titleClass="title-panel" />
      <div className="tows-card__type slug">
        <span className="tows-card__what">{['Crew', ...tags].join(' · ')}</span>
        <span className="tows-card__tags">
          {committed && <Stamp variant="tag" tone="crew">At the job</Stamp>}
          {stunned && <Stamp variant="tag" glyph="stun">Called Away</Stamp>}
          {fatigue && <Stamp variant="tag" glyph="fatigue" tone="live">Fatigue</Stamp>}
        </span>
      </div>
      <div className="tows-card__body">
        <div className="tows-friend__caps">
          {caps.map((c, i) => <Capability key={i} kind={c.kind} level={c.level} size="lg" name state={stunned ? 'suppressed' : 'plain'} />)}
        </div>
        <div className="tows-friend__effort" role="img" aria-label={'Effort ' + effort + ' of ' + effortMax}>
          <span className="slug">Effort</span>
          {pips.map((on, i) => <span key={i} className={cx('tows-pip', on && 'is-on')} />)}
        </div>
      </div>
      {line && <p className="tows-card__lore lore">{line}</p>}
      <footer className="tows-card__foot slug">
        <span>The six friends</span>
        <span>{revision}</span>
      </footer>
    </article>
  );
}

const KIND = { power: 'Fixture', specialist: 'Specialist', holding: 'Holding', helper: 'Helper' };

/** A station piece on a slip: power, specialist, holding or helper, for either seat. */
export function Piece({
  kind = 'specialist', seat = 'world', id, name, faction, pay, move, hire, helper, strain, text, anchor, keywords = [],
  temporary = false, used = false, flavour, faceDown = false, marker, scale, onTable = false, grow = false, className,
}) {
  if (faceDown) return <Back seat={seat} marker={marker} deck="Station piece" slip scale={scale} onTable={onTable} className={className} />;
  const figs = [['Pay', pay], ['Move', move], ['Ask', hire]].filter((f) => f[1] != null);
  return (
    <article className={cx('tows-card', 'tows-card--slip', 'tows-card--' + seat, onTable && 'is-on-table', grow && 'can-grow', className)} style={zoom(scale)}>
      <Band seat={seat} id={id} title={name} />
      <div className="tows-card__type slug">
        <span className="tows-card__what">{[KIND[kind] || kind, faction].filter(Boolean).join(' · ')}</span>
      </div>
      <div className="tows-card__body">
        {(figs.length > 0 || keywords.length > 0 || temporary || used) && (
          <div className="tows-piece__figs">
            {figs.map(([k, v]) => (
              <span className="tows-piece__fig" key={k}><span className="slug">{k}</span><span className="code">{v}</span></span>
            ))}
            {temporary && <Stamp variant="tag" dashed>Temporary</Stamp>}
            {used && <Stamp variant="tag" glyph="used">Used</Stamp>}
            {keywords.map((k) => <Stamp key={k} variant="tag">{k}</Stamp>)}
          </div>
        )}
        {text && <p className="tows-card__text rules">{rich(text)}</p>}
        {helper && (
          <dl className="tows-card__rows"><div className="tows-card__row"><dt className="slug">Helper</dt><dd className="rules">{rich(helper)}</dd></div></dl>
        )}
        {anchor && (
          <dl className="tows-card__rows"><div className="tows-card__row"><dt className="slug">Anchor</dt><dd className="rules"><Clauses clauses={anchor} /></dd></div></dl>
        )}
        {strain != null && <Track label="Strain" min={0} max={3} value={strain} alertFrom={3} />}
      </div>
      {flavour && <p className="tows-card__lore lore">{flavour}</p>}
    </article>
  );
}

const STAGES = [['approach', 'Approach'], ['undertaking', 'Undertaking'], ['securing', 'Securing']];

/** A programme's public panel: its dial rows and the routes through each stage. Also the small draw slip. */
export function ProgrammePanel({
  id, title, tier = 'Minor', faction, hold, final, tightFrom, secure, conclusion, arrivals, reward, rows = [],
  position, seals = {}, routeNames, variant = 'panel', scale, onTable = false, className,
}) {
  const last = final || rows.length || 4;
  const awards = (
    <Fragment>
      {secure != null && <Stamp variant="tag" tone="crew" glyph="crew">Secure {secure}</Stamp>}
      {conclusion != null && <Stamp variant="tag" tone="world" glyph="world">Airs {conclusion}</Stamp>}
    </Fragment>
  );
  if (variant === 'slip') {
    return (
      <article className={cx('tows-card', 'tows-card--slip', 'tows-card--programme', onTable && 'is-on-table', className)} style={zoom(scale)}>
        <Band id={id} title={title} />
        <div className="tows-card__type slug"><span className="tows-card__what">{[tier, faction].filter(Boolean).join(' · ')}</span></div>
        <div className="tows-card__body">
          <Dial size="sm" position={position} hold={hold} final={last} tightFrom={tightFrom} />
          <div className="tows-slip__awards">{awards}</div>
        </div>
        <footer className="tows-card__foot slug"><span>Program</span></footer>
      </article>
    );
  }
  return (
    <article className={cx('tows-panel', onTable && 'is-on-table', className)} style={zoom(scale)}>
      <header className="tows-panel__head">
        <div>
          <div className="tows-panel__slug slug">
            <span className="code">{id}</span>
            <span>{[tier, faction].filter(Boolean).join(' · ')}</span>
          </div>
          <h3 className="tows-panel__title title-panel" data-position={position || undefined}>{title}</h3>
        </div>
        <div className="tows-panel__side">
          <span className="tows-panel__awards">{awards}</span>
          <span className="tows-panel__key slug"><Glyph name="hard" size={9} /> hard <Glyph name="tight" size={9} /> shut when tight <b>bold</b> rose</span>
        </div>
      </header>
      <div className="tows-panel__grid" role="table" aria-label={'Routes for ' + title}>
        <div className="tows-panel__row tows-panel__row--head" role="row">
          <span className="tows-panel__colhead slug" role="columnheader">Dial</span>
          {STAGES.map(([key, label]) => (
            <span key={label} className="tows-panel__colhead slug" role="columnheader">
              {label}
              {routeNames && routeNames[key] && Object.entries(routeNames[key]).map(([letter, text]) => (
                <span key={letter} className="tows-panel__routename"><b className="code">{letter}</b>{text}</span>
              ))}
            </span>
          ))}
        </div>
        {rows.slice(0, last).map((row, i) => {
          const n = i + 1;
          const tight = tightFrom != null && n >= tightFrom;
          const tags = [];
          if (hold === n) tags.push('Ratings');
          if (tightFrom === n) tags.push('Tight');
          if (last === n) tags.push('Final');
          return (
            <div key={n} className={cx('tows-panel__row', position === n && 'is-current', tight && 'is-tight', row.effect && 'has-effect')} role="row">
              <span className="tows-panel__num" role="rowheader" aria-label={['Position ' + ROMAN[n], ...tags].join(', ')}>
                <span className={cx('tows-dial__cell', 'tows-dial__cell--' + n, 'tows-dial__cell--row')}>
                  <span className="tows-dial__num code">{ROMAN[n]}</span>
                  {tags.map((tag) => <span key={tag} className="tows-dial__rowtag slug">{tag}</span>)}
                </span>
              </span>
              {STAGES.map(([key]) => (
                <span key={key} className="tows-panel__cell" role="cell">
                  {(row[key] || []).map((notation, j) => {
                    const r = parseRoute(notation);
                    // A clause that rose since the row above is marked, so a reader finds the change without scanning.
                    const before = i > 0 && rows[i - 1][key] && rows[i - 1][key][j] ? parseRoute(rows[i - 1][key][j]).clauses : null;
                    const sameKinds = before && before.length === r.clauses.length && before.every((b, x) => b.kind === r.clauses[x].kind);
                    const risen = !before ? [] : sameKinds ? r.clauses.map((cl, x) => cl.level !== before[x].level) : r.clauses.map(() => true);
                    const shutLetter = seals[key];
                    const sealed = shutLetter ? (shutLetter === r.label ? 'shut' : undefined) : undefined;
                    const closed = !shutLetter && tight && r.tight;
                    return <Route key={j} label={r.label} clauses={r.clauses} hard={r.hard} tight={r.tight} closed={closed} sealed={sealed} risen={risen} />;
                  })}
                </span>
              ))}
              {row.effect && <span className="tows-panel__effect rules" role="cell">{rich(row.effect)}</span>}
            </div>
          );
        })}
      </div>
      {(arrivals || reward) && (
        <footer className="tows-panel__foot cell">
          {arrivals && <span><b className="slug">Arrivals</b>{arrivals}</span>}
          {reward && <span><b className="slug">Reward</b>{reward}</span>}
        </footer>
      )}
    </article>
  );
}
