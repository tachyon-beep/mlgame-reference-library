/* @ds-bundle: {"format":4,"namespace":"TOWS","components":[{"name":"Glyph"},{"name":"Capability"},{"name":"Route"},{"name":"Dial"},{"name":"Stamp"},{"name":"Token"},{"name":"Track"},{"name":"Card"},{"name":"FriendCard"},{"name":"Piece"},{"name":"ProgrammePanel"},{"name":"PhaseStrip"},{"name":"Wordmark"},{"name":"Slugline"},{"name":"Callout"},{"name":"HostLine"},{"name":"Plate"},{"name":"Chapter"},{"name":"Prose"},{"name":"Endings"},{"name":"IndexList"}]} */
(() => {
  // components/src/h.js
  var h = (...args) => window.React.createElement(...args);
  var Fragment = /* @__PURE__ */ Symbol.for("react.fragment");
  var cx = (...parts) => parts.filter(Boolean).join(" ");

  // components/src/glyphs.js
  var star = (() => {
    const cx2 = 12, cy = 12.6, R = 10.2, r = 4.3, pts = [];
    for (let i = 0; i < 10; i++) {
      const a = (-90 + i * 36) * Math.PI / 180, q = i % 2 ? r : R;
      pts.push((cx2 + q * Math.cos(a)).toFixed(2) + " " + (cy + q * Math.sin(a)).toFixed(2));
    }
    return "M" + pts.join("L") + "z";
  })();
  var disc = (x, y, r) => `M${x} ${y - r}a${r} ${r} 0 1 0 0 ${2 * r}a${r} ${r} 0 1 0 0 ${-2 * r}z`;
  var line = (d, w) => `<path d="${d}" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
  var GLYPHS = {
    // ── Capabilities ─────────────────────────────────────────────────────────
    wiring: {
      group: "Capabilities",
      label: "Wiring",
      note: "A mains plug and its lead.",
      body: `<path d="M8 2.2h2.3v5.6H8zM13.7 2.2H16v5.6h-2.3zM5.4 7.4h13.2v3.8a6.6 6.6 0 0 1-5.5 6.5v1.6a1 1 0 0 0 1 1h5.4v2.3h-5.4a3.3 3.3 0 0 1-3.3-3.3v-1.6a6.6 6.6 0 0 1-5.4-6.5z"/>`
    },
    privacy: {
      group: "Capabilities",
      label: "Privacy",
      note: "A lock plate with its keyhole.",
      body: `<path d="M8 2h8a3 3 0 0 1 3 3v14a3 3 0 0 1-3 3H8a3 3 0 0 1-3-3V5a3 3 0 0 1 3-3zM12 6.6a2.8 2.8 0 0 0-1.5 5.17L9.5 17.4h5l-1-5.63A2.8 2.8 0 0 0 12 6.6z"/>`
    },
    voice: {
      group: "Capabilities",
      label: "Voice",
      note: "A speech balloon.",
      body: `<path d="M5 3.5h14a3 3 0 0 1 3 3v8a3 3 0 0 1-3 3h-7.6L6.4 21.6v-4.1H5a3 3 0 0 1-3-3v-8a3 3 0 0 1 3-3z"/>`
    },
    hands: {
      group: "Capabilities",
      label: "Hands",
      note: "A raised open hand.",
      rule: "nonzero",
      body: `<path d="M8.3 4.4a1.3 1.3 0 0 1 2.6 0V12H8.3zM11.4 2.9a1.3 1.3 0 0 1 2.6 0V12h-2.6zM14.5 3.9a1.3 1.3 0 0 1 2.6 0V12h-2.6zM17.6 6.6a1.3 1.3 0 0 1 2.6 0V13h-2.6zM8.3 10.5h11.9V16a6 6 0 0 1-6 6h-.4a5.5 5.5 0 0 1-5.5-5.5z"/>${line("M9 16.6L5.2 12.4", 2.7)}`
    },
    memory: {
      group: "Capabilities",
      label: "Memory",
      note: "A tape cassette.",
      body: `<path d="M4.5 5h15A2.5 2.5 0 0 1 22 7.5v9a2.5 2.5 0 0 1-2.5 2.5h-15A2.5 2.5 0 0 1 2 16.5v-9A2.5 2.5 0 0 1 4.5 5z${disc(8, 11, 2.4)}${disc(16, 11, 2.4)}M7.4 19l1.5-3h6.2l1.5 3z"/>`
    },
    signal: {
      group: "Capabilities",
      label: "Signal",
      note: "A transmitter and its waves.",
      body: `<path d="${disc(12, 12, 2.3)}"/>${line("M15.6 7.7a5.6 5.6 0 0 1 0 8.6M8.4 7.7a5.6 5.6 0 0 0 0 8.6M18.5 4.6a9.8 9.8 0 0 1 0 14.8M5.5 4.6a9.8 9.8 0 0 0 0 14.8", 2.2)}`
    },
    // ── Seats ────────────────────────────────────────────────────────────────
    crew: {
      group: "Seats",
      label: "Crew",
      note: "The tag: a paper label with a string hole. Anything the friends hold.",
      body: `<path d="M9.2 4.5h10.3a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H9.2a2 2 0 0 1-1.54-.72l-4.6-5.5a2 2 0 0 1 0-2.56l4.6-5.5A2 2 0 0 1 9.2 4.5z${disc(8.2, 12, 1.7)}M12.2 9.2h6.3v1.5h-6.3zM12.2 13.3h4.3v1.5h-4.3z"/>`
    },
    world: {
      group: "Seats",
      label: "World",
      note: "The tube: a 4:3 screen with its tally lamp. Anything the station puts out.",
      body: `<path d="M6.5 5.5h11A4.5 4.5 0 0 1 22 10v6a4.5 4.5 0 0 1-4.5 4.5h-11A4.5 4.5 0 0 1 2 16v-6a4.5 4.5 0 0 1 4.5-4.5z${disc(17.6, 16.2, 1.5)}"/>${line("M12 5.2L8.4 1.9M12 5.2l3.6-3.3", 1.8)}`
    },
    // ── Route and table marks ────────────────────────────────────────────────
    hard: {
      group: "Marks",
      label: "Hard route",
      note: "The star: the route that stays open when a panel is tight.",
      rule: "nonzero",
      body: `<path d="${star}"/>`
    },
    tight: {
      group: "Marks",
      label: "Closed while tight",
      note: "The dagger: the route that closes when a panel is tight, unless a seal keeps it open.",
      rule: "nonzero",
      body: `<path d="M10.9 2h2.2v5h4.7v2.2h-4.7L12.6 22h-1.2L10.9 9.2H6.2V7h4.7z"/>`
    },
    seal: {
      group: "Marks",
      label: "Seal",
      note: "No entry: the route a seal has shut.",
      body: `<path d="${disc(12, 12, 10)}M6 10.3h12v3.4H6z"/>`
    },
    supply: {
      group: "Marks",
      label: "Supply",
      note: "The tin: one Supply.",
      body: `<path d="M7 3.5h10a2 2 0 0 1 2 2v13a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-13a2 2 0 0 1 2-2zM5 7.6h14v1.5H5zM5 14.9h14v1.5H5z"/>`
    },
    intel: {
      group: "Marks",
      label: "Notes",
      note: "The eye: Notes, reveals, anything brought to light.",
      body: `<path d="M1.8 12C4.3 7.6 7.8 5.4 12 5.4S19.7 7.6 22.2 12c-2.5 4.4-6 6.6-10.2 6.6S4.3 16.4 1.8 12z${disc(12, 12, 3.6)}${disc(12, 12, 1.5)}"/>`
    },
    effort: {
      group: "Marks",
      label: "Effort",
      note: "A full pip: one available effort.",
      body: `<path d="${disc(12, 12, 7)}"/>`
    },
    fatigue: {
      group: "Marks",
      label: "Fatigue",
      note: "A half pip: Fatigue.",
      body: `<path d="${disc(12, 12, 8.2)}${disc(12, 12, 6.2)}M12 5.8a6.2 6.2 0 0 0 0 12.4z"/>`
    },
    stun: {
      group: "Marks",
      label: "Called Away",
      note: "The bolt: Called Away.",
      rule: "nonzero",
      body: `<path d="M13.6 2L5 13.6h5.3L9.4 22 19 10.2h-5.6z"/>`
    },
    used: {
      group: "Marks",
      label: "Used",
      note: "The tick: used this Night, paid, done.",
      rule: "nonzero",
      body: line("M4.8 12.8l4.7 4.7L19.4 6.6", 2.8)
    },
    // ── Phases ───────────────────────────────────────────────────────────────
    dawn: {
      group: "Phases",
      label: "Dawn",
      note: "A full sun on the horizon, arrow up.",
      rule: "nonzero",
      body: `<path d="M2 17.2h20V19H2zM6.6 15.6a5.4 5.4 0 0 1 10.8 0z"/>${line("M12 7.4V2.6M9.6 4.8L12 2.4l2.4 2.4", 1.8)}`
    },
    day: {
      group: "Phases",
      label: "Day",
      note: "Sun overhead.",
      rule: "nonzero",
      body: `<path d="${disc(12, 12, 4.4)}"/>${line("M12 2.2v2.6M12 19.2v2.6M2.2 12h2.6M19.2 12h2.6M5.1 5.1l1.8 1.8M17.1 17.1l1.8 1.8M5.1 18.9l1.8-1.8M17.1 6.9l1.8-1.8", 1.8)}`
    },
    dusk: {
      group: "Phases",
      label: "Dusk",
      note: "A hollow sun on the horizon, arrow down.",
      body: `<path d="M2 17.2h20V19H2zM6.6 15.6a5.4 5.4 0 0 1 10.8 0zM8.5 15.6h7a3.5 3.5 0 0 0-7 0z"/>${line("M12 2.4v4.8M9.6 5L12 7.4 14.4 5", 1.8)}`
    },
    night: {
      group: "Phases",
      label: "Night",
      note: "A crescent moon.",
      rule: "nonzero",
      body: `<path d="M14.8 2.6A9.6 9.6 0 1 0 21.4 14.6 7.6 7.6 0 0 1 14.8 2.6z"/>`
    },
    aftermath: {
      group: "Phases",
      label: "Sign-Off",
      note: "Tally marks: both seats score together.",
      rule: "nonzero",
      body: line("M5 5v14M9.5 5v14M14 5v14M18.5 5v14M2.6 15.4L21 8.6", 1.9)
    }
  };
  var CAPS = {
    wiring: { code: "Wi", name: "Wiring" },
    privacy: { code: "Pr", name: "Privacy" },
    voice: { code: "Vo", name: "Voice" },
    hands: { code: "Ha", name: "Hands" },
    memory: { code: "Me", name: "Memory" },
    signal: { code: "Si", name: "Signal" }
  };

  // components/src/marks.jsx
  var ROMAN = ["", "I", "II", "III", "IV", "V", "VI"];
  var CODE_TO_KIND = Object.fromEntries(Object.entries(CAPS).map(([k, v]) => [v.code.toLowerCase(), k]));
  function capKind(kind) {
    if (!kind) return null;
    const k = String(kind).toLowerCase();
    return CAPS[k] ? k : CODE_TO_KIND[k] || null;
  }
  function parseClause(c) {
    if (c && typeof c === "object") {
      const kind2 = capKind(c.kind);
      return kind2 ? { kind: kind2, level: c.level } : null;
    }
    const m = /^\s*([A-Za-z]+)\s*(\d)?\s*$/.exec(String(c));
    if (!m) return null;
    const kind = capKind(m[1]);
    return kind ? { kind, level: m[2] ? +m[2] : void 0 } : null;
  }
  function parseClauses(v) {
    const list = Array.isArray(v) ? v : String(v || "").split("+");
    return list.map(parseClause).filter(Boolean);
  }
  function parseRoute(s) {
    const m = /^\s*([★*])?\s*([A-Za-z])\s*(†)?\s*:\s*(.*)$/.exec(String(s));
    if (!m) return { label: "", hard: false, tight: false, clauses: parseClauses(s) };
    return { label: m[2].toUpperCase(), hard: !!m[1], tight: !!m[3], clauses: parseClauses(m[4]) };
  }
  function rich(text) {
    if (typeof text !== "string") return text;
    const out = [];
    const re = /\{([A-Za-z]{2,})\s*(\d)?\}/g;
    let last = 0, m, i = 0;
    while (m = re.exec(text)) {
      const kind = capKind(m[1]);
      if (!kind) continue;
      if (m.index > last) out.push(text.slice(last, m.index));
      out.push(/* @__PURE__ */ h(Capability, { key: "cap" + i++, kind, level: m[2] ? +m[2] : void 0 }));
      last = m.index + m[0].length;
    }
    if (last < text.length) out.push(text.slice(last));
    return out;
  }
  function Glyph({ name, size = 16, title, className, style }) {
    const g = GLYPHS[name];
    if (!g) return null;
    return /* @__PURE__ */ h(
      "svg",
      {
        className: cx("tows-glyph", className),
        viewBox: "0 0 24 24",
        width: size,
        height: size,
        fill: "currentColor",
        fillRule: g.rule || "evenodd",
        role: title ? "img" : void 0,
        "aria-label": title || void 0,
        "aria-hidden": title ? void 0 : true,
        style,
        dangerouslySetInnerHTML: { __html: g.body }
      }
    );
  }
  function Capability({ kind, level, size = "sm", state = "plain", name = false, className }) {
    const k = capKind(kind);
    if (!k) return null;
    const c = CAPS[k];
    const label = c.name + (level != null ? " " + level : "") + (state !== "plain" ? ", " + state : "");
    return /* @__PURE__ */ h("span", { className: cx("tows-cap", "tows-cap--" + size, "tows-cap--" + state, className), role: "img", "aria-label": label, title: label }, /* @__PURE__ */ h(Glyph, { name: k, size: size === "lg" ? 18 : 10 }), /* @__PURE__ */ h("span", { className: "tows-cap__code code" }, name ? c.name : c.code), level != null && /* @__PURE__ */ h("span", { className: cx("tows-cap__level", size === "lg" ? "figure" : "code") }, level));
  }
  function Route({ notation, label, clauses, hard, tight, closed = false, sealed, risen = [], size = "sm", className }) {
    const p = notation ? parseRoute(notation) : null;
    const letter = label != null ? label : p ? p.label : "";
    const list = clauses != null ? parseClauses(clauses) : p ? p.clauses : [];
    const isHard = hard != null ? hard : p ? p.hard : false;
    const isTight = tight != null ? tight : p ? p.tight : false;
    const shut = sealed === "shut";
    const off = closed || shut;
    const spoken = "Route " + letter + (isHard ? ", hard" : "") + (isTight ? ", closed while tight" : "") + (shut ? ", sealed shut" : off ? ", closed" : "") + ": " + list.map((c) => CAPS[c.kind].name + (c.level != null ? " " + c.level : "")).join(" and ");
    return /* @__PURE__ */ h("span", { className: cx("tows-route", off && "is-closed", className), role: "group", "aria-label": spoken }, /* @__PURE__ */ h("span", { className: "tows-route__mark" }, isHard && /* @__PURE__ */ h(Glyph, { name: "hard", size: 10 })), /* @__PURE__ */ h("span", { className: "tows-route__label code" }, /* @__PURE__ */ h("span", { className: "tows-route__letter" }, letter), isTight && /* @__PURE__ */ h(Glyph, { name: "tight", size: 10 })), /* @__PURE__ */ h("span", { className: "tows-route__clauses" }, list.map((c, i) => /* @__PURE__ */ h(Capability, { key: i, kind: c.kind, level: c.level, size, state: off ? "off" : risen[i] ? "risen" : "plain" }))), shut && /* @__PURE__ */ h(Glyph, { name: "seal", size: 12, className: "tows-route__seal" }), sealed === "open" && /* @__PURE__ */ h("span", { className: "tows-route__kept slug" }, "Kept open"));
  }
  function Dial({ position, hold, final = 4, tightFrom, size = "md", className }) {
    const steps = [];
    for (let n = 1; n <= final; n++) steps.push(n);
    const spoken = "Dial" + (position ? " at " + ROMAN[position] : "") + ", final at " + ROMAN[final] + (hold ? ", Ratings at " + ROMAN[hold] : "") + (tightFrom ? ", tight from " + ROMAN[tightFrom] : "");
    return /* @__PURE__ */ h("span", { className: cx("tows-dial", "tows-dial--" + size, className), role: "img", "aria-label": spoken }, steps.map((n) => {
      const tags = [];
      if (hold === n) tags.push("Ratings");
      if (tightFrom === n) tags.push("Tight");
      if (final === n) tags.push("Final");
      return /* @__PURE__ */ h("span", { key: n, className: cx("tows-dial__step", position === n && "is-current", hold === n && "is-hold", tightFrom && n >= tightFrom && "is-tight") }, /* @__PURE__ */ h("span", { className: cx("tows-dial__cell", "tows-dial__cell--" + n) }, /* @__PURE__ */ h("span", { className: "tows-dial__num code" }, ROMAN[n])), size !== "sm" && /* @__PURE__ */ h("span", { className: "tows-dial__tag slug" }, tags.join("\n")));
    }));
  }
  function Stamp({ tone = "plain", variant = "stamp", dashed = false, glyph, children, className }) {
    return /* @__PURE__ */ h("span", { className: cx("tows-stamp", "tows-stamp--" + variant, "tows-stamp--" + tone, dashed && "is-dashed", variant === "stamp" ? "stamp" : "slug", className) }, glyph && /* @__PURE__ */ h(Glyph, { name: glyph, size: variant === "stamp" ? 12 : 9 }), children);
  }
  var TOKENS = {
    supply: ["supply", "Supply"],
    intel: ["intel", "Notes"],
    effort: ["effort", "Effort"],
    fatigue: ["fatigue", "Fatigue"],
    stun: ["stun", "Called Away"],
    seal: ["seal", "Seal"],
    signal: ["signal", "Reserve"],
    used: ["used", "Used"],
    strain: [null, "Strain"],
    number: [null, null]
  };
  function Token({ kind = "supply", count, label, seat, tone, size = "md", className }) {
    const [glyph, word] = TOKENS[kind] || TOKENS.number;
    const text = label != null ? label : word;
    const big = kind === "number" ? "#" + (count != null ? count : "") : kind === "strain" ? String(count != null ? count : 0) : null;
    const spoken = [count != null && kind !== "number" ? count : null, text || (kind === "number" ? "Marker " + (count != null ? count : "") : "")].filter((x) => x != null && x !== "").join(" ");
    return /* @__PURE__ */ h("span", { className: cx("tows-token", "tows-token--" + size, seat && "tows-token--" + seat, tone && "tows-token--" + tone, className), role: "img", "aria-label": spoken, title: spoken }, /* @__PURE__ */ h("span", { className: "tows-token__face" }, glyph && /* @__PURE__ */ h(Glyph, { name: glyph, size: size === "sm" ? 18 : 28 }), big != null && /* @__PURE__ */ h("span", { className: "tows-token__big figure" }, big), glyph && count != null && /* @__PURE__ */ h("span", { className: "tows-token__count figure" }, count)), size !== "sm" && text && /* @__PURE__ */ h("span", { className: "tows-token__label slug" }, text));
  }
  function Track({ label, min = 0, max, value, mode = "marker", seat, alertFrom, className }) {
    const cells = [];
    for (let n = min; n <= max; n++) cells.push(n);
    return /* @__PURE__ */ h("span", { className: cx("tows-track", seat && "tows-track--" + seat, className), role: "img", "aria-label": (label ? label + ": " : "") + value + " of " + max }, label && /* @__PURE__ */ h("span", { className: "tows-track__label slug" }, label), /* @__PURE__ */ h("span", { className: "tows-track__cells" }, cells.map((n) => /* @__PURE__ */ h("span", { key: n, className: cx("tows-track__cell", "code", (mode === "fill" ? n <= value : n === value) && "is-on", alertFrom != null && n >= alertFrom && "is-alert") }, n))));
  }

  // components/src/cards.jsx
  var DECK = { crew: "People Who Pick Up", world: "Tonight on Channel 47" };
  var WHEN = { tool: "day", day: "day", "day plan": "day", attachment: "day", power: "day", fixture: "day", reply: "night", plan: "night", "night plan": "night" };
  var WHAT = { day: "Plan", "day plan": "Plan", "night plan": "Plan" };
  var zoom = (scale) => scale && scale !== 1 ? { zoom: scale } : void 0;
  function Band({ seat, id, cost, costLabel, title, titleClass = "title-card" }) {
    return /* @__PURE__ */ h("header", { className: "tows-card__band" }, /* @__PURE__ */ h("div", { className: "tows-card__ids" }, seat && /* @__PURE__ */ h(Glyph, { name: seat, size: 13, title: seat === "world" ? "World" : "Crew" }), id && /* @__PURE__ */ h("span", { className: "tows-card__id code" }, id), cost != null && /* @__PURE__ */ h("span", { className: "tows-card__cost figure", role: "img", "aria-label": (costLabel || "Cost") + " " + cost }, cost)), /* @__PURE__ */ h("h3", { className: cx("tows-card__title", titleClass) }, title));
  }
  function Back({ seat, marker, deck, slip, scale, onTable, className }) {
    return /* @__PURE__ */ h(
      "article",
      {
        className: cx("tows-card", "tows-card--" + seat, slip && "tows-card--slip", "is-facedown", onTable && "is-on-table", className),
        style: zoom(scale),
        "aria-label": (seat === "world" ? "World" : "Crew") + " card, face down" + (marker != null ? ", marker " + marker : "")
      },
      /* @__PURE__ */ h("span", { className: "tows-card__frame" }),
      /* @__PURE__ */ h(Glyph, { name: seat, size: slip ? 40 : 56 }),
      /* @__PURE__ */ h("span", { className: "tows-card__deck slug" }, deck || DECK[seat]),
      marker != null && /* @__PURE__ */ h("span", { className: "tows-card__marker figure" }, "#", marker)
    );
  }
  function Gives({ gives }) {
    if (!gives) return null;
    const options = (Array.isArray(gives) ? gives : String(gives).split(/\s*(?:\/|\bor\b)\s*/)).map(parseClause).filter(Boolean);
    return /* @__PURE__ */ h("div", { className: "tows-card__gives" }, options.map((c, i) => /* @__PURE__ */ h(Fragment, { key: i }, i > 0 && /* @__PURE__ */ h("span", { className: "tows-card__or slug" }, "or"), /* @__PURE__ */ h(Capability, { kind: c.kind, level: c.level, size: "lg", name: options.length === 1 }))));
  }
  function Rows({ rows }) {
    if (!rows || !rows.length) return null;
    return /* @__PURE__ */ h("dl", { className: "tows-card__rows" }, rows.map((r, i) => /* @__PURE__ */ h("div", { className: "tows-card__row", key: i }, /* @__PURE__ */ h("dt", { className: "slug" }, r.label), /* @__PURE__ */ h("dd", { className: "rules" }, r.clauses ? /* @__PURE__ */ h(Clauses, { clauses: r.clauses }) : rich(r.text)))));
  }
  function Clauses({ clauses }) {
    return /* @__PURE__ */ h("span", { className: "tows-route__clauses" }, parseClauses(clauses).map((c, i) => /* @__PURE__ */ h(Capability, { key: i, kind: c.kind, level: c.level })));
  }
  function Card({
    seat = "crew",
    id,
    title,
    cost,
    type,
    when,
    window: win,
    keywords = [],
    gives,
    rows,
    children,
    flavour,
    art,
    artAlt = "",
    deck,
    copies,
    revision,
    faceDown = false,
    marker,
    scale,
    onTable = false,
    grow = false,
    className
  }) {
    if (faceDown) return /* @__PURE__ */ h(Back, { seat, marker, deck, scale, onTable, className });
    const phase = when || WHEN[String(type || "").toLowerCase()];
    return /* @__PURE__ */ h("article", { className: cx("tows-card", "tows-card--" + seat, onTable && "is-on-table", grow && "can-grow", className), style: zoom(scale) }, /* @__PURE__ */ h(Band, { seat, id, cost, costLabel: "Cost in Supplies", title }), /* @__PURE__ */ h("div", { className: "tows-card__type slug" }, /* @__PURE__ */ h("span", { className: "tows-card__when" }, phase && /* @__PURE__ */ h(Glyph, { name: phase, size: 10 }), /* @__PURE__ */ h("span", { className: "tows-card__what" }, [phase, WHAT[String(type || "").toLowerCase()] || type, win].filter(Boolean).join(" · "))), keywords.length > 0 && /* @__PURE__ */ h("span", { className: "tows-card__tags" }, keywords.map((k) => /* @__PURE__ */ h(Stamp, { key: k, variant: "tag" }, k)))), art && /* @__PURE__ */ h("div", { className: "tows-card__art" }, /* @__PURE__ */ h("img", { src: art, alt: artAlt })), /* @__PURE__ */ h("div", { className: "tows-card__body" }, /* @__PURE__ */ h(Gives, { gives }), /* @__PURE__ */ h(Rows, { rows }), children != null && children !== false && /* @__PURE__ */ h("p", { className: "tows-card__text rules" }, rich(children))), flavour && /* @__PURE__ */ h("p", { className: "tows-card__lore lore" }, flavour), /* @__PURE__ */ h("footer", { className: "tows-card__foot slug" }, /* @__PURE__ */ h("span", null, deck || DECK[seat]), /* @__PURE__ */ h("span", null, [copies ? copies + "×" : null, revision].filter(Boolean).join(" · "))));
  }
  function FriendCard({
    name,
    capabilities = [],
    line: line2,
    tags = [],
    effort = 3,
    effortMax = 3,
    fatigue,
    stunned = false,
    committed = false,
    revision,
    scale,
    onTable = false,
    grow = false,
    className
  }) {
    const caps = parseClauses(capabilities);
    const pips = [];
    for (let i = 0; i < effortMax; i++) pips.push(i < effort);
    return /* @__PURE__ */ h("article", { className: cx("tows-card", "tows-card--crew", "tows-friend", onTable && "is-on-table", grow && "can-grow", className), style: zoom(scale) }, /* @__PURE__ */ h(Band, { seat: "crew", id: "Friend", title: name, titleClass: "title-panel" }), /* @__PURE__ */ h("div", { className: "tows-card__type slug" }, /* @__PURE__ */ h("span", { className: "tows-card__what" }, ["Crew", ...tags].join(" · ")), /* @__PURE__ */ h("span", { className: "tows-card__tags" }, committed && /* @__PURE__ */ h(Stamp, { variant: "tag", tone: "crew" }, "At the job"), stunned && /* @__PURE__ */ h(Stamp, { variant: "tag", glyph: "stun" }, "Called Away"), fatigue && /* @__PURE__ */ h(Stamp, { variant: "tag", glyph: "fatigue", tone: "live" }, "Fatigue"))), /* @__PURE__ */ h("div", { className: "tows-card__body" }, /* @__PURE__ */ h("div", { className: "tows-friend__caps" }, caps.map((c, i) => /* @__PURE__ */ h(Capability, { key: i, kind: c.kind, level: c.level, size: "lg", name: true, state: stunned ? "suppressed" : "plain" }))), /* @__PURE__ */ h("div", { className: "tows-friend__effort", role: "img", "aria-label": "Effort " + effort + " of " + effortMax }, /* @__PURE__ */ h("span", { className: "slug" }, "Effort"), pips.map((on, i) => /* @__PURE__ */ h("span", { key: i, className: cx("tows-pip", on && "is-on") })))), line2 && /* @__PURE__ */ h("p", { className: "tows-card__lore lore" }, line2), /* @__PURE__ */ h("footer", { className: "tows-card__foot slug" }, /* @__PURE__ */ h("span", null, "The six friends"), /* @__PURE__ */ h("span", null, revision)));
  }
  var KIND = { power: "Fixture", specialist: "Specialist", holding: "Holding", helper: "Helper" };
  function Piece({
    kind = "specialist",
    seat = "world",
    id,
    name,
    faction,
    pay,
    move,
    hire,
    helper,
    strain,
    text,
    anchor,
    keywords = [],
    temporary = false,
    used = false,
    flavour,
    faceDown = false,
    marker,
    scale,
    onTable = false,
    grow = false,
    className
  }) {
    if (faceDown) return /* @__PURE__ */ h(Back, { seat, marker, deck: "Station piece", slip: true, scale, onTable, className });
    const figs = [["Pay", pay], ["Move", move], ["Ask", hire]].filter((f) => f[1] != null);
    return /* @__PURE__ */ h("article", { className: cx("tows-card", "tows-card--slip", "tows-card--" + seat, onTable && "is-on-table", grow && "can-grow", className), style: zoom(scale) }, /* @__PURE__ */ h(Band, { seat, id, title: name }), /* @__PURE__ */ h("div", { className: "tows-card__type slug" }, /* @__PURE__ */ h("span", { className: "tows-card__what" }, [KIND[kind] || kind, faction].filter(Boolean).join(" · "))), /* @__PURE__ */ h("div", { className: "tows-card__body" }, (figs.length > 0 || keywords.length > 0 || temporary || used) && /* @__PURE__ */ h("div", { className: "tows-piece__figs" }, figs.map(([k, v]) => /* @__PURE__ */ h("span", { className: "tows-piece__fig", key: k }, /* @__PURE__ */ h("span", { className: "slug" }, k), /* @__PURE__ */ h("span", { className: "code" }, v))), temporary && /* @__PURE__ */ h(Stamp, { variant: "tag", dashed: true }, "Temporary"), used && /* @__PURE__ */ h(Stamp, { variant: "tag", glyph: "used" }, "Used"), keywords.map((k) => /* @__PURE__ */ h(Stamp, { key: k, variant: "tag" }, k))), text && /* @__PURE__ */ h("p", { className: "tows-card__text rules" }, rich(text)), helper && /* @__PURE__ */ h("dl", { className: "tows-card__rows" }, /* @__PURE__ */ h("div", { className: "tows-card__row" }, /* @__PURE__ */ h("dt", { className: "slug" }, "Helper"), /* @__PURE__ */ h("dd", { className: "rules" }, rich(helper)))), anchor && /* @__PURE__ */ h("dl", { className: "tows-card__rows" }, /* @__PURE__ */ h("div", { className: "tows-card__row" }, /* @__PURE__ */ h("dt", { className: "slug" }, "Anchor"), /* @__PURE__ */ h("dd", { className: "rules" }, /* @__PURE__ */ h(Clauses, { clauses: anchor })))), strain != null && /* @__PURE__ */ h(Track, { label: "Strain", min: 0, max: 3, value: strain, alertFrom: 3 })), flavour && /* @__PURE__ */ h("p", { className: "tows-card__lore lore" }, flavour));
  }
  var STAGES = [["approach", "Approach"], ["undertaking", "Undertaking"], ["securing", "Securing"]];
  function ProgrammePanel({
    id,
    title,
    tier = "Minor",
    faction,
    hold,
    final,
    tightFrom,
    secure,
    conclusion,
    arrivals,
    reward,
    rows = [],
    position,
    seals = {},
    routeNames,
    variant = "panel",
    scale,
    onTable = false,
    className
  }) {
    const last = final || rows.length || 4;
    const awards = /* @__PURE__ */ h(Fragment, null, secure != null && /* @__PURE__ */ h(Stamp, { variant: "tag", tone: "crew", glyph: "crew" }, "Secure ", secure), conclusion != null && /* @__PURE__ */ h(Stamp, { variant: "tag", tone: "world", glyph: "world" }, "Airs ", conclusion));
    if (variant === "slip") {
      return /* @__PURE__ */ h("article", { className: cx("tows-card", "tows-card--slip", "tows-card--programme", onTable && "is-on-table", className), style: zoom(scale) }, /* @__PURE__ */ h(Band, { id, title }), /* @__PURE__ */ h("div", { className: "tows-card__type slug" }, /* @__PURE__ */ h("span", { className: "tows-card__what" }, [tier, faction].filter(Boolean).join(" · "))), /* @__PURE__ */ h("div", { className: "tows-card__body" }, /* @__PURE__ */ h(Dial, { size: "sm", position, hold, final: last, tightFrom }), /* @__PURE__ */ h("div", { className: "tows-slip__awards" }, awards)), /* @__PURE__ */ h("footer", { className: "tows-card__foot slug" }, /* @__PURE__ */ h("span", null, "Program")));
    }
    return /* @__PURE__ */ h("article", { className: cx("tows-panel", onTable && "is-on-table", className), style: zoom(scale) }, /* @__PURE__ */ h("header", { className: "tows-panel__head" }, /* @__PURE__ */ h("div", null, /* @__PURE__ */ h("div", { className: "tows-panel__slug slug" }, /* @__PURE__ */ h("span", { className: "code" }, id), /* @__PURE__ */ h("span", null, [tier, faction].filter(Boolean).join(" · "))), /* @__PURE__ */ h("h3", { className: "tows-panel__title title-panel", "data-position": position || void 0 }, title)), /* @__PURE__ */ h("div", { className: "tows-panel__side" }, /* @__PURE__ */ h("span", { className: "tows-panel__awards" }, awards), /* @__PURE__ */ h("span", { className: "tows-panel__key slug" }, /* @__PURE__ */ h(Glyph, { name: "hard", size: 9 }), " hard ", /* @__PURE__ */ h(Glyph, { name: "tight", size: 9 }), " shut when tight ", /* @__PURE__ */ h("b", null, "bold"), " rose"))), /* @__PURE__ */ h("div", { className: "tows-panel__grid", role: "table", "aria-label": "Routes for " + title }, /* @__PURE__ */ h("div", { className: "tows-panel__row tows-panel__row--head", role: "row" }, /* @__PURE__ */ h("span", { className: "tows-panel__colhead slug", role: "columnheader" }, "Dial"), STAGES.map(([key, label]) => /* @__PURE__ */ h("span", { key: label, className: "tows-panel__colhead slug", role: "columnheader" }, label, routeNames && routeNames[key] && Object.entries(routeNames[key]).map(([letter, text]) => /* @__PURE__ */ h("span", { key: letter, className: "tows-panel__routename" }, /* @__PURE__ */ h("b", { className: "code" }, letter), text))))), rows.slice(0, last).map((row, i) => {
      const n = i + 1;
      const tight = tightFrom != null && n >= tightFrom;
      const tags = [];
      if (hold === n) tags.push("Ratings");
      if (tightFrom === n) tags.push("Tight");
      if (last === n) tags.push("Final");
      return /* @__PURE__ */ h("div", { key: n, className: cx("tows-panel__row", position === n && "is-current", tight && "is-tight", row.effect && "has-effect"), role: "row" }, /* @__PURE__ */ h("span", { className: "tows-panel__num", role: "rowheader", "aria-label": ["Position " + ROMAN[n], ...tags].join(", ") }, /* @__PURE__ */ h("span", { className: cx("tows-dial__cell", "tows-dial__cell--" + n, "tows-dial__cell--row") }, /* @__PURE__ */ h("span", { className: "tows-dial__num code" }, ROMAN[n]), tags.map((tag) => /* @__PURE__ */ h("span", { key: tag, className: "tows-dial__rowtag slug" }, tag)))), STAGES.map(([key]) => /* @__PURE__ */ h("span", { key, className: "tows-panel__cell", role: "cell" }, (row[key] || []).map((notation, j) => {
        const r = parseRoute(notation);
        const before = i > 0 && rows[i - 1][key] && rows[i - 1][key][j] ? parseRoute(rows[i - 1][key][j]).clauses : null;
        const sameKinds = before && before.length === r.clauses.length && before.every((b, x) => b.kind === r.clauses[x].kind);
        const risen = !before ? [] : sameKinds ? r.clauses.map((cl, x) => cl.level !== before[x].level) : r.clauses.map(() => true);
        const shutLetter = seals[key];
        const sealed = shutLetter ? shutLetter === r.label ? "shut" : void 0 : void 0;
        const closed = !shutLetter && tight && r.tight;
        return /* @__PURE__ */ h(Route, { key: j, label: r.label, clauses: r.clauses, hard: r.hard, tight: r.tight, closed, sealed, risen });
      }))), row.effect && /* @__PURE__ */ h("span", { className: "tows-panel__effect rules", role: "cell" }, rich(row.effect)));
    })), (arrivals || reward) && /* @__PURE__ */ h("footer", { className: "tows-panel__foot cell" }, arrivals && /* @__PURE__ */ h("span", null, /* @__PURE__ */ h("b", { className: "slug" }, "Arrivals"), arrivals), reward && /* @__PURE__ */ h("span", null, /* @__PURE__ */ h("b", { className: "slug" }, "Reward"), reward)));
  }

  // components/src/table.jsx
  var PHASES = ["dawn", "day", "dusk", "night", "aftermath"];
  var LABEL = { dawn: "Dawn", day: "Day", dusk: "Dusk", night: "Night", aftermath: "Sign-Off" };
  function PhaseStrip({ phase = "dawn", cycle, of = 10, first, className }) {
    const at = PHASES.indexOf(phase);
    const lead = first != null ? first : cycle != null ? cycle % 2 ? "world" : "crew" : null;
    return /* @__PURE__ */ h("div", { className: cx("tows-phases", className), role: "group", "aria-label": "Phase: " + LABEL[phase] + (cycle != null ? ", cycle " + cycle + " of " + of : "") }, /* @__PURE__ */ h("ol", { className: "tows-phases__list" }, PHASES.map((p, i) => /* @__PURE__ */ h("li", { key: p, className: cx("tows-phases__item", "slug", i < at && "is-past", i === at && "is-current"), "aria-current": i === at ? "step" : void 0 }, /* @__PURE__ */ h(Glyph, { name: p, size: 14 }), /* @__PURE__ */ h("span", null, LABEL[p])))), (cycle != null || lead) && /* @__PURE__ */ h("div", { className: "tows-phases__meta slug" }, cycle != null && /* @__PURE__ */ h("span", null, "Cycle ", /* @__PURE__ */ h("b", { className: "code" }, cycle), " / ", of), lead && /* @__PURE__ */ h(Stamp, { variant: "tag", tone: lead, glyph: lead }, lead === "world" ? "World first" : "Crew first")));
  }

  // components/src/book.jsx
  function Wordmark({ size = 72, layout = "pair", ghost = true, tone = "ink", as: Tag = "span", className }) {
    const off = Math.max(1, Math.round(size / 18));
    const stayed = /* @__PURE__ */ h("span", { className: "tows-wordmark__stayed", style: ghost ? { textShadow: off + "px " + off + "px 0 var(--lantern)" } : void 0 }, "Stayed");
    const lines = layout === "stack" ? [["The One"], ["Who"], [stayed]] : layout === "line" ? [["The One Who ", stayed]] : [["The One"], ["Who ", stayed]];
    return /* @__PURE__ */ h(Tag, { className: cx("tows-wordmark", tone === "glow" && "tows-wordmark--glow", "wordmark", className), style: { fontSize: size + "px" }, "aria-label": "The One Who Stayed" }, lines.map((parts, i) => /* @__PURE__ */ h("span", { key: i, className: "tows-wordmark__line", "aria-hidden": "true" }, parts.map((p, j) => /* @__PURE__ */ h("span", { key: j }, p)))));
  }
  function Slugline({ left = "Channel 47 / Bellweather Basin", right, position = "head", className }) {
    return /* @__PURE__ */ h("div", { className: cx("tows-slug", "tows-slug--" + position, "slug", className) }, /* @__PURE__ */ h("span", null, left), /* @__PURE__ */ h("span", null, right));
  }
  var CALLOUT = { example: "Example", ruling: "Ruling", variant: "Variant", note: "Note" };
  function Callout({ kind = "example", title, reference, children, className }) {
    return /* @__PURE__ */ h("aside", { className: cx("tows-callout", "tows-callout--" + kind, className) }, /* @__PURE__ */ h("div", { className: "tows-callout__head slug" }, /* @__PURE__ */ h("span", null, CALLOUT[kind] || kind), reference && /* @__PURE__ */ h("span", null, reference)), title && /* @__PURE__ */ h("h4", { className: "tows-callout__title heading" }, title), /* @__PURE__ */ h("div", { className: "tows-callout__body body" }, children));
  }
  function HostLine({ children, attribution, variant = "page", className }) {
    return /* @__PURE__ */ h("blockquote", { className: cx("tows-host", "tows-host--" + variant, className) }, /* @__PURE__ */ h("p", { className: "tows-host__words host" }, children), attribution && /* @__PURE__ */ h("footer", { className: "tows-host__by slug" }, attribution));
  }
  function Plate({ src, alt, number, title, caption, size = "wide", id, className }) {
    const label = [number != null ? "Plate " + String(number).padStart(2, "0") : null, title].filter(Boolean).join(" · ");
    return /* @__PURE__ */ h("figure", { id, className: cx("tows-plate", "tows-plate--" + size, className) }, /* @__PURE__ */ h("img", { className: "tows-plate__img", src, alt: alt || title || "" }), (label || caption) && /* @__PURE__ */ h("figcaption", { className: "tows-plate__cap" }, label && /* @__PURE__ */ h("span", { className: "tows-plate__slug slug" }, label), caption && /* @__PURE__ */ h("span", { className: "tows-plate__text lore" }, caption)));
  }
  function Chapter({ title, kicker, id, className }) {
    return /* @__PURE__ */ h("header", { className: cx("tows-chapter", className), id }, kicker && /* @__PURE__ */ h("div", { className: "tows-chapter__kicker slug" }, kicker), /* @__PURE__ */ h("h1", { className: "tows-chapter__title title-book" }, title));
  }
  var inner = (html) => ({ dangerouslySetInnerHTML: { __html: html } });
  function Prose({ blocks = [], variant = "rules", columns = 1, className }) {
    const text = variant === "lore" ? "lore-book" : "body";
    const out = [];
    blocks.forEach((b, i) => {
      const k = b.id || i;
      if (b.t === "h2") {
        out.push(/* @__PURE__ */ h("h2", { key: k, id: b.id, className: "tows-prose__h2 heading" }, b.code && /* @__PURE__ */ h("span", { className: "tows-prose__code code" }, b.code), b.text));
      } else if (b.t === "h3") {
        out.push(/* @__PURE__ */ h("h3", { key: k, id: b.id, className: "tows-prose__h3 subheading" }, b.text));
      } else if (b.t === "p") {
        out.push(/* @__PURE__ */ h("p", { key: k, id: b.id, className: cx("tows-prose__p", text), ...inner(b.html) }));
      } else if (b.t === "quote") {
        out.push(/* @__PURE__ */ h("blockquote", { key: k, className: cx("tows-prose__quote", "lore-book"), ...inner(b.html) }));
      } else if (b.t === "ul" || b.t === "ol") {
        const Tag = b.t;
        out.push(
          /* @__PURE__ */ h(Tag, { key: k, className: cx("tows-prose__list", text), start: b.t === "ol" && b.items[0] && b.items[0].n ? b.items[0].n : void 0 }, b.items.map((it, j) => /* @__PURE__ */ h("li", { key: j, id: it.id, ...inner(it.html) })))
        );
      } else if (b.t === "table") {
        out.push(
          /* @__PURE__ */ h("table", { key: k, className: cx("tows-prose__table", "cell", b.wide && "is-wide", b.figures && "is-figures") }, b.head && /* @__PURE__ */ h("thead", null, /* @__PURE__ */ h("tr", null, b.head.map((c, j) => /* @__PURE__ */ h("th", { key: j, className: "slug", ...inner(c) })))), /* @__PURE__ */ h("tbody", null, b.rows.map((r, j) => /* @__PURE__ */ h("tr", { key: j, id: b.rowIds ? b.rowIds[j] : void 0 }, r.map((c, n) => /* @__PURE__ */ h("td", { key: n, ...inner(c) }))))))
        );
      } else if (b.t === "plate") {
        out.push(/* @__PURE__ */ h(Plate, { key: k, ...b.plate }));
      } else if (b.t === "node") {
        out.push(/* @__PURE__ */ h(Fragment, { key: k }, b.node));
      }
    });
    return /* @__PURE__ */ h("div", { className: cx("tows-prose", "tows-prose--" + variant, columns === 2 && "tows-prose--columns", className) }, out);
  }
  var ENDING = { secure: ["crew", false, "Secure"], salvage: ["plain", true, "Salvage"], conclusion: ["world", false, "Airs"] };
  function Endings({ secure, salvage, conclusion, endings, compact = false, className }) {
    const list = endings || [["secure", secure], ["salvage", salvage], ["conclusion", conclusion]].filter((e) => e[1]).map(([kind, text]) => ({ kind, text }));
    return /* @__PURE__ */ h("div", { className: cx("tows-endings", list.length > 3 && "tows-endings--four", className) }, list.map((e, i) => {
      const [tone, dashed, word] = ENDING[e.kind] || ENDING.salvage;
      const [head, ...which] = (e.label || word).split(" · ");
      return /* @__PURE__ */ h("section", { key: i, className: "tows-endings__one" }, /* @__PURE__ */ h("div", { className: "tows-endings__head" }, /* @__PURE__ */ h(Stamp, { tone, dashed }, head), which.length > 0 && /* @__PURE__ */ h("span", { className: "tows-endings__which slug" }, which.join(" · "))), /* @__PURE__ */ h("p", { className: cx("tows-endings__text", compact ? "cell" : "body") }, e.text));
    }));
  }
  function IndexList({ entries = [], columns = 1, className }) {
    return /* @__PURE__ */ h("ol", { className: cx("tows-index", className), style: columns > 1 ? { columnCount: columns } : void 0 }, entries.map((e, i) => {
      const row = /* @__PURE__ */ h(Fragment, null, /* @__PURE__ */ h("span", { className: cx("tows-index__label", e.level === 2 ? "cell" : "body") }, e.label), e.code && /* @__PURE__ */ h("span", { className: "tows-index__code code" }, e.code), /* @__PURE__ */ h("span", { className: "tows-index__dots", "aria-hidden": "true" }), /* @__PURE__ */ h("span", { className: "tows-index__page code" }, e.page));
      return /* @__PURE__ */ h("li", { key: i, className: cx("tows-index__row", e.level === 2 && "is-sub", e.level === 0 && "is-chapter") }, e.href ? /* @__PURE__ */ h("a", { className: "tows-index__link", href: e.href }, row) : /* @__PURE__ */ h("span", { className: "tows-index__link" }, row));
    }));
  }

  // components/src/index.jsx
  var api = {
    Glyph,
    Capability,
    Route,
    Dial,
    Stamp,
    Token,
    Track,
    Card,
    FriendCard,
    Piece,
    ProgrammePanel,
    PhaseStrip,
    Wordmark,
    Slugline,
    Callout,
    HostLine,
    Plate,
    Chapter,
    Prose,
    Endings,
    IndexList,
    util: { parseClause, parseClauses, parseRoute, glyphNames: Object.keys(GLYPHS), capabilities: CAPS }
  };
  window.TOWS = Object.assign(window.TOWS || {}, api);
})();
