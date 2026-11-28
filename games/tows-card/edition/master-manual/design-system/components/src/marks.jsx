import { h, Fragment, cx } from './h.js';
import { GLYPHS, CAPS } from './glyphs.js';

export const ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI'];
const CODE_TO_KIND = Object.fromEntries(Object.entries(CAPS).map(([k, v]) => [v.code.toLowerCase(), k]));

/** 'Wi' | 'wiring' | 'Wiring' → 'wiring' */
export function capKind(kind) {
  if (!kind) return null;
  const k = String(kind).toLowerCase();
  return CAPS[k] ? k : CODE_TO_KIND[k] || null;
}

/** 'Wi3' or { kind, level } → { kind: 'wiring', level: 3 } */
export function parseClause(c) {
  if (c && typeof c === 'object') {
    const kind = capKind(c.kind);
    return kind ? { kind, level: c.level } : null;
  }
  const m = /^\s*([A-Za-z]+)\s*(\d)?\s*$/.exec(String(c));
  if (!m) return null;
  const kind = capKind(m[1]);
  return kind ? { kind, level: m[2] ? +m[2] : undefined } : null;
}

/** 'Wi3 + Pr1' or ['Wi3', { kind: 'privacy', level: 1 }] → clause list */
export function parseClauses(v) {
  const list = Array.isArray(v) ? v : String(v || '').split('+');
  return list.map(parseClause).filter(Boolean);
}

/** The card reference's own notation: '★ A: Wi3 + Pr1', 'B†: Ha3' */
export function parseRoute(s) {
  const m = /^\s*([★*])?\s*([A-Za-z])\s*(†)?\s*:\s*(.*)$/.exec(String(s));
  if (!m) return { label: '', hard: false, tight: false, clauses: parseClauses(s) };
  return { label: m[2].toUpperCase(), hard: !!m[1], tight: !!m[3], clauses: parseClauses(m[4]) };
}

/** Rules text with capability chips: 'Add {Si1}.' */
export function rich(text) {
  if (typeof text !== 'string') return text;
  const out = [];
  const re = /\{([A-Za-z]{2,})\s*(\d)?\}/g;
  let last = 0, m, i = 0;
  while ((m = re.exec(text))) {
    const kind = capKind(m[1]);
    if (!kind) continue;
    if (m.index > last) out.push(text.slice(last, m.index));
    out.push(<Capability key={'cap' + i++} kind={kind} level={m[2] ? +m[2] : undefined} />);
    last = m.index + m[0].length;
  }
  if (last < text.length) out.push(text.slice(last));
  return out;
}

/** One mark from the set, in the current text colour. */
export function Glyph({ name, size = 16, title, className, style }) {
  const g = GLYPHS[name];
  if (!g) return null;
  return (
    <svg
      className={cx('tows-glyph', className)}
      viewBox="0 0 24 24"
      width={size}
      height={size}
      fill="currentColor"
      fillRule={g.rule || 'evenodd'}
      role={title ? 'img' : undefined}
      aria-label={title || undefined}
      aria-hidden={title ? undefined : true}
      style={style}
      dangerouslySetInnerHTML={{ __html: g.body }}
    />
  );
}

/** A capability and its level: glyph, two-letter code, number. Never coloured. */
export function Capability({ kind, level, size = 'sm', state = 'plain', name = false, className }) {
  const k = capKind(kind);
  if (!k) return null;
  const c = CAPS[k];
  const label = c.name + (level != null ? ' ' + level : '') + (state !== 'plain' ? ', ' + state : '');
  return (
    <span className={cx('tows-cap', 'tows-cap--' + size, 'tows-cap--' + state, className)} role="img" aria-label={label} title={label}>
      <Glyph name={k} size={size === 'lg' ? 18 : 10} />
      <span className="tows-cap__code code">{name ? c.name : c.code}</span>
      {level != null && <span className={cx('tows-cap__level', size === 'lg' ? 'figure' : 'code')}>{level}</span>}
    </span>
  );
}

/** One route through a stage: its letter, its marks and its clauses. Chips side by side are all required. */
export function Route({ notation, label, clauses, hard, tight, closed = false, sealed, risen = [], size = 'sm', className }) {
  const p = notation ? parseRoute(notation) : null;
  const letter = label ?? (p ? p.label : '');
  const list = clauses != null ? parseClauses(clauses) : p ? p.clauses : [];
  const isHard = hard ?? (p ? p.hard : false);
  const isTight = tight ?? (p ? p.tight : false);
  const shut = sealed === 'shut';
  const off = closed || shut;
  const spoken = 'Route ' + letter + (isHard ? ', hard' : '') + (isTight ? ', closed while tight' : '') + (shut ? ', sealed shut' : off ? ', closed' : '') +
    ': ' + list.map((c) => CAPS[c.kind].name + (c.level != null ? ' ' + c.level : '')).join(' and ');
  return (
    <span className={cx('tows-route', off && 'is-closed', className)} role="group" aria-label={spoken}>
      <span className="tows-route__mark">{isHard && <Glyph name="hard" size={10} />}</span>
      <span className="tows-route__label code">
        <span className="tows-route__letter">{letter}</span>
        {isTight && <Glyph name="tight" size={10} />}
      </span>
      <span className="tows-route__clauses">
        {list.map((c, i) => <Capability key={i} kind={c.kind} level={c.level} size={size} state={off ? 'off' : risen[i] ? 'risen' : 'plain'} />)}
      </span>
      {shut && <Glyph name="seal" size={12} className="tows-route__seal" />}
      {sealed === 'open' && <span className="tows-route__kept slug">Kept open</span>}
    </span>
  );
}

