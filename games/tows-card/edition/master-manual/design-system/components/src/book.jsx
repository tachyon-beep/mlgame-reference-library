import { h, Fragment, cx } from './h.js';
import { Stamp } from './marks.jsx';

/** The game's name. "Stayed" carries a second impression in lantern: the image that stayed. */
export function Wordmark({ size = 72, layout = 'pair', ghost = true, tone = 'ink', as: Tag = 'span', className }) {
  const off = Math.max(1, Math.round(size / 18));
  const stayed = (
    <span className="tows-wordmark__stayed" style={ghost ? { textShadow: off + 'px ' + off + 'px 0 var(--lantern)' } : undefined}>Stayed</span>
  );
  const lines = layout === 'stack' ? [['The One'], ['Who'], [stayed]] : layout === 'line' ? [['The One Who ', stayed]] : [['The One'], ['Who ', stayed]];
  return (
    <Tag className={cx('tows-wordmark', tone === 'glow' && 'tows-wordmark--glow', 'wordmark', className)} style={{ fontSize: size + 'px' }} aria-label="The One Who Stayed">
      {lines.map((parts, i) => (
        <span key={i} className="tows-wordmark__line" aria-hidden="true">
          {parts.map((p, j) => <span key={j}>{p}</span>)}
        </span>
      ))}
    </Tag>
  );
}

/** A running head or foot: station left, section or folio right. */
export function Slugline({ left = 'Channel 47 / Bellweather Basin', right, position = 'head', className }) {
  return (
    <div className={cx('tows-slug', 'tows-slug--' + position, 'slug', className)}>
      <span>{left}</span>
      <span>{right}</span>
    </div>
  );
}

const CALLOUT = { example: 'Example', ruling: 'Ruling', variant: 'Playtest variant', note: 'Note' };

/** A set-apart passage in the rulebook: an example, a ruling, a variant, a note. */
export function Callout({ kind = 'example', title, reference, children, className }) {
  return (
    <aside className={cx('tows-callout', 'tows-callout--' + kind, className)}>
      <div className="tows-callout__head slug">
        <span>{CALLOUT[kind] || kind}</span>
        {reference && <span>{reference}</span>}
      </div>
      {title && <h4 className="tows-callout__title heading">{title}</h4>}
      <div className="tows-callout__body body">{children}</div>
    </aside>
  );
}

/** Something the Host says. On the page it is an epigraph; on air it sits in a tube. */
export function HostLine({ children, attribution, variant = 'page', className }) {
  return (
    <blockquote className={cx('tows-host', 'tows-host--' + variant, className)}>
      <p className="tows-host__words host">{children}</p>
      {attribution && <footer className="tows-host__by slug">{attribution}</footer>}
    </blockquote>
  );
}

/** A painting from the art library, framed as a paper plate with its number, title and caption. */
export function Plate({ src, alt, number, title, caption, size = 'wide', id, className }) {
  const label = [number != null ? 'Plate ' + String(number).padStart(2, '0') : null, title].filter(Boolean).join(' · ');
  return (
    <figure id={id} className={cx('tows-plate', 'tows-plate--' + size, className)}>
      <img className="tows-plate__img" src={src} alt={alt || title || ''} />
      {(label || caption) && (
        <figcaption className="tows-plate__cap">
          {label && <span className="tows-plate__slug slug">{label}</span>}
          {caption && <span className="tows-plate__text lore">{caption}</span>}
        </figcaption>
      )}
    </figure>
  );
}

/** The opening of a chapter: a slug, the title, a heavy rule. */
export function Chapter({ title, kicker, id, className }) {
  return (
    <header className={cx('tows-chapter', className)} id={id}>
      {kicker && <div className="tows-chapter__kicker slug">{kicker}</div>}
      <h1 className="tows-chapter__title title-book">{title}</h1>
    </header>
  );
}

const inner = (html) => ({ dangerouslySetInnerHTML: { __html: html } });

