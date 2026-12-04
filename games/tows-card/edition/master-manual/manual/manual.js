/* The One Who Stayed — master manual. Renders book.json with the design system's components (window.TOWS). */
(function () {
  var T = window.TOWS, h = React.createElement, F = React.Fragment;
  var BOOK = window.BOOK, PAGES = window.PAGES || {};
  var pageOf = function (a) { return PAGES[a] != null ? PAGES[a] : '00'; };
  var plateProps = function (p, size) { return { src: p.file, number: p.n, title: p.title, caption: p.caption || undefined, size: size || p.size, id: 'plate-' + (p.n < 10 ? '0' : '') + p.n }; };
  var cardKeys = ['seat', 'id', 'title', 'cost', 'type', 'gives', 'rows', 'flavour', 'copies', 'revision'];

  // page numbers inside prose arrive as <span class="pn" data-a="anchor">; fill them from the page map
  var fill = function (html) { return html.replace(/<span class="pn" data-a="([^"]+)">\d+<\/span>/g, function (_, a) { return '<span class="pn">' + pageOf(a) + '</span>'; }); };

  function cardEl(c) {
    var props = { grow: true, scale: 0.9, window: undefined };
    cardKeys.forEach(function (k) { if (c[k] != null) props[k] = c[k]; });
    if (c.type === 'Broadcast') props.type = 'Reply';
    if (c.keywords) props.keywords = c.keywords;
    return h('div', { className: 'book-card', id: c.id, key: c.id }, h(T.Card, props, c.text || null));
  }
  function pieceEl(p) {
    if (p.kind === 'friend') return h('div', { className: 'book-card', id: p.anchor_id, key: p.anchor_id }, h(T.FriendCard, { name: p.name, capabilities: p.capabilities, line: p.line, revision: (BOOK.meta && BOOK.meta.serial) || '0001', grow: true, scale: 0.9 }));
    var props = { kind: p.kind, seat: p.seat, id: p.id, name: p.name, faction: p.faction, anchor: p.anchor, flavour: p.flavour || undefined, grow: true, scale: 0.95 };
    if (p.kind === 'power') props.text = 'Intervention: ' + p.intervention + ' Drive: ' + p.drive + (/[.!?]$/.test(p.drive) ? '' : '.');
    if (p.kind === 'specialist') { props.move = p.move; props.pay = p.pay; props.text = p.effect; }
    if (p.kind === 'holding') { props.hire = p.hire; props.helper = p.helper; }
    return h('div', { className: 'book-piece', id: p.anchor_id, key: p.anchor_id }, h(T.Piece, props));
  }

  // ---- the three figures the rules draw as diagrams
  function diagram(b) {
    if (b.which === 'card-and-panel') {
      var w01 = BOOK.cards.world.filter(function (c) { return c.id === 'W01'; })[0];
      var p02 = BOOK.programmes.filter(function (p) { return p.id === 'P02'; })[0];
      return h('figure', { className: 'book-figure book-figure--pair' },
        h('div', { className: 'book-figure__item' },
          h(T.Card, { seat: 'world', id: w01.id, title: w01.title, cost: w01.cost, type: 'Fixture', rows: w01.rows, flavour: w01.flavour, copies: w01.copies, revision: w01.revision, scale: 0.8 }),
          h('figcaption', { className: 'lore' }, b.notes[0])),
        h('div', { className: 'book-figure__item' },
          h(T.ProgrammePanel, Object.assign(panelProps(p02), { position: 3, scale: 0.8 })),
          h('figcaption', { className: 'lore' }, b.notes[1])));
    }
    if (b.which === 'table-plan') {
      var t = b.text, zones = t.slice(2, 7);
      var pos = { I: 1, II: 2, III: 3, IV: 4, V: 5 };
      return h('figure', { className: 'book-figure book-plan' },
        h('div', { className: 'book-plan__row' }, h('div', { className: 'book-plan__box book-plan__box--wide cell' }, t[0]), h('div', { className: 'book-plan__box cell' }, t[1])),
        h('div', { className: 'book-plan__zones' }, zones.map(function (z) {
          var parts = z.split(' ');
          return h('div', { className: 'book-plan__zone', key: z }, h('span', { className: 'code' }, parts[0]), h('span', { className: 'tows-dial' }, h('span', { className: 'tows-dial__cell tows-dial__cell--' + pos[parts[1]] }, h('span', { className: 'tows-dial__num code' }, parts[1]))));
        })),
        h('div', { className: 'book-plan__note slug' }, t[9]),
        h('div', { className: 'book-plan__row' }, h('div', { className: 'book-plan__box book-plan__box--wide cell' }, t[7]), h('div', { className: 'book-plan__box book-plan__box--wide cell' }, t[8])));
    }
    if (b.which === 'cue-sheet') {
      return h('figure', { className: 'book-figure book-cues' }, b.steps.map(function (s, i) {
        return h('div', { className: 'book-cues__row', key: i },
          h('div', { className: 'book-cues__step' }, h('span', { className: 'book-cues__n figure' }, i + 1), h('span', { className: 'cell' }, s.text)),
          s.exit ? h('div', { className: 'book-cues__exit cell' }, h(T.Stamp, { variant: 'tag', dashed: true }, s.exit[0]), ' ', s.exit[1]) : null);
      }));
    }
    return null;
  }

  function panelProps(p) {
    return { id: p.id, title: p.title, tier: p.tier + (p.familiarFrom ? ' · Familiar from ' + ['', 'I', 'II', 'III', 'IV'][p.familiarFrom] : ''), faction: p.faction, hold: p.hold || undefined, final: p.final, tightFrom: p.tightFrom, secure: p.secure, conclusion: p.conclusion,
      arrivals: p.arrivals, reward: p.reward, routeNames: p.routeNames, rows: p.rows.map(function (r, i) { var o = { approach: r.approach, undertaking: r.undertaking, securing: r.securing }; if (p.effects[i + 1]) o.effect = p.effects[i + 1]; return o; }) };
  }

  function programme(p) {
    var side = p.spread && p.plates.length === 1 ? [] : p.plates.slice(0, 1), rest = p.plates.slice(side.length);
    var plates = side.map(function (b, i) { return h(T.Plate, Object.assign({ key: i }, plateProps(b.plate, 'full'))); });
    var extra = rest.map(function (b, i) { return h(T.Plate, Object.assign({ key: i }, plateProps(b.plate, 'wide'))); });
    var meta = h('div', { className: 'prog__metas' }, h('p', { className: 'prog__meta cell' }, p.meta), h('p', { className: 'prog__meta cell' }, p.faction_text), h('p', { className: 'prog__meta cell' }, p.arrivals_text));
    return h('article', { className: 'prog' + (plates.length ? ' prog--plate' : '') + (p.spread ? ' prog--spread' : '') + (p.endings.length > 3 ? ' prog--four' : ''), id: p.id, key: p.id },
      h('header', { className: 'prog__head' },
        h('div', { className: 'prog__kicker slug' }, h('span', { className: 'code' }, p.id), ' ', p.tier + ' · ' + p.faction),
        h('h2', { className: 'prog__title title-book' }, p.title)),
      h('div', { className: 'prog__top' },
        h('div', { className: 'prog__intro' },
          p.intro.map(function (x, i) { return h('p', { key: i, className: 'lore-book', dangerouslySetInnerHTML: { __html: x } }); }),
          plates.length ? meta : null),
        h('div', { className: 'prog__side' }, plates.length ? plates : meta)),
      h('div', { className: 'prog__panel' }, h(T.ProgrammePanel, panelProps(p))),
      h('h3', { className: 'prog__endings-head slug' }, 'Possible endings'),
      h(T.Endings, { endings: p.endings, compact: true }),
      p.notes.length ? h('aside', { className: 'prog__notes' }, p.notes.map(function (x, i) { return h('p', { key: i, className: 'body', dangerouslySetInnerHTML: { __html: fill(x) } }); })) : null,
      extra.length ? h('div', { className: 'prog__extra' }, extra) : null);
  }

  // ---- generic blocks -> Prose blocks (page numbers filled, plates given their files, figures turned into nodes)
  function proseBlocks(blocks, layout) {
    return blocks.map(function (b) {
      if (b.t === 'p' || b.t === 'quote') return Object.assign({}, b, { html: fill(b.html) });
      if (b.t === 'ul' || b.t === 'ol') return Object.assign({}, b, { items: b.items.map(function (it) { return Object.assign({}, it, { html: fill(it.html) }); }) });
      if (b.t === 'table') return Object.assign({}, b, { rows: b.rows.map(function (r) { return r.map(fill); }) });
      if (b.t === 'plate') return { t: 'plate', plate: plateProps(b.plate) };
      if (b.t === 'diagram') return { t: 'node', node: diagram(b) };
      if (b.t === 'h3' && b.kicker) return { t: 'node', node: h('h3', { id: b.id, className: 'tows-prose__h3 subheading' }, b.text, h('span', { className: 'book-kicker slug' }, b.kicker)) };
      return b;
    });
  }

  function chapterBody(ch) {
    var out = [], run = [];
    var flush = function () {
      if (!run.length) return;
      var len = run.reduce(function (n, b) { return n + (b.html || '').length + (b.items ? b.items.length * 200 : 0); }, 0);
      var cols = (ch.layout === 'rules' && ch.id !== 'reading-the-board-from-either-side') || (ch.layout === 'reference' && !run.some(function (b) { return b.t === 'table'; }) && len > 320) ? 2 : 1;
      out.push(h(T.Prose, { key: 'pr' + out.length, variant: ch.layout === 'lore' ? 'lore' : 'rules', columns: ch.id === 'glossary' || ch.id === 'credits-and-edition-record' || ch.id === 'using-this-book' ? 1 : cols, blocks: proseBlocks(run, ch.layout) }));
      run = [];
    };
    ch.blocks.forEach(function (b, i) {
      if (b.t === 'cards') { flush(); out.push(h('div', { className: 'book-cards', key: 'c' + i }, b.items.map(cardEl))); }
      else if (b.t === 'friends') { flush(); out.push(h('div', { className: 'book-cards', key: 'f' + i }, b.items.map(pieceEl))); }
      else if (b.t === 'powers' || b.t === 'specialists' || b.t === 'holdings') { flush(); out.push(h('div', { className: 'book-pieces', key: 'p' + i }, b.items.map(pieceEl))); }
      else if (b.t === 'programme') { flush(); out.push(programme(b)); }
      else if (b.t === 'proglist') { flush(); out.push(h(T.IndexList, { key: 'pl' + i, className: 'book-proglist', columns: 2, entries: BOOK.programmes.map(function (p) { return { label: p.title, code: p.id + (p.finale ? ' · Finale' : p.familiarFrom ? ' · Familiar' : ''), page: pageOf(p.id), href: '#' + p.id, level: 2 }; }) })); }
      else if (b.t === 'index') { flush(); out.push(h(T.IndexList, { key: 'ix' + i, className: 'book-nameindex', columns: 3, entries: BOOK.index.map(function (e) { return { label: e.label, code: e.code || undefined, page: pageOf(e.a), href: '#' + e.a, level: 2 }; }) })); }
      else if (b.t === 'h2' && (ch.layout === 'reference' || ch.layout === 'programmes' || b.major || b.fresh)) { flush(); out.push(h('h2', { key: 'h' + i, id: b.id, className: 'book-section heading' + (b.major ? ' book-section--major title-book' : '') + (b.fresh ? ' book-section--fresh' : '') }, b.text)); }
      else run.push(b);
    });
    flush();
    return out;
  }

  function Cover() {
    var m = BOOK.meta, p = BOOK.plates[1];
    return h('section', { className: 'cover', 'data-theme': 'night' },
      h('div', { className: 'cover__art', id: 'plate-01' }, h('img', { src: p.file, alt: p.title })),
      h('div', { className: 'cover__text' },
        h('div', { className: 'cover__slug slug' }, 'Channel 47 / After midnight'),
        m.world_cover ? h('h1', { className: 'cover__world' }, m.title) : h(T.Wordmark, { size: 76, layout: 'stack', tone: 'glow', as: 'h1' }),
        h('div', { className: 'cover__sub heading' }, m.subtitle),
        m.world_cover ? null : h('div', { className: 'cover__basin slug' }, 'Bellweather Basin'),
        h('div', { className: 'cover__quote' }, h(T.HostLine, { attribution: 'The invitation' }, '“Hello, Mara. We left the kitchen light on for you. You don’t have to tell us where you’ve been.”')),
        h('div', { className: 'cover__foot slug' }, m.date + ' / ' + m.rev)));
  }

  function Contents() {
    var entries = [];
    BOOK.chapters.forEach(function (ch) {
      if (ch.id === 'using-this-book') { entries.push({ label: ch.title, page: pageOf(ch.id), href: '#' + ch.id, level: 0 }); return; }
      entries.push({ label: ch.title, page: pageOf(ch.id), href: '#' + ch.id, level: 0 });
      ch.blocks.forEach(function (b) {
        if (b.t !== 'h2') return;
        var want = ch.layout === 'lore' || ch.id === 'rules-of-play' || ch.id === 'card-reference' || ch.id === 'setup-and-table-reference' || ch.id === 'bellweather' || ch.id === 'reading-the-board-from-either-side' ||
          /Timing appendix|Rulings from an ordinary deal|After a particularly hard game|Years later/.test(b.text);
        if (want) entries.push({ label: (b.code ? b.code + ' · ' : '') + b.text, page: pageOf(b.id), href: '#' + b.id, level: 2 });
      });
    });
    return h(T.IndexList, { className: 'book-toc', columns: 2, entries: entries });
  }

  function Book() {
    var chapters = BOOK.chapters;
    var using = chapters.filter(function (c) { return c.id === 'using-this-book'; })[0];
    var rest = chapters.filter(function (c) { return c.id !== 'using-this-book'; });
    return h(F, null,
      h(Cover),
      h('section', { className: 'ch ch--front', id: 'contents' },
        h(T.Chapter, { title: 'Contents' }), h(Contents),
        h('div', { className: 'front-using', id: using.id }, h('h2', { className: 'book-section heading' }, using.title), chapterBody(using))),
      rest.map(function (ch) {
        return h('section', { className: 'ch ch--' + ch.layout + ' ch-' + ch.id, id: ch.id, key: ch.id, style: { page: 'p-' + ch.id } },
          h(T.Chapter, { title: ch.title }), chapterBody(ch));
      }),
      window.PROBE ? h('section', { className: 'probe' }, window.PROBE.map(function (a) { return h('a', { key: a, href: '#' + a }, a); })) : null);
  }

  var root = ReactDOM.createRoot(document.getElementById('book'));
  ReactDOM.flushSync(function () { root.render(h(Book)); });
  Promise.all([document.fonts.ready].concat(Array.prototype.map.call(document.images, function (im) { return im.decode ? im.decode().catch(function () {}) : null; }))).then(function () { window.__ready = true; });
})();
