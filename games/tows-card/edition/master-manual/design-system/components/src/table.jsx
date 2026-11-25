import { h, cx } from './h.js';
import { Glyph, Stamp } from './marks.jsx';

const PHASES = ['dawn', 'day', 'dusk', 'night', 'aftermath'];
const LABEL = { dawn: 'Dawn', day: 'Day', dusk: 'Dusk', night: 'Night', aftermath: 'Aftermath' };

/** The five phases of a cycle, with the current one marked and who acts first. */
export function PhaseStrip({ phase = 'dawn', cycle, of = 10, first, className }) {
  const at = PHASES.indexOf(phase);
  const lead = first ?? (cycle != null ? (cycle % 2 ? 'world' : 'crew') : null);
  return (
    <div className={cx('tows-phases', className)} role="group" aria-label={'Phase: ' + LABEL[phase] + (cycle != null ? ', cycle ' + cycle + ' of ' + of : '')}>
      <ol className="tows-phases__list">
        {PHASES.map((p, i) => (
          <li key={p} className={cx('tows-phases__item', 'slug', i < at && 'is-past', i === at && 'is-current')} aria-current={i === at ? 'step' : undefined}>
            <Glyph name={p} size={14} />
            <span>{LABEL[p]}</span>
          </li>
        ))}
      </ol>
      {(cycle != null || lead) && (
        <div className="tows-phases__meta slug">
          {cycle != null && <span>Cycle <b className="code">{cycle}</b> / {of}</span>}
          {lead && <Stamp variant="tag" tone={lead} glyph={lead}>{lead === 'world' ? 'World first' : 'Crew first'}</Stamp>}
        </div>
      )}
    </div>
  );
}