/** Running text for the rulebook, set from a list of blocks so every element carries its type style. */
export function Prose({ blocks = [], variant = 'rules', columns = 1, className }) {
  const text = variant === 'lore' ? 'lore-book' : 'body';
  const out = [];
  blocks.forEach((b, i) => {
    const k = b.id || i;
    if (b.t === 'h2') {
      out.push(<h2 key={k} id={b.id} className="tows-prose__h2 heading">{b.code && <span className="tows-prose__code code">{b.code}</span>}{b.text}</h2>);
    } else if (b.t === 'h3') {
      out.push(<h3 key={k} id={b.id} className="tows-prose__h3 subheading">{b.text}</h3>);
    } else if (b.t === 'p') {
      out.push(<p key={k} id={b.id} className={cx('tows-prose__p', text)} {...inner(b.html)} />);
    } else if (b.t === 'quote') {
      out.push(<blockquote key={k} className={cx('tows-prose__quote', 'lore-book')} {...inner(b.html)} />);
    } else if (b.t === 'ul' || b.t === 'ol') {
      const Tag = b.t;
      out.push(
        <Tag key={k} className={cx('tows-prose__list', text)} start={b.t === 'ol' && b.items[0] && b.items[0].n ? b.items[0].n : undefined}>
          {b.items.map((it, j) => <li key={j} id={it.id} {...inner(it.html)} />)}
        </Tag>
      );
    } else if (b.t === 'table') {
      out.push(
        <table key={k} className={cx('tows-prose__table', 'cell', b.wide && 'is-wide', b.figures && 'is-figures')}>
          {b.head && <thead><tr>{b.head.map((c, j) => <th key={j} className="slug" {...inner(c)} />)}</tr></thead>}
          <tbody>{b.rows.map((r, j) => <tr key={j} id={b.rowIds ? b.rowIds[j] : undefined}>{r.map((c, n) => <td key={n} {...inner(c)} />)}</tr>)}</tbody>
        </table>
      );
    } else if (b.t === 'plate') {
      out.push(<Plate key={k} {...b.plate} />);
    } else if (b.t === 'node') {
      out.push(<Fragment key={k}>{b.node}</Fragment>);
    }
  });
  return <div className={cx('tows-prose', 'tows-prose--' + variant, columns === 2 && 'tows-prose--columns', className)}>{out}</div>;
}

/** A programme's three possible endings, each under the stamp of whoever scored. */
const ENDING = { secure: ['crew', false, 'Secure'], salvage: ['plain', true, 'Salvage'], conclusion: ['world', false, 'World conclusion'] };
export function Endings({ secure, salvage, conclusion, endings, compact = false, className }) {
  const list = endings || [['secure', secure], ['salvage', salvage], ['conclusion', conclusion]].filter((e) => e[1]).map(([kind, text]) => ({ kind, text }));
  return (
    <div className={cx('tows-endings', list.length > 3 && 'tows-endings--four', className)}>
      {list.map((e, i) => {
        const [tone, dashed, word] = ENDING[e.kind] || ENDING.salvage;
        // "Salvage · concede Privacy": the stamp keeps the outcome, the rest names which one
        const [head, ...which] = (e.label || word).split(' · ');
        return (
          <section key={i} className="tows-endings__one">
            <div className="tows-endings__head">
              <Stamp tone={tone} dashed={dashed}>{head}</Stamp>
              {which.length > 0 && <span className="tows-endings__which slug">{which.join(' · ')}</span>}
            </div>
            <p className={cx('tows-endings__text', compact ? 'cell' : 'body')}>{e.text}</p>
          </section>
        );
      })}
    </div>
  );
}

/** A contents list or an index: a label, an optional code, dot leaders, a page number. */
export function IndexList({ entries = [], columns = 1, className }) {
  return (
    <ol className={cx('tows-index', className)} style={columns > 1 ? { columnCount: columns } : undefined}>
      {entries.map((e, i) => {
        const row = (
          <Fragment>
            <span className={cx('tows-index__label', e.level === 2 ? 'cell' : 'body')}>{e.label}</span>
            {e.code && <span className="tows-index__code code">{e.code}</span>}
            <span className="tows-index__dots" aria-hidden="true" />
            <span className="tows-index__page code">{e.page}</span>
          </Fragment>
        );
        return (
          <li key={i} className={cx('tows-index__row', e.level === 2 && 'is-sub', e.level === 0 && 'is-chapter')}>
            {e.href ? <a className="tows-index__link" href={e.href}>{row}</a> : <span className="tows-index__link">{row}</span>}
          </li>
        );
      })}
    </ol>
  );
}