/** A programme's dial: positions I to final, with Hold, Final and Tight marked. */
export function Dial({ position, hold, final = 4, tightFrom, size = 'md', className }) {
  const steps = [];
  for (let n = 1; n <= final; n++) steps.push(n);
  const spoken = 'Dial' + (position ? ' at ' + ROMAN[position] : '') + ', final at ' + ROMAN[final] +
    (hold ? ', Ratings at ' + ROMAN[hold] : '') + (tightFrom ? ', tight from ' + ROMAN[tightFrom] : '');
  return (
    <span className={cx('tows-dial', 'tows-dial--' + size, className)} role="img" aria-label={spoken}>
      {steps.map((n) => {
        const tags = [];
        if (hold === n) tags.push('Ratings');
        if (tightFrom === n) tags.push('Tight');
        if (final === n) tags.push('Final');
        return (
          <span key={n} className={cx('tows-dial__step', position === n && 'is-current', hold === n && 'is-hold', tightFrom && n >= tightFrom && 'is-tight')}>
            <span className={cx('tows-dial__cell', 'tows-dial__cell--' + n)}>
              <span className="tows-dial__num code">{ROMAN[n]}</span>
            </span>
            {size !== 'sm' && <span className="tows-dial__tag slug">{tags.join('\n')}</span>}
          </span>
        );
      })}
    </span>
  );
}

/** A keyword tag or an outcome stamp. Tone says whose it is, or that it is live. */
export function Stamp({ tone = 'plain', variant = 'stamp', dashed = false, glyph, children, className }) {
  return (
    <span className={cx('tows-stamp', 'tows-stamp--' + variant, 'tows-stamp--' + tone, dashed && 'is-dashed', variant === 'stamp' ? 'stamp' : 'slug', className)}>
      {glyph && <Glyph name={glyph} size={variant === 'stamp' ? 12 : 9} />}
      {children}
    </span>
  );
}

const TOKENS = {
  supply: ['supply', 'Supply'],
  intel: ['intel', 'Notes'],
  effort: ['effort', 'Effort'],
  fatigue: ['fatigue', 'Fatigue'],
  stun: ['stun', 'Called Away'],
  seal: ['seal', 'Seal'],
  signal: ['signal', 'Reserve'],
  used: ['used', 'Used'],
  strain: [null, 'Strain'],
  number: [null, null],
};

/** A round counter: a glyph or a number, a word under it. */
export function Token({ kind = 'supply', count, label, seat, tone, size = 'md', className }) {
  const [glyph, word] = TOKENS[kind] || TOKENS.number;
  const text = label ?? word;
  const big = kind === 'number' ? '#' + (count ?? '') : kind === 'strain' ? String(count ?? 0) : null;
  const spoken = [count != null && kind !== 'number' ? count : null, text || (kind === 'number' ? 'Marker ' + (count ?? '') : '')].filter((x) => x != null && x !== '').join(' ');
  return (
    <span className={cx('tows-token', 'tows-token--' + size, seat && 'tows-token--' + seat, tone && 'tows-token--' + tone, className)} role="img" aria-label={spoken} title={spoken}>
      <span className="tows-token__face">
        {glyph && <Glyph name={glyph} size={size === 'sm' ? 18 : 28} />}
        {big != null && <span className="tows-token__big figure">{big}</span>}
        {glyph && count != null && <span className="tows-token__count figure">{count}</span>}
      </span>
      {size !== 'sm' && text && <span className="tows-token__label slug">{text}</span>}
    </span>
  );
}

/** A numbered track: one marked value, or everything up to a value filled in. */
export function Track({ label, min = 0, max, value, mode = 'marker', seat, alertFrom, className }) {
  const cells = [];
  for (let n = min; n <= max; n++) cells.push(n);
  return (
    <span className={cx('tows-track', seat && 'tows-track--' + seat, className)} role="img" aria-label={(label ? label + ': ' : '') + value + ' of ' + max}>
      {label && <span className="tows-track__label slug">{label}</span>}
      <span className="tows-track__cells">
        {cells.map((n) => (
          <span key={n} className={cx('tows-track__cell', 'code', (mode === 'fill' ? n <= value : n === value) && 'is-on', alertFrom != null && n >= alertFrom && 'is-alert')}>
            {n}
          </span>
        ))}
      </span>
    </span>
  );
}
