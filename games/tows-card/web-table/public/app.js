// SPDX-License-Identifier: MIT
// Browser client for the Channel 47 shared table. It renders the server's view and sends actions.
// It never checks legality: players move things, the log records what they did.
"use strict";
(() => {
  const $ = (sel, el = document) => el.querySelector(sel);
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const STAGES = ["Approach", "Undertaking", "Securing"];
  const STAGE_NAMES = ["Approach", "Undertaking", "Securing", "Done"];
  const PHASES = ["Dawn", "Day", "Dusk", "Night", "Aftermath"];
  // One label per piece, as printed: a program's own desk, or the desk that drives the faction, beside the faction code.
  const isFamiliar = (prog, dial) => !!prog?.familiar && dial >= prog.positions.findIndex((r) => r.pos === prog.familiar);
  const deskLine = (x) => x?.faction ? `Desk: ${(x.desk || DATA.factions[x.faction] || "")} · ${x.faction}` : "";
  // Phase keys follow the engine; the table shows the TOWS names.
  const PL = (p) => (p === "Aftermath" ? "Sign-Off" : p);
  const FAT = ["none", "fatigued"];
  const params = new URLSearchParams(location.search);
  const roomId = params.get("room");

  let DATA = null, ws = null, state = null, feed = [], me = { seat: null, name: "" };
  let selected = null; // pid
  let sideTab = "piece";
  let lastZone = "standby";
  let dragPid = null;
  let renderedFor = null; // the piece the side panel currently shows
  let retry = 0;
  let fresh = new Set(), freshSeat = null, lastSeq = null; // what the other player changed in their latest action
  let dockOpen = store0("tows:dock") !== "0";
  // The phase guide starts open on a free table and folded when rule checks run the steps (the panel says the same); a choice is remembered.
  let guidePref = store0("tows:guide");
  const guideIsOpen = () => (guidePref === null ? !G() : guidePref !== "0");
  function store0(k) { try { return localStorage.getItem(k); } catch { return null; } }

  const store = {
    get(k) { try { return localStorage.getItem(k); } catch { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch {} },
  };

  function toast(msg) {
    const t = $("#toast"); t.textContent = msg; t.classList.add("show");
    clearTimeout(toast.h); toast.h = setTimeout(() => t.classList.remove("show"), 3500);
  }
  function send(action) {
    if (!ws || ws.readyState !== 1) return toast("Not connected. Reconnecting…");
    ws.send(JSON.stringify({ type: "action", action }));
  }

  // ---------- names and text ----------
  const P = (pid) => state.pieces[pid];
  const zoneArr = (z) => (Array.isArray(state.zones[z]) ? state.zones[z] : []);
  const zoneCount = (z) => (Array.isArray(state.zones[z]) ? state.zones[z].length : state.zones[z]?.count || 0);
  function info(p) {
    if (!p || p.hidden) return null;
    if (p.kind === "card") return DATA.deckCards[p.ref];
    if (p.kind === "programme") return DATA.programmes[p.ref];
    if (p.kind === "friend") return DATA.friends.find((f) => f.id === p.ref);
    if (p.kind === "power") return DATA.powers[p.ref];
    if (p.kind === "specialist") return DATA.specialists[p.ref];
    if (p.kind === "holding" || p.kind === "helper") return DATA.holdings[p.ref];
    return null;
  }
  function nameOf(p) {
    if (!p) return "?";
    if (p.hidden) return p.kind === "card" ? `${cap(p.owner)} card` : `Hidden ${p.owner} ${p.hiddenKind === "card" ? "card" : "piece"}`;
    const i = info(p);
    if (p.kind === "helper") return `${i?.helper || "Helper"}${p.cap ? " · " + p.cap : ""}`;
    if (p.kind === "marker") return p.label || "Marker";
    return i?.name || p.ref;
  }
  const cap = (s) => (s ? s[0].toUpperCase() + s.slice(1) : "");
  // Design-system glyphs and capability chips (glyph + code + level; never colored by capability).
  const CAPS = { Wiring: "Wi", Privacy: "Pr", Voice: "Vo", Hands: "Ha", Memory: "Me", Signal: "Si" };
  const CAP_RE = /\b(Wiring|Privacy|Voice|Hands|Memory|Signal) (\d)\b/g;
  function icon(n, cls = "ic") {
    const i = DATA.icons?.[n];
    return i ? `<svg class="${cls}" viewBox="${i.viewBox}" fill="currentColor" fill-rule="${i.fillRule}" aria-hidden="true" focusable="false">${i.body}</svg>` : "";
  }
  const chip = (name, lvl) => `<span class="cap-chip" title="${name} ${lvl}">${icon(name.toLowerCase())}<span>${CAPS[name]}${lvl}</span></span>`;
  const richText = (s) => esc(s).replace(CAP_RE, (m, n, l) => chip(n, l)).replace(/(<\/span><\/span>)\s*\+\s*(?=<span class="cap-chip")/g, "$1");
  const reqChips = (req) => req.split(" + ").map((c) => { const m = c.match(/^(\w+) (\d)$/); return m && CAPS[m[1]] ? chip(m[1], m[2]) : esc(c); }).join("");
  const capChips = (s) => Object.entries(parseCaps(s)).map(([k, v]) => chip(k, v)).join("");
  function parseCaps(s) { const o = {}; for (const m of String(s || "").matchAll(CAP_RE)) o[m[1]] = (o[m[1]] || 0) + +m[2]; return o; }
  const PHASE_GUIDE = {
    Dawn: "Press Advance all to move each surviving program on and resolve its arrivals (not on the first Dawn). Refill the board to five from the first two programs in the listings and bring standby pieces back. Then press Dawn upkeep: it resets uses, Drives, Called Away and Steer, raises friends to 3 effort (fatigued friends gain none), clears Fatigue and gives each seat 3 Supplies, 1 card and 4 Day actions.",
    Day: "{first} acts first. Take turns, one action each. Two passes in a row end the Day. Effort spent now is gone tonight. Either seat can take 2 Supplies, draw, prepare a Night Plan face down, reclaim a Plan, play a Day Plan, deploy or Ask. The crew can Look In, Rest or Clear Out. The World can steer, introduce, Reroute, contain, recruit or seal.",
    Dusk: "Both seats discard down to seven. The crew may spend Notes, then either picks one program and moves 1 to 3 friends with effort into its visitors, with up to two tools or helpers, or declines and skips the Night. The World gets three responses.",
    Night: "The crew has six cues (count them on the crew bar). Each cue: Take the current stage, work an anchor, Look In or Withdraw. When every clause of route A or B is met, press Clear stage. Clearing Securing Secures the program: use Depart to record it.",
    Aftermath: "Depart Secured, Salvaged and aired programs and record their points (airings and Ratings pay 4 points at most, together). Bump any programs past five. Then move to the next cycle.",
  };
  const GUIDED_GUIDE = {
    Dawn: "Work down the steps in the panel below: advance the survivors (not on the first Dawn), let the World refill the board to five from the first two programs in the listings, resolve arrivals in creation order, place standby pieces if you want, then run upkeep. Upkeep resets uses, Drives, Called Away and Steer, raises friends to 3 effort (fatigued friends gain none), clears Fatigue and gives each seat 3 Supplies, 1 card and 4 Day actions.",
    Aftermath: "The panel below works out tonight's outcome, airings and Ratings (paid together up to 4), anything recorded during the Night, and any Bump past five. Run it to award the points together, check for a winner and start the next cycle.",
  };
  const GUIDE_BUTTON = { Dawn: ["advanceAll", "Advance all"] };
  function kindLabel(p) {
    if (p.hidden) return p.hiddenKind === "card" ? "card" : "hidden";
    const shown = (k) => (/^power$/i.test(k) ? "Fixture" : k); // engine name "power"; the printed word is Fixture
    if (p.kind === "card") return shown(info(p)?.type || "card");
    return shown(p.kind);
  }
  function pieceText(p) {
    const i = info(p);
    if (!i) return "";
    if (p.kind === "card") return i.text;
    if (p.kind === "friend") return i.caps;
    if (p.kind === "power") return `Intervention: ${i.intervention} · Drive: ${i.drive} · Anchor: ${i.anchor}`;
    if (p.kind === "specialist") return `${i.effect} · Pay ${i.pay}, move ${i.move} · Anchor: ${i.anchor}`;
    if (p.kind === "holding") return `Ask ${i.hire}: ${i.helper}${i.helperText ? " (" + i.helperText + ")" : ""}`;
    if (p.kind === "helper") return i.owner === "crew" ? i.helperText : `World helper: raises one existing stage clause by 1${i.helperText ? ". " + i.helperText : ""}`;
    return "";
  }
  function zoneLabel(z) {
    const m = /^p:([^:]+):(\w+)$/.exec(z);
    if (m) return `${nameOf(P(m[1]))} › ${m[2] === "power" ? "fixture" : m[2]}`;
    return ({
      standby: "Standby", queue: "Listings", finales: "Finales", resolved: "Resolved pile", board: "Live board", boxed: "Put away",
      "home:friends": "Crew home · friends", "home:tools": "Crew home · tools", "home:helpers": "Crew home · waiting helpers", "home:holdings": "Crew home · holdings",
      "hand:crew": "Crew hand", "hand:world": "World hand", "deck:crew": "Crew deck", "deck:world": "World deck",
      "discard:crew": "Crew discards", "discard:world": "World discards", "table:crew": "Crew play area", "table:world": "World play area",
      "unbound:crew": "Crew unbound Plans", "unbound:world": "World unbound Plans",
    })[z] || z;
  }

  // ---------- lobby ----------
  async function lobby() {
    const app = $("#app");
    if (!roomId) {
      app.innerHTML = `<div class="lobby"><div class="ident">CHANNEL 47 · AFTER MIDNIGHT</div><h1>The One Who Stayed</h1>
        <p>A shared online table for two players in different places. Your opponent sees every move live, hidden cards stay hidden, and every move is logged for the playtest. The table checks the rules and says why when it refuses a move; you can always do it anyway, and the log marks it.</p>
        <button class="primary" id="mk">Open a new table</button></div>`;
      $("#mk").onclick = async () => { const r = await fetch("/api/new-room").then((x) => x.json()); location.search = `?room=${r.room}`; };
      return;
    }
    let seat = store.get(`tows:${roomId}:seat`) || "";
    const name = store.get("tows:name") || "";
    const link = `${location.origin}/?room=${roomId}`;
    app.innerHTML = `<div class="lobby"><div class="ident">CHANNEL 47 · TABLE ${esc(roomId)}</div><h1>Take a seat</h1>
      <p>Send this link to the other player:</p>
      <div class="linkbox"><input readonly value="${esc(link)}" id="lnk"><button id="cp">Copy</button></div>
      <label for="nm">Your name</label><input id="nm" value="${esc(name)}" maxlength="30" autocomplete="nickname">
      <div class="seat-pick" role="group" aria-label="Seat">
        <button data-s="crew" class="${seat === "crew" ? "crew" : ""}" aria-pressed="${seat === "crew"}">Crew<br><span class="faint">six old friends</span></button>
        <button data-s="world" class="${seat === "world" ? "world-btn" : ""}" aria-pressed="${seat === "world"}">World<br><span class="faint">Channel 47</span></button>
        <button data-s="spectator" aria-pressed="${seat === "spectator"}">Watch<br><span class="faint">no hand</span></button>
      </div>
      <button class="primary" id="go">Sit down</button></div>`;
    $("#cp").onclick = () => { navigator.clipboard?.writeText(link); toast("Link copied"); };
    app.querySelectorAll(".seat-pick button").forEach((b) => (b.onclick = () => {
      seat = b.dataset.s;
      app.querySelectorAll(".seat-pick button").forEach((x) => { x.setAttribute("aria-pressed", x === b); x.className = x === b ? (seat === "crew" ? "crew" : seat === "world" ? "world-btn" : "") : ""; });
    }));
    $("#go").onclick = () => {
      const nm = $("#nm").value.trim();
      if (!nm) return toast("Add your name so the log knows who played.");
      if (!seat) return toast("Pick a seat.");
      store.set("tows:name", nm); store.set(`tows:${roomId}:seat`, seat);
      me = { seat, name: nm };
      connect();
    };
  }

  function connect() {
    const proto = location.protocol === "https:" ? "wss" : "ws";
    ws = new WebSocket(`${proto}://${location.host}/ws`);
    const sock = ws;
    sock.joined = false;
    ws.onopen = () => {
      retry = 0;
      ws.send(JSON.stringify({ type: "join", room: roomId, seat: me.seat, name: me.name, token: store.get(`tows:${roomId}:token:${me.seat}`) }));
    };
    ws.onmessage = (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.type === "joined") { sock.joined = true; me.seat = msg.seat; if (msg.token) store.set(`tows:${roomId}:token:${msg.seat}`, msg.token); }
      else if (msg.type === "state") { const prev = state; state = msg.state; feed = msg.feed; markFresh(prev); render(); }
      else if (msg.type === "rule") ruleDialog(msg.violations || [], msg.action || {});
      else if (msg.type === "error") {
        toast(msg.message);
        if (!sock.joined) { sock.onclose = null; sock.close(); state = null; selected = null; lobby(); } // seat refused: back to seat selection
      }
    };
    ws.onclose = () => {
      if (!state) return;
      const d = Math.min(10000, 500 * 2 ** retry++);
      toast(`Connection lost. Retrying in ${Math.round(d / 1000)}s…`);
      setTimeout(connect, d);
    };
  }

  // Mark the pieces the other player's latest action touched. The mark stays until the next action.
  function markFresh(prev) {
    const last = feed[feed.length - 1];
    if (!last || last.seq === lastSeq) return;
    const first = lastSeq === null;
    lastSeq = last.seq;
    fresh = new Set(); freshSeat = null;
    if (first || !prev?.pieces || last.seat === me.seat) return;
    freshSeat = last.seat;
    for (const [pid, p] of Object.entries(state.pieces)) {
      const o = prev.pieces[pid];
      if (!o || o.zone !== p.zone || o.faceUp !== p.faceUp || o.revealed !== p.revealed || o.host !== p.host || JSON.stringify(o.counters) !== JSON.stringify(p.counters) || JSON.stringify(o.seals) !== JSON.stringify(p.seals)) fresh.add(pid);
    }
  }
  const freshCls = (pid) => (fresh.has(pid) ? ` fresh fresh-${freshSeat}` : "");
  const freshTag = (pid) => (fresh.has(pid) ? `<span class="fresh-tag">${freshSeat === "world" ? "World" : freshSeat === "crew" ? "Crew" : "Table"} · just now</span>` : "");

  // ---------- rendering ----------
  function render() {
    if (!state) return;
    const pk = $("#peek"); if (pk) { pk.hidden = true; peekFor = null; }
    const feedEl = $(".side-body");
    const atBottom = !feedEl || feedEl.scrollHeight - feedEl.scrollTop - feedEl.clientHeight < 40;
    const scrollY = window.scrollY;
    // Keep anything typed or chosen in the side panel (note draft, departure form, move target) across live updates.
    const fields = [...document.querySelectorAll(".side [id]")].filter((el) => "value" in el).map((el) => ({ id: el.id, value: el.value, focus: document.activeElement === el, start: el.selectionStart, end: el.selectionEnd }));
    const fieldsFor = renderedFor;
    const app = $("#app");
    const opp = me.seat === "crew" ? "world" : "crew";
    const mine = me.seat === "crew" || me.seat === "world" ? me.seat : null;
    if (selected && !P(selected)) selected = null;
    app.innerHTML = `<div class="layout"><div class="main">${topbar()}${state.meta.ended ? endedBanner() : ""}
      ${state.meta.phase === "Setup" ? setupPanel() : `
      ${endingsSection()}
      ${G() ? guidedPanel() : tonightSection()}
      ${queueSection()}
      <section class="section"><h2>Live programs <span class="faint">${zoneArr("board").length} on the board · drop a listed program here to bring it in</span></h2>
        <div class="zone board" data-zone="board">${zoneArr("board").map(progCard).join("")}</div></section>
      <section class="section"><h2>Standby <span class="faint">World pieces waiting, abilities inactive</span></h2>${zoneHtml("standby", "")}</section>
      ${homeSection()}
      ${handsSection(mine, opp)}
      ${mine ? dockHtml(mine) : ""}`}
      </div><aside class="side">${sidePanel()}</aside></div>`;
    wire(app);
    for (const f of fields) {
      const el = document.getElementById(f.id);
      if (!el || (fieldsFor !== selected && !["note", "notetag"].includes(f.id))) continue;
      el.value = f.value;
      if (f.focus) { el.focus(); if (f.start != null && el.setSelectionRange) try { el.setSelectionRange(f.start, f.end); } catch {} }
    }
    renderedFor = selected;
    signalTurn();
    window.scrollTo(0, scrollY);
    const fb = $(".side-body");
    if (fb && sideTab === "log" && atBottom) fb.scrollTop = fb.scrollHeight;
  }

  function tracker(seat, key, label, ic) {
    const v = state.players[seat][key];
    const can = me.seat === "crew" || me.seat === "world";
    return `<span class="tracker ${key === "score" && v >= 10 ? "live" : ""}" title="${esc(label)}${key === "score" ? " (10 wins after a Night's award; otherwise the higher score after cycle 10)" : ""}">${ic ? icon(ic) : ""}${esc(label)} ${can ? `<button class="small" data-act="player" data-seat="${seat}" data-key="${key}" data-d="-1" aria-label="${esc(label)} down">−</button>` : ""}<b>${v}</b>${can ? `<button class="small" data-act="player" data-seat="${seat}" data-key="${key}" data-d="1" aria-label="${esc(label)} up">+</button>` : ""}</span>`;
  }
  function topbar() {
    const s = state.seats;
    const seatLine = (k) => `${icon(k, "ic seat-ic")}<span class="who">${k === "crew" ? "Crew" : "World"}</span> <span class="dot ${s[k]?.connected ? "on" : ""}" title="${s[k]?.connected ? "connected" : "not connected"}"></span> <span class="soft">${esc(s[k]?.name || "empty")}${me.seat === k ? " (you)" : ""}</span>`;
    const first = state.meta.cycle % 2 === 1 ? "World" : "Crew";
    const ph = state.meta.phase;
    const gb = GUIDE_BUTTON[ph];
    const guide = PHASE_GUIDE[ph] ? `<div class="guide ${guideIsOpen() ? "" : "closed"}"><button class="linkish" data-act="guide" aria-expanded="${guideIsOpen()}">${guideIsOpen() ? "Hide" : "What happens at " + PL(ph) + "?"}</button>${guideIsOpen() ? `<p><b>${PL(ph)}.</b> ${esc(((G() && GUIDED_GUIDE[ph]) || PHASE_GUIDE[ph]).replace("{first}", first === "World" ? "The World" : "The crew"))}${G() ? "" : ph === "Dawn" ? ` <button class="small" data-act="advanceAll">Advance all</button> <button class="small primary" data-act="dawn">Dawn upkeep</button>` : gb ? ` <button class="small primary" data-act="${gb[0]}">${gb[1]}</button>` : ""}</p><p class="faint">A summary of the RC1 Comprehensive Rulebook, which decides disputes.</p>` : ""}</div>` : "";
    return `<div class="topbar">
      <span class="title">CH 47 · ${esc(state.roomId)}</span>
      <span class="tracker">Cycle <button class="small" data-act="cycle" data-d="-1" aria-label="Cycle down">−</button><b>${state.meta.cycle}</b><button class="small" data-act="cycle" data-d="1" aria-label="Cycle up">+</button></span>
      <span class="phasestrip" role="group" aria-label="Phase">${PHASES.map((p) => `<button data-act="phase" data-phase="${p}" aria-pressed="${ph === p}" title="Set the phase to ${PL(p)}">${icon(p.toLowerCase())}<span>${PL(p)}</span></button>`).join("")}</span>
      ${seated() && !G() ? `<button class="small" data-act="nextPhase" title="${ph === "Aftermath" ? "Start cycle " + (state.meta.cycle + 1) + " at Dawn" : "Move to " + PL(PHASES[PHASES.indexOf(ph) + 1] || "Dawn")}">${ph === "Aftermath" ? `Next cycle (${state.meta.cycle + 1}) →` : `Next: ${PL(PHASES[PHASES.indexOf(ph) + 1] || "Dawn")} →`}</button>` : ""}
      ${seated() && whoActs().includes(me.seat) ? `<span class="your-move ${me.seat}" role="status">Your move</span>` : seated() && whoActs().length ? `<span class="soft">Waiting for ${whoActs().map((k) => k === "crew" ? "the crew" : "the World").join(" and ")}</span>` : ""}
      <span style="flex:1"></span>
      ${seated() && G() ? `<button class="small" data-act="chime" aria-pressed="${chimeOn()}" title="Play a short chime when the table is waiting on you">${chimeOn() ? "Chime on" : "Chime off"}</button>` : ""}
      ${seated() ? `<button class="small" data-act="undo" title="Reverse your own last change">Undo my last</button>
      <button class="small" data-act="spawn">Add piece</button>
      <details class="more"><summary>Bookkeeping</summary><div class="more-body">
        <button class="small" data-act="dawn" title="Reset uses, Drives, Steer and Called Away; raise effort (none if fatigued); clear Fatigue; +3 Supplies each; draw 1 each; 4 Day actions each">Dawn upkeep</button>
        <button class="small" data-act="advanceAll" title="Move every live program one position, with arrivals, in creation order">Advance all</button>
        <button class="small" data-act="rulesToggle">Rule checks: ${G() ? "on" : "off"}</button>
        <button class="small" data-act="end">End game</button></div></details>` : '<span class="faint">Watching</span>'}
    </div>
    ${guide}
    ${lastMove()}
    <div class="row seatrow">
      <div class="seatbox crew ${turnCls("crew")}">${seatLine("crew")}${turnTag("crew")}${pendingTag("crew")}${first === "Crew" ? '<span class="first-tag">ACTS FIRST</span>' : ""} ${tracker("crew", "score", "Score")} ${tracker("crew", "supplies", "Supplies", "supply")} ${tracker("crew", "dayActions", "Day actions")} ${tracker("crew", "cues", "Cues")}</div>
      <div class="seatbox world ${turnCls("world")}">${seatLine("world")}${turnTag("world")}${pendingTag("world")}${first === "World" ? '<span class="first-tag">ACTS FIRST</span>' : ""} ${tracker("world", "score", "Score")} ${tracker("world", "supplies", "Supplies", "supply")} ${tracker("world", "dayActions", "Day actions")} ${tracker("world", "responses", "Responses")} ${tracker("world", "steer", "Steer used")}</div>
    </div>`;
  }
  const seated = () => me.seat === "crew" || me.seat === "world";
  const turnCls = (k) => (state.rules?.day?.turn === k && state.meta.phase === "Day" ? "on-turn" : "");
  const turnTag = (k) => (turnCls(k) ? '<span class="first-tag on">ON TURN</span>' : "");
  const pendingTag = (k) => { const n = (state.rules?.pending?.[k] || []).reduce((t, x) => t + x.n, 0); return n ? `<span class="first-tag" title="${esc((state.rules.pending[k] || []).map((x) => x.why).join("; "))}">+${n} RECORDED</span>` : ""; };
  function lastMove() {
    const e = [...feed].reverse().find((x) => x.seat !== me.seat && (x.seat === "crew" || x.seat === "world"));
    if (!e) return "";
    return `<div class="lastmove ${e.seat}">${icon(e.seat)}<span><span class="faint">Last from ${e.seat === "world" ? "the World" : "the crew"}:</span> ${e.text.startsWith(e.player) ? "" : `<b>${esc(e.player)}</b> `}${esc(e.text)}</span><span class="faint when">${new Date(e.t).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}</span></div>`;
  }
  // Dusk and Night: the job the crew picked, the cues and responses left, and the stage they face.
  function tonightSection() {
    const ph = state.meta.phase;
    if (ph !== "Dusk" && ph !== "Night") return "";
    const targets = zoneArr("board").filter((pid) => zoneArr(`p:${pid}:visitors`).some((q) => P(q)?.kind === "friend"));
    const pips = (n, max, label) => `<span class="pips" title="${n} ${label} left">${Array.from({ length: Math.max(max, n) }, (_, k) => `<span class="pip ${k < n ? "on" : ""}"></span>`).join("")}</span>`;
    const crew = state.players.crew, world = state.players.world;
    const counters = `<div class="tonight-counters">
      <span><b>Cues</b> ${pips(crew.cues, 6, "cues")} <b class="mono">${crew.cues}</b>${me.seat === "crew" ? ` <button class="small" data-act="player" data-seat="crew" data-key="cues" data-d="-1" ${crew.cues ? "" : "disabled"}>Spend a cue</button>` : ""}</span>
      <span><b>World responses</b> ${pips(world.responses, 3, "responses")} <b class="mono">${world.responses}</b>${me.seat === "world" ? ` <button class="small" data-act="player" data-seat="world" data-key="responses" data-d="-1" ${world.responses ? "" : "disabled"}>Spend a response</button>` : ""}</span></div>`;
    if (!targets.length) {
      return `<section class="section tonight"><h2>${icon(ph.toLowerCase())} Tonight <span class="faint">no job chosen yet</span></h2>
        <p class="soft">${ph === "Dusk" ? "The crew picks one program and moves 1 to 3 friends with effort into its visitors (drag them, or click a friend and then the visitors zone). Or the crew declines, and the Night is skipped." : "No friends are visiting a program. If the crew declined, move on to Sign-Off."}</p>${ph === "Night" ? counters : ""}</section>`;
    }
    return `<section class="section tonight"><h2>${icon(ph.toLowerCase())} Tonight ${targets.length > 1 ? '<span class="live-word">friends are at more than one program</span>' : ""}</h2>${ph === "Night" ? counters : ""}
      ${targets.map((pid) => { const p = P(pid), d = DATA.programmes[p.ref], c = p.counters, row = d.positions[c.dial];
        const st = STAGES[c.stage];
        return `<div class="tonight-job${freshCls(pid)}"><div class="tj-head"><h3>${esc(d.name)}</h3>${dialTrack(d, c.dial)}<span class="soft">${d.id} · Secure <b>${d.securePoints}</b> · World <b>${d.worldPoints}</b></span></div>
          ${st ? `<div class="tj-stage"><span class="tj-label">Now facing <b>${st}</b>${row.tight ? ` <span class="live-word">${icon("tight")}TIGHT</span>` : ""}</span><div class="tj-routes">${routeHtml(p, d, row, st)}</div></div>` : `<div class="tj-stage"><b>All three stages cleared.</b> ${c.salvaging ? "With a concession, this Salvages: no crew points." : "This Secures the program."}</div>`}
          ${partyHtml(pid)}
          <div class="ctl">${st ? `<button class="small primary" data-act="stage" data-pid="${pid}" data-d="1">Clear ${st}</button> <button class="small" data-act="set" data-pid="${pid}" data-key="salvaging" data-v="${c.salvaging ? 0 : 1}" aria-pressed="${!!c.salvaging}">${c.salvaging ? "Salvaging (a gap was conceded)" : "Mark a concession (Salvaging)"}</button>` : `<button class="small primary" data-act="departNow" data-pid="${pid}">Depart as ${c.salvaging ? "Salvaged" : `Secured (+${suggestPoints(p, "Secured").crew} crew)`}</button>`} <button class="small" data-act="select" data-pid="${pid}">Full panel…</button></div></div>`; }).join("")}</section>`;
  }
  function dockHtml(seat) {
    const n = zoneArr(`hand:${seat}`).length;
    return `<div class="dock ${dockOpen ? "" : "closed"}"><div class="dock-head"><button class="linkish" data-act="dock" aria-expanded="${dockOpen}">${dockOpen ? "▾" : "▸"} Your hand · ${n} card${n === 1 ? "" : "s"}${n > 7 ? " · over 7 at Dusk" : ""}</button><span class="faint">Only you see these. Drag one onto a zone, or click it and then click a zone.</span></div>${dockOpen ? zoneHtml(`hand:${seat}`, "hand-zone", "") : ""}</div>`;
  }
  function endedBanner() {
    const e = state.meta.ended;
    const token = me.seat ? store.get(`tows:${roomId}:token:${me.seat}`) : "";
    const done = state.surveyDone?.includes(me.seat);
    return `<div class="ended-banner">Game over: ${e.winner === "draw" ? "a draw" : e.winner ? cap(e.winner) + " wins" : "no result"} · Crew ${e.scores.crew} – World ${e.scores.world} · cycle ${e.cycle}
      ${me.seat === "crew" || me.seat === "world" ? `<a href="/api/log/${esc(roomId)}?token=${esc(token)}" style="color:inherit">Download the full game log</a>
      ${done ? "<span>Thanks for the survey</span>" : `<button class="small" data-act="survey">Two-minute survey</button>`}` : ""}
      <button class="small primary" data-act="yearsLater">After the final score · Years later</button>
      <button class="small" data-act="reopen">Reopen</button><button class="small" data-act="newgame">New game</button></div>`;
  }
  function setupPanel() {
    return `<section class="section" style="max-width:640px"><h2>Set up a game</h2>
      <p class="soft">This deals the opening board from the playtest rules: five shuffled minor programs at I, II, III, I, II with their arrivals; 13 more in the listings and 12 put away; The Archivist at the second program; H14 Loading-Door Roster and all six friends at the crew's home; 5 Supplies each, five cards each. The World then adds its three free specialists with <b>Add piece</b>.</p>
      <label><input type="checkbox" id="rules" checked> Rule checks: the table runs each phase step by step and refuses moves that break a rule (you can force one; it is logged)</label><br>
      <label><input type="checkbox" id="faceup"> Playtest variant: face-up station personnel</label><br>
      <label><input type="checkbox" id="bumpfinale"> Playtest variant: the World bumping a Familiar-marked program also books a finale</label><br>
      <label><input type="checkbox" id="prelude" checked> Open with the prelude, <i>Before the Schedule</i>: three small mysteries, two friends, one or two Nights, no points (needs rule checks; players who know the game can skip it)</label>
      <p><button class="primary" data-act="setup">Deal the opening board</button></p>
      <p class="faint">Both players should be seated first. Either player can deal.</p></section>`;
  }
  function queueSection() {
    const q = zoneArr("queue");
    return `<section class="section"><h2>Listings <span class="faint">${q.length} public · ${zoneCount("boxed")} put away · ${zoneCount("resolved")} resolved</span></h2>
      <div class="zone queue" data-zone="queue">${q.map((pid, i) => { const p = P(pid); const d = DATA.programmes[p.ref]; return `<div class="qcard ${selected === pid ? "selected" : ""}${freshCls(pid)}" data-pid="${pid}" draggable="true" title="${esc(d.story)}"><span class="pos">#${i + 1}${i < 2 ? " · NEXT" : ""} · ${d.size.toUpperCase()} · ${d.id}</span><span class="n">${esc(d.name)}</span><span class="faint">Secure ${d.securePoints} · Airs ${d.worldPoints} · final ${d.final}</span></div>`; }).join("")}</div>
      ${finaleStrip()}
      <details style="margin-top:4px"><summary class="faint">Resolved pile</summary>${zoneHtml("resolved", "")}</details></section>`;
  }
  function finaleStrip() {
    const f = state.meta.finale, fz = zoneArr("finales");
    if (!f) return "";
    const status = f.entered ? `The finale entered at Dawn ${f.entered}.`
      : f.booked ? `Booked. It takes the first empty place from Dawn 3, and enters at Dawn 5 regardless.`
      : f.due ? "A finale is due: the World books one now."
      : "The first time the crew Secures or Salvages a program with a Familiar mark, the World books one of these. One enters at Dawn 5 regardless.";
    return `<h2 style="margin-top:8px">Finales <span class="faint">${esc(status)}</span></h2>
      <div class="zone queue" data-zone="finales">${fz.map((pid) => { const p = P(pid); const d = DATA.programmes[p.ref]; return `<div class="qcard ${selected === pid ? "selected" : ""}${freshCls(pid)}" data-pid="${pid}" title="${esc(d.story)}"><span class="pos">FINALE · ${d.id}</span><span class="n">${esc(d.name)}</span><span class="faint">Secure ${d.securePoints} · World ${d.worldPoints} · final ${d.final}</span></div>`; }).join("")}</div>`;
  }
  function routeHtml(p, prog, row, stage) {
    const seal = p.seals?.[stage];
    return row.stages[stage].map((r) => {
      const closed = seal ? seal === r.route : row.tight && r.closedWhenTight;
      const forcedOpen = row.tight && r.closedWhenTight && seal && seal !== r.route;
      const marks = `${r.hard ? `<span class="mark" title="Hard route: stays open when the panel is tight">${icon("hard")}</span>` : ""}${r.closedWhenTight ? `<span class="mark" title="Closes while the panel is tight, unless a seal keeps it open">${icon("tight")}</span>` : ""}`;
      return `<span class="route ${closed ? "closed" : ""}"><span class="rl">${r.route}${marks}</span><span class="clauses">${reqChips(r.req)}</span>${prog.routeNames?.[stage]?.[r.route] ? `<span class="rname">${esc(prog.routeNames[stage][r.route])}</span>` : ""}${seal === r.route ? ` <span class="stamp-word">${icon("seal")}SEALED</span>` : closed ? ' <span class="state-word">closed</span>' : ""}${forcedOpen ? ' <span class="state-word">open: other sealed</span>' : ""}</span>`;
    }).join("");
  }
  function dialTrack(prog, cur) {
    return `<span class="dialtrack" title="${prog.size === "Prelude" ? `Prelude opener: row ${prog.positions[cur].pos} (I on the first prelude Night, II on the second); never tight` : `Dial: ${prog.positions[cur].pos} of ${prog.final}${prog.hold ? ", Ratings at " + prog.hold : ""}, tight from ${prog.tightFrom}`}">${prog.positions.map((r, k) => `<span class="dcell d${k}${k === cur ? " cur" : ""}${r.tight ? " tight" : ""}${r.pos === prog.hold ? " hold" : ""}">${r.pos}</span>`).join("")}</span>`;
  }
  function partyHtml(pid) {
    const ps = zoneArr(`p:${pid}:visitors`).map(P).filter((q) => q && !q.hidden && q.owner === "crew");
    if (!ps.length) return "";
    const tot = {}, ors = [];
    let effort = 0;
    for (const q of ps) {
      const i = info(q);
      if (q.kind === "friend") effort += q.counters?.effort || 0;
      const src = q.kind === "friend" ? i?.caps : q.kind === "helper" ? q.cap || i?.helperText : q.kind === "card" && i?.type === "Tool" ? (i.text.match(/^Tool\.\s*([^.]*)/) || [])[1] : "";
      if (!src) continue;
      if (/ or /.test(src)) { ors.push(src); continue; }
      for (const [k, v] of Object.entries(parseCaps(src))) tot[k] = (tot[k] || 0) + v;
    }
    const chips = Object.keys(CAPS).filter((k) => tot[k]).map((k) => chip(k, tot[k])).join("");
    return `<div class="party" title="Everything the party brings, added up. Before effort, the one leader and one assistant, and the single external source: a reading aid, not a ruling."><span class="faint">Party brings</span> ${chips || '<span class="faint">nothing listed</span>'}${ors.map((o) => ` <span class="faint">+ one of</span> ${richText(o)}`).join("")} <span class="faint">· ${effort} effort</span></div>`;
  }
  function progCard(pid) {
    const p = P(pid), prog = DATA.programmes[p.ref], c = p.counters;
    const row = prog.positions[c.dial];
    const slot = (name, cls, capN) => zoneHtml(`p:${pid}:${name}`, cls, name, capN);
    return `<div class="prog ${selected === pid ? "selected" : ""}${freshCls(pid)}">
      <div class="prog-head piece-handle" data-pid="${pid}" draggable="true" title="Drag to move this program, or click for its full panel"><h3>${esc(prog.name)}</h3>${dialTrack(prog, c.dial)}</div>
      ${freshTag(pid)}
      ${prog.size === "Prelude" ? `<div class="prog-meta"><span class="mono">${prog.id} · OPENER · ${esc(deskLine(prog))}</span><span>No points</span>${c.salvaging ? `<span class="live-word">SALVAGING</span>` : ""}</div><p class="panel-effect">${esc(prog.story)}</p><p class="faint" style="font-size:12px"><b>Head start if Secured:</b> ${esc(prog.prelude.headStart)}</p>` : `<div class="prog-meta"><span class="mono">${prog.id} · ${prog.size.toUpperCase()}</span><span>${esc(deskLine(prog))}</span><span>Secure <b>${prog.securePoints}</b></span><span title="Point tokens on the program: the World scores what is left on it when it airs">Airs <b>${Math.max(0, prog.worldPoints - (c.holdPaid ? 1 : 0))}</b>${c.holdPaid ? ` of ${prog.worldPoints}` : ""}</span><span>Ratings ${prog.hold ? "at " + prog.hold : "none"}${c.holdPaid ? " (paid)" : ""}</span><span title="Creation order: arrivals and Drives resolve oldest first">#${c.creation ?? "?"}</span>${row.tight ? `<span class="live-word">${icon("tight")}TIGHT</span>` : ""}${isFamiliar(prog, c.dial) ? `<span class="live-word" title="At and after ${prog.familiar} this program is Familiar: cards that say “At a Familiar program” apply here">FAMILIAR</span>` : ""}${c.salvaging ? '<span class="live-word">SALVAGING</span>' : ""}</div>`}
      <div class="stages">${STAGES.map((st, i) => `<div class="stage ${c.stage === i ? "current" : c.stage > i ? "cleared" : ""}"><div class="sn"><span>${st}</span>${c.stage > i ? `<span>${icon("used")}cleared</span>` : c.stage === i ? "<span><b>now</b></span>" : ""}</div>${c.stage > i ? "" : routeHtml(p, prog, row, st)}</div>`).join("")}</div>
      ${c.stage >= 3 ? `<div class="prog-status"><b>Securing cleared.</b> ${state.rules ? "It departs at Sign-Off." : `<button class="small primary" data-act="departNow" data-pid="${pid}">Depart as ${c.salvaging ? "Salvaged" : "Secured"}</button>`}</div>` : row.final ? `<div class="prog-status"><span class="live-word">FINAL POSITION</span> It airs at Sign-Off unless the crew finishes it tonight.</div>` : ""}
      ${row.effect ? `<div class="panel-effect">${richText(row.effect)}</div>` : ""}
      <div class="prog-markers">${c.notes ? `<span class="badge">${icon("notes")}Notes ${c.notes}</span>` : ""}
        <button class="small" data-act="dial" data-pid="${pid}" data-d="-1" aria-label="Dial back" title="Dial back one position">◀</button><button class="small" data-act="dial" data-pid="${pid}" data-d="1" aria-label="Dial forward with arrivals" title="Dial forward one position and resolve its arrivals">▶</button>
        <button class="small" data-act="stage" data-pid="${pid}" data-d="1">Clear stage</button>
        <button class="small" data-act="select" data-pid="${pid}">Panel and depart…</button></div>
      <div class="slots">${slot("power", "", 1)}${slot("holding", "", 1)}<div class="wide">${slot("support", "", 4)}</div>${slot("attach", "")}${slot("plans", "")}<div class="wide">${slot("visitors", "")}${partyHtml(pid)}</div></div>
    </div>`;
  }
  function zoneHtml(z, cls, label, capN) {
    const arr = zoneArr(z);
    const lab = label ? `<div class="zone-label"><span>${esc(label === "power" ? "fixture" : label)}</span>${capN ? `<span class="cap ${arr.length > capN ? "over" : ""}">${arr.length}/${capN}</span>` : ""}</div>` : "";
    const hint = !arr.length && state.meta.phase === "Dusk" && /:visitors$/.test(z) ? '<span class="zone-hint">Dusk: 1 to 3 friends go here for tonight</span>' : "";
    return `<div class="zone ${cls}${arr.length || hint ? "" : " empty"}" data-zone="${esc(z)}">${lab}${arr.map(pieceHtml).join("") || hint || (label ? "" : '<span class="faint" style="font-size:11px;padding:4px">empty</span>')}</div>`;
  }
  function pieceHtml(pid) {
    const p = P(pid);
    if (!p) return "";
    if (p.kind === "programme") {
      const d = DATA.programmes[p.ref];
      const oc = { Secured: "stamp crew", Concluded: "stamp world", Salvaged: "stamp salvaged" }[p.outcome] || "badge";
      return `<div class="piece ${selected === pid ? "selected" : ""}${freshCls(pid)}" data-pid="${pid}" draggable="true"><span class="k">${d.id}</span>${esc(d.name)}${p.outcome ? ` <span class="${oc}">${esc((p.outcome === "Concluded" ? "Aired" : p.outcome).toUpperCase())}${p.departedCycle ? " · C" + p.departedCycle : ""}</span>` : ""}</div>`;
    }
    const c = p.counters || {};
    const badges = [];
    if (c.strain) badges.push(`<span class="badge ${c.strain >= 3 ? "tally" : ""}">Strain ${c.strain}${c.strain >= 3 ? " BROKEN" : ""}</span>`);
    if (c.used) badges.push(`<span class="badge used">${icon("used")}used</span>`);
    if (c.drive) badges.push('<span class="badge">Drive fired</span>');
    if (p.kind === "friend") badges.push(`<span class="badge effort" title="${c.effort || 0} effort">${(c.effort || 0) <= 4 ? icon("effort").repeat(c.effort || 0) || "0" : c.effort} effort</span>`);
    if (c.fatigue) badges.push(`<span class="badge tally">${icon("fatigue")}Fatigue</span>`);
    if (c.stun) badges.push(`<span class="badge">${icon("stun")}Called Away</span>`);
    if (c.marker != null) badges.push(`<span class="badge">#${c.marker}</span>`);
    if (p.kind === "marker") badges.push(`<span class="badge">${c.value || 0}</span>`);
    if (p.temp) badges.push('<span class="badge">temp</span>');
    const cls = ["piece", p.owner || "", p.kind, p.hidden ? "hidden" : "", !p.hidden && !p.faceUp ? "facedown" : "", p.revealed ? "revealed" : "", selected === pid ? "selected" : "", c.used ? "used-state" : ""].join(" ") + freshCls(pid);
    const txt = !p.hidden && p.kind === "card" && p.zone.startsWith("hand:") ? `<span class="txt">${richText(info(p)?.text)}</span>` : "";
    const caps = p.kind === "friend" ? `<span class="caps">${capChips(info(p)?.caps)}</span>` : p.kind === "helper" && !p.hidden && info(p)?.owner === "crew" ? `<span class="caps">${capChips(p.cap || info(p)?.helperText) || esc(p.cap || info(p)?.helperText)}</span>` : "";
    const plain = p.hidden ? "" : pieceText(p);
    const costTag = !p.hidden && p.kind === "card" ? `<span class="k">${p.ref} · ${info(p)?.cost}S</span>` : `<span class="k">${p.hidden ? "?" : p.ref || ""}</span>`;
    return `<div class="${cls}" data-pid="${pid}" draggable="true" title="${esc(nameOf(p))}${!p.hidden && !p.faceUp ? " (face down: only you see this)" : ""}${plain && !txt ? "\n" + esc(plain) : ""}">${costTag}${esc(nameOf(p))}${(p.hidden || !p.faceUp) && !/^(hand|unbound|deck):/.test(p.zone) ? ' <span class="state-word">face down</span>' : ""}${p.revealed ? ' <span class="state-word">known</span>' : ""}${caps}<span class="badges">${badges.join("")}</span>${txt}${freshTag(pid)}</div>`;
  }
  function homeSection() {
    return `<section class="section"><h2>Crew home</h2><div class="row">
      <div class="grow friends-col">${zoneHtml("home:friends", "", "Friends")}</div>
      <div class="grow">${zoneHtml("home:tools", "", "Tools")}</div>
      <div class="grow">${zoneHtml("home:helpers", "", "Waiting helpers", 3)}</div>
      <div class="grow">${zoneHtml("home:holdings", "", "Holdings", 4)}</div></div></section>`;
  }
  function pileBox(seat) {
    const isMe = me.seat === seat;
    return `<div class="grow" style="flex:0 1 220px"><div class="zone" data-zone="deck:${seat}"><div class="zone-label"><span>${cap(seat)} deck</span><span class="cap">${zoneCount(`deck:${seat}`)}</span></div>
        ${isMe ? `<button class="small" data-act="draw" data-seat="${seat}">Draw 1</button><button class="small" data-act="shuffle" data-zone="deck:${seat}">Shuffle</button>` : ""}</div></div>
      <div class="grow">${zoneHtml(`discard:${seat}`, "", `${cap(seat)} discards (public)`)}</div>`;
  }
  function handsSection(mine, opp) {
    const handOf = (seat) => {
      const n = zoneArr(`hand:${seat}`).length;
      if (seat === mine) return "";
      return `<div class="grow">${zoneHtml(`hand:${seat}`, "", `${seat === "crew" ? "Crew" : "World"} hand · ${n} card${n === 1 ? "" : "s"}, face down to you${n > 7 ? " · over 7 at Dusk" : ""}`)}</div>`;
    };
    const order = mine ? [mine, opp] : ["crew", "world"];
    return order.map((seat) => `<section class="section"><h2>${icon(seat)} ${seat === "crew" ? "Crew" : "World"}${seat === mine ? " (you)" : ""}</h2>
      ${seat === mine ? "" : `<div class="row">${handOf(seat)}</div>`}
      <div class="row" style="margin-top:4px"><div class="grow">${zoneHtml(`table:${seat}`, "", "Play area (cards being played, face up)")}</div><div class="grow">${zoneHtml(`unbound:${seat}`, "", "Unbound Plans (private)")}</div>${pileBox(seat)}</div></section>`).join("");
  }

  // ---------- side panel ----------
  function sidePanel() {
    const tabs = [["piece", "Selected"], ["log", "Log & notes"], ["help", "How to"]];
    let body = "";
    if (sideTab === "piece") body = detailHtml();
    else if (sideTab === "log") body = feedHtml();
    else body = helpHtml();
    return `<div class="side-tabs" role="tablist">${tabs.map(([k, l]) => `<button role="tab" data-tab="${k}" aria-pressed="${sideTab === k}">${l}</button>`).join("")}</div>
      <div class="side-body">${body}</div>
      <div class="notebox"><textarea id="note" placeholder="Say what a move looked like, ask a rules question, or flag something confusing. It goes in the log." maxlength="1000"></textarea>
      <div class="r"><select id="notetag" aria-label="Note type"><option value="">Table talk</option><option value="rules-question">Rules question</option><option value="confusing">Confusing</option><option value="fun">Fun moment</option><option value="bug">Table bug</option></select><button class="primary" data-act="note">Add to log</button></div></div>`;
  }
  let feedFilter = "all";
  function feedHtml() {
    const shown = feed.filter((e) => feedFilter === "all" || (feedFilter === "notes" ? e.action === "note" : e.seat !== me.seat));
    const f = (k, l) => `<button class="small" data-act="feedfilter" data-v="${k}" aria-pressed="${feedFilter === k}">${l}</button>`;
    return `<div class="feed-filter" role="group" aria-label="Show">${f("all", "Everything")}${f("notes", "Notes only")}${seated() ? f("others", "Other player") : ""}</div><div class="feed">${shown.map((e) => `<div class="ev ${e.seat} ${e.action === "note" ? "note" : ""}"><span class="when">${new Date(e.t).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })} · c${e.cycle} ${e.phase}</span> <b>${esc(e.player)}</b> ${esc(e.text)}</div>`).join("") || '<p class="faint">Nothing to show yet.</p>'}</div>`;
  }
  function helpHtml() {
    return `<div class="help"><h4>Moving things</h4><ul><li>Drag any card, program or token onto a zone.</li><li>Or click a piece to select it, then click any outlined zone to send it there (works on phones and tablets).</li><li>Your hand stays docked at the bottom of the screen. Fold it away with its header.</li><li>Hover over any piece or listed program to read the whole card without selecting it.</li><li><b>Next</b> beside the phase strip moves to the next phase, and from Sign-Off to the next cycle's Dawn.</li><li>At Dusk and Night the <b>Tonight</b> panel shows the job the crew picked, the cues and World responses left, the stage being faced and a Depart button once Securing is cleared. The suggested points come from the panel; check them against the Sign-Off cap.</li><li>Pieces the other player just changed carry a “just now” tag until the next move. The line under the top bar repeats their last action.</li><li>Selected pieces show their full text and controls in the Selected tab.</li></ul>
      <h4>Rule checks</h4><ul><li>With rule checks on, the panel under the top bar runs each phase step by step: Dawn steps, Day actions with their costs, Dusk discards and the commitment, each Night attempt (declare, World intervention, Reply, allocation, check) and the Sign-Off scoring.</li><li>The table refuses a move that breaks a rule and says why. If a card or ruling allows it, choose <b>Do it anyway</b>: the move goes through and the log marks it as an override.</li><li>Card effects written as text are entered by the players: the World says what an intervention adds, raises, talks over or prevents, and the crew says what a Reply does.</li><li>Turn rule checks off in Bookkeeping to get a free table.</li></ul>
      <h4>Hidden information</h4><ul><li>Your hand and your face-down pieces are visible only to you. Drop a hand card on a program's Plans zone to prepare it face down.</li><li>“Reveal” shows a face-down piece's identity to both players while it stays face down (Notes, Look In).</li><li>Decks are hidden; discards are public.</li></ul>
      <h4>Reading a program</h4><ul><li>The strip of numerals is the dial. The outlined cell is where it is now; a heavy top edge means tight; the underlined cell is the Ratings mark.</li><li>Each stage offers route A or B. Chips side by side are all required: ${chip("Wiring", 2)}${chip("Privacy", 1)} means Wiring 2 and Privacy 1.</li><li>${icon("hard")} marks the hard route, which stays open when tight. ${icon("tight")} marks the route that closes while tight.</li><li>“Party brings” adds up everything in the visitors zone. It ignores effort and the leader, assistant and external-source limits, so treat it as a reading aid.</li></ul>
      <h4>Helpers, not rules</h4><ul><li>Dawn upkeep, Advance all and the dial ▶ button do the bookkeeping the rules describe. They never stop you from doing anything else, and Undo reverses your last change.</li><li>Room limits are shown (for example 3/4) but not enforced.</li><li>Use Depart on a program when it is Secured, Salvaged, aired or bumped. This records the outcome for the playtest.</li></ul>
      <h4>Playtest log</h4><ul><li>Everything you do is logged with time, cycle and phase. Notes you add are the most useful part. Flag rules questions and confusing moments as they happen.</li><li>When you finish, press End game, record the result, and fill in the two-minute survey.</li></ul>
      <p class="faint">Card text: the RC1 playtest sources in ml_card_game (the same cards the Comprehensive Rulebook prints). The One Who Stayed theme text is CC BY 4.0, produced with AI assistance.</p></div>`;
  }
  function moveOptions(p) {
    const zones = ["board", "queue", "standby", "resolved", "home:friends", "home:tools", "home:helpers", "home:holdings"];
    for (const pid of zoneArr("board")) for (const s of ["power", "holding", "support", "attach", "plans", "visitors"]) zones.push(`p:${pid}:${s}`);
    for (const seat of ["crew", "world"]) zones.push(`hand:${seat}`, `table:${seat}`, `discard:${seat}`, `unbound:${seat}`, `deck:${seat}`);
    return zones.filter((z) => z !== p.zone && (p.kind === "programme" ? ["board", "queue", "resolved"].includes(z) : z !== "board" && z !== "queue")).map((z) => `<option value="${esc(z)}">${esc(zoneLabel(z))}</option>`).join("") + (p.kind === "card" ? `<option value="decktop:${p.owner}">Top of ${p.owner} deck</option>` : "");
  }
  function ctr(pid, key, label, val) {
    return `<div class="ctl"><span class="lab">${label}</span><button class="small" data-act="ctr" data-pid="${pid}" data-key="${key}" data-d="-1" aria-label="${label} down">−</button><b class="mono">${val}</b><button class="small" data-act="ctr" data-pid="${pid}" data-key="${key}" data-d="1" aria-label="${label} up">+</button></div>`;
  }
  function detailHtml() {
    const p = selected && P(selected);
    if (!p) return `<p class="soft">Click any card, program or token to see its full text and controls here.</p>${selected === null && state.meta.phase !== "Setup" ? spawnHint() : ""}`;
    const i = info(p), c = p.counters || {};
    let h = `<div class="detail"><h3>${esc(nameOf(p))}</h3><div class="sub">${esc(kindLabel(p))}${p.owner ? " · " + cap(p.owner) : ""}${p.ref && !p.hidden ? " · " + p.ref : ""} · in ${esc(zoneLabel(p.zone))}${!p.hidden && !p.faceUp ? " · face down" : ""}${p.revealed ? " · identity known to both" : ""}</div>`;
    if (p.hidden) h += `<p class="soft">You can't see this piece's identity.</p>`;
    if (p.kind === "card" && i) h += `<div class="sub">Cost ${i.cost} Supplies · ${i.count} in deck</div><div class="text">${richText(i.text)}</div>${i.fiction ? `<div class="fiction">${esc(i.fiction)}</div>` : ""}`;
    else if (p.kind === "programme") h += programmeDetail(p);
    else if (i) {
      h += `<div class="text">${richText(pieceText(p))}</div>`;
      if (i.faction) h += `<div class="sub">${esc(deskLine(i))}</div>`;
      if (p.kind === "friend") h += `<div class="fiction">${esc(i.text)}</div>`;
    }
    if (p.kind !== "programme") {
      if (p.kind === "friend") h += ctr(p.pid, "effort", "Effort", c.effort || 0) + `<div class="ctl"><span class="lab">Fatigue</span>${FAT.map((f, k) => `<button class="small" data-act="set" data-pid="${p.pid}" data-key="fatigue" data-v="${k}" aria-pressed="${(c.fatigue || 0) === k}">${f}</button>`).join("")}</div>` + toggle(p, "stun", "Called Away");
      if (p.kind === "power" || (p.kind === "card" && i?.type === "Power") || (p.hidden && p.hiddenKind === "power")) h += ctr(p.pid, "strain", "Strain", c.strain || 0) + toggle(p, "drive", "Drive fired");
      if (p.kind !== "friend" && p.kind !== "marker") h += toggle(p, "used", "Used");
      if (p.kind === "helper" || (p.kind === "card" && i?.type === "Tool")) h += toggle(p, "stun", "Called Away");
      if (p.kind === "marker") h += ctr(p.pid, "value", "Value", c.value || 0);
      if (p.kind === "card" && /:plans$/.test(p.zone)) h += ctr(p.pid, "marker", "Marker #", c.marker ?? 0);
      if (p.kind === "card" && /:attach$/.test(p.zone) && !/program(me)? attachment/i.test(i?.text || "")) {
        const prog = p.zone.split(":")[1];
        const figs = ["power", "support"].flatMap((sl) => zoneArr(`p:${prog}:${sl}`)).map(P).filter((q) => q && q.kind !== "helper");
        h += `<div class="ctl"><span class="lab">Attached to</span><select data-act="host" data-pid="${p.pid}" aria-label="Attached to"><option value="">(not set)</option>${figs.map((q) => `<option value="${q.pid}" ${p.host === q.pid ? "selected" : ""}>${esc(nameOf(q))}</option>`).join("")}</select></div>`;
      }
      h += `<div class="ctl">${p.hidden ? "" : `<button class="small" data-act="flip" data-pid="${p.pid}">Turn face ${p.faceUp ? "down" : "up"}</button>`}${!p.faceUp && !p.hidden ? `<button class="small" data-act="reveal" data-pid="${p.pid}">${p.revealed ? "Hide identity again" : "Reveal identity (stays face down)"}</button>` : ""}${p.kind !== "card" && p.kind !== "friend" ? `<button class="small" data-act="remove" data-pid="${p.pid}">Remove token</button>` : ""}</div>`;
      if (p.kind === "card") h += `<div class="ctl"><button class="small" data-act="quick" data-pid="${p.pid}" data-to="discard:${p.owner}">Discard</button><button class="small" data-act="quick" data-pid="${p.pid}" data-to="table:${p.owner}">Play face up</button><button class="small" data-act="quick" data-pid="${p.pid}" data-to="hand:${p.owner}">To hand</button></div>`;
    }
    h += `<div class="ctl"><span class="lab">Move to</span><select id="moveto" style="flex:1">${moveOptions(p)}</select><button class="small" data-act="moveto" data-pid="${p.pid}">Go</button></div>`;
    h += `<p><button class="small" data-act="deselect">Deselect</button></p></div>`;
    return h;
  }
  function guessOutcome(p) {
    const c = p.counters, d = DATA.programmes[p.ref];
    if (c.stage >= 3) return c.salvaging ? "Salvaged" : "Secured";
    if (d.positions[c.dial]?.final) return "Concluded";
    return "Secured";
  }
  function suggestPoints(p, oc) {
    const d = DATA.programmes[p.ref];
    if (oc === "Secured") return { crew: d.securePoints + Object.values(p.seals || {}).filter(Boolean).length, world: 0 };
    if (oc === "Concluded") return { crew: 0, world: Math.max(0, d.worldPoints - (p.counters.holdPaid ? 1 : 0)) };
    return { crew: 0, world: 0 };
  }
  function spawnHint() { return `<p class="soft">Use <b>Add piece</b> in the top bar to create fixtures, specialists, helpers, holdings or a plain marker.</p>`; }
  function toggle(p, key, label) {
    const on = !!p.counters?.[key];
    return `<div class="ctl"><span class="lab">${label}</span><button class="small" data-act="set" data-pid="${p.pid}" data-key="${key}" data-v="${on ? 0 : 1}" aria-pressed="${on}">${on ? "yes" : "no"}</button></div>`;
  }
  function programmeDetail(p) {
    const d = DATA.programmes[p.ref], c = p.counters;
    const live = p.zone === "board";
    let h = `<div class="sub">${d.size} · ${esc(deskLine(d))} · final ${d.final} · Ratings ${d.hold || "none"} · tight from ${d.tightFrom}${d.familiar ? ` · Familiar from ${d.familiar}` : ""} · Secure ${d.securePoints} · World ${d.worldPoints}</div>
      <div class="fiction">${esc(d.story)}</div><div class="text"><b>Arrivals:</b> ${esc(d.arrivalsText || "none")}<br><b>Reward:</b> ${esc(d.reward)}</div>`;
    h += `<table><tr><th></th>${STAGES.map((s) => `<th>${s}</th>`).join("")}<th>Panel</th></tr>${d.positions.map((r, k) => `<tr class="${k === c.dial ? "cur" : ""}"><td>${r.pos}${r.tight ? "<br>tight" : ""}${r.final ? "<br>final" : ""}</td>${STAGES.map((s) => `<td>${r.stages[s].map((x) => `<span class="route ${r.tight && x.closedWhenTight ? "closed" : ""}"><span class="rl">${x.route}${x.hard ? icon("hard") : ""}${x.closedWhenTight ? icon("tight") : ""}</span><span class="clauses">${reqChips(x.req)}</span></span>`).join("")}</td>`).join("")}<td>${richText(r.effect)}</td></tr>`).join("")}</table>`;
    if (p.outcome) h += `<p><b>Outcome:</b> ${esc(p.outcome === "Concluded" ? "Aired" : p.outcome)} (cycle ${p.departedCycle})</p>`;
    if (p.outcome) h += endingHtml(p);
    if (!live) return h;
    h += `<div class="ctl"><span class="lab">Dial</span><button class="small" data-act="dial" data-pid="${p.pid}" data-d="-1">◀ back</button><b class="mono">${d.positions[c.dial].pos}</b><button class="small" data-act="dial" data-pid="${p.pid}" data-d="1">forward + arrivals ▶</button><button class="small" data-act="dialNoArr" data-pid="${p.pid}">forward, no arrivals</button></div>
      <div class="ctl"><span class="lab">Stage</span>${STAGE_NAMES.map((s, k) => `<button class="small" data-act="set" data-pid="${p.pid}" data-key="stage" data-v="${k}" aria-pressed="${c.stage === k}">${s}</button>`).join("")}</div>
      ${ctr(p.pid, "notes", "Notes", c.notes || 0)}${toggle(p, "holdPaid", "Ratings paid")}${toggle(p, "salvaging", "Salvaging")}
      <div class="ctl"><span class="lab">Seals</span>${STAGES.map((s) => `<select data-act="seal" data-pid="${p.pid}" data-stage="${s}" aria-label="Seal on ${s}"><option value="">${s}: none</option><option value="A" ${p.seals?.[s] === "A" ? "selected" : ""}>${s}: A shut</option><option value="B" ${p.seals?.[s] === "B" ? "selected" : ""}>${s}: B shut</option></select>`).join("")}</div>
      <div class="ctl"><button class="small" data-act="arrive" data-pid="${p.pid}">Resolve arrivals for ${d.positions[c.dial].pos} again</button></div>
      <fieldset id="depart-box"><legend>Depart this program</legend>
        ${(() => { const oc = guessOutcome(p), pts = suggestPoints(p, oc); return `<label class="soft" style="font-size:12px">Outcome <select id="dep-outcome" data-pid="${p.pid}">${[["Secured", "Secured (crew)"], ["Salvaged", "Salvaged"], ["Concluded", "Aired (World)"], ["Bumped", "Bumped (excess)"], ["Other", "Other"]].map(([v, l]) => `<option value="${v}" ${v === oc ? "selected" : ""}>${l}</option>`).join("")}</select></label>
        <div class="ctl"><label class="soft" style="font-size:12px">Crew points <input id="dep-crew" type="number" min="0" max="10" value="${pts.crew}" style="width:60px"></label><label class="soft" style="font-size:12px">World points <input id="dep-world" type="number" min="0" max="10" value="${pts.world}" style="width:60px"></label></div>`; })()}
        <p class="faint" style="font-size:11px">Points are suggested from the panel: Secure points plus 1 if a seal is on it; World points minus 1 if its Ratings was paid. They are added to the scores now. Set them to 0 if you'll pay them by hand (for example, under the Sign-Off cap of 4). Survivors go to standby, helpers and temporary holdings vanish, Plans become unbound and visitors go home.</p>
        <button class="small primary" data-act="depart" data-pid="${p.pid}">Depart</button></fieldset>`;
    return h;
  }

  // ---------- guided play: the rule-checked steps of each phase ----------
  const G = () => state.rules; // null on a free table
  // Who the rules are waiting on right now, for the "your move" signal. Empty when either seat may act
  // (Dawn and Sign-Off bookkeeping) or on a free table.
  function whoActs() {
    const r = G(); if (!r || !state.meta.phase || state.meta.ended) return [];
    const ph = state.meta.phase, n = r.night;
    if (ph === "Dawn" && isPrelude() && (state.meta.prelude?.placed ?? 2) < 2) return ["world"];
    if (ph === "Day") return r.day?.turn ? [r.day.turn] : [];
    if (ph === "Dusk") {
      const over = ["crew", "world"].filter((k) => zoneArr(`hand:${k}`).length > 7 && !(r.dusk?.chosen || []).includes(k));
      if (over.length) return over;
      return n?.target || n?.declined ? [] : ["crew"];
    }
    if (ph === "Night" && n?.target) return n.attempt?.step === "intervene" ? ["world"] : ["crew"];
    return [];
  }
  let lastMine = null;
  const chimeOn = () => store.get("tows:chime") !== "off";
  // Browsers (Safari and iOS especially) start Web Audio suspended until the player touches the page,
  // so the audio context is created and resumed on the first tap or key press, never from a server message.
  function audioCtx() {
    const C = window.AudioContext || window.webkitAudioContext; if (!C) return null;
    const ctx = audioCtx.ctx || (audioCtx.ctx = new C());
    if (ctx.state === "suspended") ctx.resume().catch(() => {});
    return ctx;
  }
  const unlockAudio = () => { try { audioCtx(); } catch {} };
  document.addEventListener("pointerdown", unlockAudio, true);
  document.addEventListener("keydown", unlockAudio, true);
  // A chime from a server message plays only once audio is unlocked (else it would queue and sound late);
  // the Chime button's own preview runs inside the tap, so it may start a context that is still resuming.
  function chime(fromTap) {
    try {
      const ctx = audioCtx(); if (!ctx || (!fromTap && ctx.state !== "running")) return;
      [660, 880].forEach((f, i) => {
        const o = ctx.createOscillator(), g = ctx.createGain(), t = ctx.currentTime + i * 0.16;
        o.type = "sine"; o.frequency.value = f; g.gain.setValueAtTime(0.0001, t);
        g.gain.exponentialRampToValueAtTime(0.12, t + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.3);
        o.connect(g).connect(ctx.destination); o.start(t); o.stop(t + 0.32);
      });
    } catch {}
  }
  // Tab title and chime: say when the table is waiting on you, so a remote player can look away.
  function signalTurn() {
    const seat = me?.seat === "crew" || me?.seat === "world" ? me.seat : null;
    const mine = !!seat && whoActs().includes(seat);
    document.title = `${mine ? "● Your move · " : ""}Channel 47 Table`;
    if (mine && lastMine === false && chimeOn()) chime();
    lastMine = mine;
  }
  const seated2 = () => me.seat === "crew" || me.seat === "world";
  const gbtn = (label, action, cls = "") => `<button class="small ${cls}" data-act="g" data-g="${esc(JSON.stringify(action))}">${label}</button>`;
  const dlgBtn = (label, key, extra = {}, cls = "") => `<button class="small ${cls}" data-act="gd" data-gd="${esc(key)}" data-x="${esc(JSON.stringify(extra))}">${label}</button>`;
  const step = (isDone, label, btns = "") => `<li class="step ${isDone ? "done" : ""}"><span class="step-mark">${isDone ? icon("used") : "○"}</span><span class="step-label">${label}</span>${isDone ? "" : btns}</li>`;
  const piecesWhere = (f) => Object.values(state.pieces).filter((p) => p && !p.hidden && f(p));
  const typeOf = (p) => (p?.kind === "card" ? DATA.deckCards[p.ref]?.type || "" : "");
  const progOfZone = (z) => (/^p:([^:]+):/.exec(z || "") || [])[1];
  function clientCaps(p) {
    if (!p || p.hidden) return {};
    if (p.kind === "friend") return parseCaps(info(p)?.caps);
    if (p.kind === "helper") { const h = DATA.holdings[p.ref]; return h?.owner === "crew" ? parseCaps(p.cap || h.helperText) : {}; }
    if (p.kind === "card") { const c = DATA.deckCards[p.ref]; if (c?.type === "Tool") return parseCaps((c.text.match(/^Tool\.\s*([^.]*)/) || [])[1]); if (/Reply/.test(c?.type || "")) return parseCaps((c.text.match(/External ([^.;]*)/) || [])[1]); }
    return {};
  }
  const capOpts = (caps, sel) => `<option value="">nothing</option>${Object.entries(caps).map(([k, v]) => `<option value="${k}" ${k === sel ? "selected" : ""}>${k} ${v}</option>`).join("")}`;
  const ALL_CAPS = ["Wiring", "Privacy", "Voice", "Hands", "Memory", "Signal"];
  const clauseChips = (cl) => cl.map((c) => chip(c.cap, c.need)).join("") || '<span class="faint">no clauses</span>';

  function guidedPanel() {
    const r = G();
    if (!r || state.meta.phase === "Setup" || state.meta.ended) return "";
    const ph = state.meta.phase;
    const pre = isPrelude();
    const body = { Dawn: pre ? preludeDawnSteps : dawnSteps, Day: daySteps, Dusk: duskSteps, Night: nightSteps, Aftermath: pre ? preludeAftermathSteps : aftermathSteps }[ph]?.(r) || "";
    return `<section class="section now-panel"><h2>${icon(ph.toLowerCase())} ${PL(ph)} · ${pre ? `<i>Before the Schedule</i>, prelude Night ${state.meta.prelude.night} of 2` : `cycle ${state.meta.cycle}`} <span class="faint">rule checks on: the table refuses moves that break a rule, and you can force one (it is logged)</span></h2>${body}</section>`;
  }
  const isPrelude = () => !!state.meta.prelude && !state.meta.prelude.done;
  function preludeDawnSteps() {
    const pr = state.meta.prelude, world = me.seat === "world", can = seated2();
    const openers = zoneArr("board").map(P).filter(Boolean);
    const signOn = pr.night === 1 ? `<div class="prelude-read"><b>O0 Sign-On</b> <span class="faint">(read aloud)</span><p>${esc(DATA.prelude.signOn)}</p></div>` : "";
    const placeBtns = world ? openers.map((p) => gbtn(`Place at ${esc(nameOf(p))}`, { type: "preludeHelper", pid: p.pid })).join(" ") : '<span class="faint">The World chooses.</span>';
    return `${signOn}<ol class="steps">
      ${pr.night === 1 ? step(pr.placed >= 2, `The World places two more helpers, face up, at one opener or split across two (${pr.placed} of 2). Each is that opener's faction helper.`, placeBtns) : step(false, "Each opener moves to II. Helper uses reset.")}
      ${step(false, "Raise each friend's effort to 3; fatigued friends gain none. Then clear all Fatigue. Nobody gains Supplies or draws, and there is no Day.", can && (pr.night === 2 || pr.placed >= 2) ? gbtn("Go to Dusk", { type: "preludeDawn" }, "primary") : "")}
    </ol>`;
  }
  function preludeAftermathSteps(r) {
    const a = r.aftermath;
    if (!a) return "";
    const lines = a.lines.map((l) => (typeof l === "string" ? `<li>${esc(l)}</li>` : `<li><b>${esc(l.title)}.</b> ${esc(l.text)}</li>`)).join("");
    const result = a.ends ? `<p>${a.headStart ? `<b>Head start:</b> ${esc(a.headStart.text)}` : a.residue ? "<b>Residue:</b> after setup, the World places the faction helper of one opening program at that program." : ""} Then the match is dealt and cycle 1 begins.</p>` : "";
    return `<ul class="aftermath prelude-read">${lines}</ul>${result}${seated2() ? `<div class="actbar">${gbtn(a.ends ? "End the prelude and deal the match" : "Go to prelude Night 2", { type: "aftermath" }, "primary")}</div>` : ""}`;
  }
  function dawnSteps(r) {
    const d = r.dawn || {};
    const boardN = zoneArr("board").length, q = zoneArr("queue");
    const can = seated2();
    const f = state.meta.finale || {}, fz = zoneArr("finales"), cyc = state.meta.cycle;
    const finOwed = !!f.due && !f.booked && !f.entered;
    const finEnters = !!f.booked && !f.entered && (cyc >= 5 || (cyc >= 3 && boardN < 5));
    const worldOnly = '<span class="faint">The World chooses.</span>';
    const bookStep = finOwed ? step(false, f.due.by === "crew" ? `Book the finale: the crew ended ${f.due.program}, which carried a Familiar mark` : f.due.by === "bump" ? `Book the finale: the World bumped ${f.due.program}` : "Book the finale: it is Dawn 5 and none has entered", me.seat === "world" ? fz.map((pid) => gbtn(`Book ${esc(DATA.programmes[P(pid).ref].name)}`, { type: "bookFinale", pid })).join(" ") : worldOnly) : "";
    const finStep = finEnters ? step(false, `The booked finale takes ${boardN < 5 ? "the first empty place" : "a sixth place"} before anything from the listings`, me.seat === "world" && d.advanced ? fz.map((pid) => gbtn(`Bring in ${esc(DATA.programmes[P(pid).ref].name)}`, { type: "dawnRefill", pid }, "primary")).join(" ") : (me.seat === "world" ? "" : worldOnly)) : "";
    const refilled = d.advanced && !finOwed && !finEnters && (boardN >= 5 || !q.length);
    const refillBtns = finOwed || finEnters ? "" : me.seat === "world" ? q.slice(0, 2).map((pid) => gbtn(`Bring in ${esc(DATA.programmes[P(pid).ref].name)}`, { type: "dawnRefill", pid })).join(" ") : worldOnly;
    const residue = state.meta.residue ? step(false, "Prelude residue: the World places the faction helper of one opening program at that program.", me.seat === "world" ? zoneArr("board").map((pid) => gbtn(`At ${esc(nameOf(P(pid)))}`, { type: "preludeResidue", pid })).join(" ") : '<span class="faint">The World chooses.</span>') : "";
    return `<ol class="steps">${residue}
      ${step(d.advanced, state.meta.cycle === 1 ? "First Dawn: the opening board stays in place" : "Advance each survivor one position (stops at its final panel)", can ? gbtn("Advance survivors", { type: "dawnAdvance" }, "primary") : "")}
      ${bookStep}${finStep}
      ${step(refilled, `Refill to five from the first two programs in the listings (${boardN} on the board)`, d.advanced ? refillBtns : "")}
      ${step(d.arrived, "Resolve arrivals in creation order", can && refilled ? gbtn("Resolve arrivals", { type: "dawnArrivals" }, "primary") : "")}
      ${zoneArr("standby").length ? `<li class="step note"><span class="step-mark">·</span><span class="step-label">Recovery: the World may place its ${zoneArr("standby").length} standby piece(s) by dragging them. Unbound Plans can be placed face down.</span></li>` : ""}
      ${step(d.upkeep, "Upkeep and income: resets, effort, Fatigue clears, +3 Supplies, draw 1, 4 Day actions", can && d.arrived ? gbtn("Run upkeep and start the Day", { type: "dawnUpkeep" }, "primary") : "")}
    </ol>`;
  }
  const DAY_ACTS = [
    { act: "supplies", label: "Take 2 Supplies", seat: "both" },
    { act: "draw", label: "Draw a card", seat: "both" },
    { act: "prepare", label: "Prepare a Plan…", seat: "both" },
    { act: "reclaim", label: "Reclaim a Plan…", seat: "both" },
    { act: "dayPlan", label: "Play a Day Plan…", seat: "both" },
    { act: "deploy", label: "Deploy…", seat: "both" },
    { act: "hire", label: "Ask…", seat: "both" },
    { act: "lookIn", label: "Look In…", seat: "crew" },
    { act: "rest", label: "Rest…", seat: "crew" },
    { act: "callOff", label: "Clear Out…", seat: "crew" },
    { act: "steer", label: "Steer…", seat: "world" },
    { act: "introduce", label: "Introduce…", seat: "world" },
    { act: "reroute", label: "Reroute…", seat: "world" },
    { act: "contain", label: "Contain…", seat: "world" },
    { act: "demobilise", label: "Stand Down…", seat: "world" },
    { act: "recruit", label: "Call In…", seat: "world" },
    { act: "seal", label: "Seal…", seat: "world" },
  ];
  function daySteps(r) {
    const turn = r.day?.turn;
    if (!turn) return '<p class="soft">The Day has no turn order yet.</p>';
    const left = state.players[turn].dayActions;
    const mine = turn === me.seat;
    const notesBtn = me.seat === "crew" && zoneArr("board").some((pid) => P(pid).counters?.notes) ? dlgBtn("Spend Notes…", "notes") : "";
    const head = `<p class="turnline"><span class="turn-tag ${turn}">${icon(turn)} ${turn === "crew" ? "The crew" : "The World"}'s turn</span> ${left} Day action${left === 1 ? "" : "s"} left${r.day.passes ? " · the other seat just passed: one more pass ends the Day" : ""}</p>`;
    if (!mine) return `${head}<p class="soft">${seated2() ? `Waiting for ${turn === "crew" ? "the crew" : "the World"}.` : ""} ${notesBtn}</p>`;
    const acts = DAY_ACTS.filter((x) => x.seat === "both" || x.seat === me.seat).map((x) => (["supplies", "draw"].includes(x.act) ? gbtn(x.label, { type: "dayAct", act: x.act }) : dlgBtn(x.label, "day", { act: x.act }))).join(" ");
    return `${head}<div class="actbar">${left ? acts : '<span class="soft">No Day actions left: you must pass.</span>'} ${gbtn("Pass", { type: "dayPass" }, "primary")} ${notesBtn}</div>`;
  }
  function duskSteps(r) {
    const n = r.night;
    const over = (k) => zoneArr(`hand:${k}`).length > 7;
    const chosen = r.dusk?.chosen || [];
    const discardLine = ["crew", "world"].map((k) => over(k) ? (chosen.includes(k) ? `${cap(k)} has chosen` : k === me.seat ? dlgBtn(`Discard down to 7 (${zoneArr(`hand:${k}`).length} in hand)…`, "discard", {}, "primary") : `${cap(k)} is choosing`) : "").filter(Boolean).join(" · ");
    const committed = n?.target ? `Committed to <b>${esc(nameOf(P(n.target)))}</b> with ${n.party.map((pid) => esc(nameOf(P(pid)))).join(", ")}${n.kit.length ? `, carrying ${n.kit.map((pid) => esc(nameOf(P(pid)))).join(", ")}` : ""}` : n?.declined ? "The crew declined the Night" : "";
    const ready = !["crew", "world"].some(over) && (n?.target || n?.declined);
    return `<ol class="steps">
      ${step(!["crew", "world"].some(over), "Each seat with more than 7 cards discards down to 7, together", discardLine)}
      ${step(!!(n?.target || n?.declined), committed || (isPrelude() ? "The crew commits exactly two friends to one opener, or declines" : "The crew commits to one program with 1 to 3 friends with effort and up to 2 carried items, or declines"), me.seat === "crew" ? `${dlgBtn("Commit…", "commit", {}, "primary")} ${gbtn("Decline the Night", { type: "duskDecline" })}` : '<span class="faint">The crew chooses.</span>')}
      ${step(false, `World responses tonight: ${state.players.world.responses}`, seated2() ? gbtn(n?.declined ? "Go to Sign-Off" : "Begin the Night", { type: "toNight" }, ready ? "primary" : "") : "")}
    </ol>`;
  }
  function nightSteps(r) {
    const n = r.night;
    if (!n?.target) return '<p class="soft">No job tonight.</p>';
    const p = P(n.target); if (!p) return "";
    const d = DATA.programmes[p.ref], c = p.counters, row = d.positions[c.dial];
    const pips = (k, max) => `<span class="pips">${Array.from({ length: Math.max(max, k) }, (_, i) => `<span class="pip ${i < k ? "on" : ""}"></span>`).join("")}</span>`;
    const crew = me.seat === "crew", world = me.seat === "world";
    let h = `<div class="tonight-counters"><span><b>Cues</b> ${pips(state.players.crew.cues, 6)} <b class="mono">${state.players.crew.cues}</b></span><span><b>World responses</b> ${pips(state.players.world.responses, 3)} <b class="mono">${state.players.world.responses}</b></span>${n.transmissions ? `<span>Transmissions <b class="mono">${n.transmissions}</b></span>` : ""}</div>
      <div class="tj-head"><h3>${esc(d.name)}</h3>${dialTrack(d, c.dial)}<span class="soft">Party: ${n.party.map((pid) => { const f = P(pid); return f ? `${esc(nameOf(f))} (${f.counters.effort || 0} effort${f.counters.fatigue ? ", fatigued" : ""})` : ""; }).join(", ")}${n.kit.length ? ` · kit: ${n.kit.map((pid) => P(pid) ? esc(nameOf(P(pid))) + (P(pid).counters?.used ? " (used)" : "") : "").join(", ")}` : ""}</span></div>`;
    if (n.ended) return h + `<p><b>The Night is over${n.endReason ? ` (${esc(n.endReason)})` : ""}.</b></p>`;
    const at = n.attempt;
    if (!at) {
      const st = STAGES[c.stage];
      h += st ? `<div class="tj-stage"><span class="tj-label">Now facing <b>${st}</b>${row.tight ? ` <span class="live-word">${icon("tight")}TIGHT</span>` : ""}</span><div class="tj-routes">${routeHtml(p, d, row, st)}</div></div>` : "";
      if (crew) {
        const routes = st ? row.stages[st].map((x) => dlgBtn(`Take route ${x.route}…`, "challenge", { route: x.route }, "primary")).join(" ") : "";
        h += `<div class="actbar">${routes} ${isPrelude() ? "" : `${dlgBtn("Work an anchor…", "anchor")} `}${isPrelude() ? "" : `${dlgBtn("Look In…", "nlook")} `}${dlgBtn("Withdraw…", "withdraw")}</div>`;
      } else h += '<p class="soft">The crew acts on each cue.</p>';
      return h;
    }
    const steps = ["Declare", "World intervention", ...(at.bargain ? ["Crew choice"] : []), "Crew Reply", "Allocate", "Check"];
    const idx = steps.indexOf({ intervene: "World intervention", bargain: "Crew choice", reply: "Crew Reply", allocate: "Allocate", check: "Check" }[at.step]);
    const what = at.kind === "stage" ? `${at.stage} route ${at.route}` : `the anchor on ${esc(nameOf(P(at.figure)))}`;
    h += `<div class="attempt"><div class="attempt-head">Attempt on <b>${what}</b>, led by <b>${esc(nameOf(P(at.leader)))}</b> · needs ${clauseChips(at.clauses)}${at.intervention ? ` <span class="faint">· World: ${esc(at.intervention.desc || "intervened")}${at.intervention.cancelled ? " (cancelled)" : ""}${at.intervention.prevent ? " · Prevent" : ""}${at.intervention.negate ? " · Cut Off" : ""}</span>` : ""}${at.suppress?.length ? ` <span class="faint">· talked over: ${at.suppress.map((x) => x.pid === "*" ? `every ${x.cap}` : `${esc(nameOf(P(x.pid)))} ${x.cap}`).join(", ")}</span>` : ""}</div>
      <ol class="attempt-steps">${steps.map((s, i) => `<li class="${i < idx ? "done" : i === idx ? "now" : ""}">${s}</li>`).join("")}</ol>`;
    if (at.step === "intervene") h += world ? `<div class="actbar">${dlgBtn("Intervene…", "intervene", {}, "primary")} ${gbtn("No intervention", { type: "nightNoIntervene" })}</div>` : '<p class="soft">Waiting for the World to intervene or pass.</p>';
    if (at.step === "bargain") h += crew
      ? `<div class="actbar">${n.bargainOptions.map(o => gbtn(esc(o.label), { type: "nightBargain", choice: o.id })).join(" ")}</div>`
      : '<p class="soft">The crew is choosing the Plan’s effect before its Reply.</p>';
    if (at.step === "reply") h += crew ? `<div class="actbar">${isPrelude() ? "" : dlgBtn("Play a Reply…", "reply")} ${gbtn("No Reply", { type: "nightNoReply" }, "primary")}</div>` : '<p class="soft">Waiting for the crew to Reply or pass.</p>';
    if (at.step === "allocate") h += crew ? `<div class="actbar">${dlgBtn("Allocate and pay…", "allocate", {}, "primary")}</div>` : '<p class="soft">The crew is allocating.</p>';
    if (at.step === "check") {
      const gaps = at.result.gaps;
      h += `<p>${gaps.length ? `Gaps: ${gaps.map((g) => `${g.cap} ${g.have}/${g.need}`).join(", ")}` : "<b>Every clause is met.</b>"}</p>`;
      if (crew) h += `<div class="actbar">${gaps.length ? `${at.kind === "stage" ? gbtn(isPrelude() ? `Concede ${gaps.length} (no points in the prelude; the job becomes Salvaging)` : `Concede ${gaps.length} (World records ${gaps.length}; the job becomes Salvaging)`, { type: "nightResolve", concede: true }) : ""} ${gbtn("Fail the attempt", { type: "nightResolve", concede: false }, "primary")}` : gbtn(at.kind === "stage" ? `Clear ${at.stage}` : "Work the anchor", { type: "nightResolve" }, "primary")}</div>`;
    }
    return h + "</div>";
  }
  function aftermathSteps(r) {
    const a = r.aftermath;
    if (!a) return r.aftermathDone ? '<p class="soft">Sign-Off is done.</p>' : "";
    const line = (t) => `<li>${t}</li>`;
    const items = [];
    items.push(line(a.secure ? `<b>${esc(a.secure.name)}</b>: ${a.secure.outcome}${a.secure.outcome === "Secured" ? ` · crew ${a.secure.points}${a.secure.seals ? ` (incl. ${a.secure.seals} for seals)` : ""}${a.secure.reward && a.secure.reward !== "none." ? ` · ${esc(a.secure.reward)}` : ""}` : " · no crew points"}` : "No job finished tonight."));
    items.push(line(a.conclusions.length ? `Airing (at final position): ${a.conclusions.map((c) => `${esc(c.name)} ${c.points}`).join(", ")}` : "No program airs."));
    if (a.holds.length) items.push(line(`Ratings due: ${a.holds.map((c) => esc(c.name)).join(", ")}`));
    items.push(line(`Paid to the World (airings first, then Ratings, cap 4): <b>${a.paid.reduce((t, x) => t + x.paid, 0)}</b>${a.paid.some((x) => x.paid < x.points) ? " (some unpaid at the cap)" : ""}`));
    if (a.recorded.crew || a.recorded.world) items.push(line(`Recorded earlier tonight: crew ${a.recorded.crew}, World ${a.recorded.world} (concessions, overrun and other points)`));
    items.push(line(`<b>Award: crew +${a.award.crew}, World +${a.award.world}</b> → ${state.players.crew.score + a.award.crew}–${state.players.world.score + a.award.world}${state.players.crew.score + a.award.crew >= 10 || state.players.world.score + a.award.world >= 10 || state.meta.cycle >= 10 ? ' <span class="live-word">GAME ENDS</span>' : ""}`));
    let pick = "";
    if (a.excess) pick = me.seat === "world" ? `<p>More than five programs remain: choose <b>${a.excess}</b> to Bump (no points or rewards).</p><div class="bump-pick">${zoneArr("board").filter((pid) => pid !== a.secure?.pid && !a.conclusions.some((c) => c.pid === pid) && !DATA.programmes[P(pid).ref].finale).map((pid) => `<label><input type="checkbox" class="bump" value="${pid}"> ${esc(nameOf(P(pid)))}</label>`).join("")}</div>` : `<p class="soft">More than five programs remain: the World chooses ${a.excess} to Bump.</p>`;
    const can = a.excess ? me.seat === "world" : seated2();
    return `<ul class="aftermath">${items.join("")}</ul>${pick}${can ? `<div class="actbar"><button class="small primary" data-act="runAftermath">Run Sign-Off</button></div>` : ""}`;
  }

  // ----- dialogs for guided steps -----
  function formDialog(title, inner, collect, opts = {}) {
    const dlg = document.createElement("dialog");
    dlg.className = "gdlg";
    dlg.innerHTML = `<form method="dialog"><h3>${title}</h3>${inner}<div class="buttons"><button value="cancel">Cancel</button><button class="primary" value="ok">${opts.ok || "Do it"}</button></div></form>`;
    document.body.appendChild(dlg);
    opts.wire?.(dlg);
    dlg.addEventListener("close", () => { if (dlg.returnValue === "ok") { const a = collect(dlg); if (a) send(a); } dlg.remove(); });
    dlg.showModal();
    return dlg;
  }
  const sel = (id, label, options, extra = "") => `<label>${label} <select id="${id}" ${extra}>${options}</select></label>`;
  const opt = (v, l, s2) => `<option value="${esc(v)}" ${s2 ? "selected" : ""}>${esc(l)}</option>`;
  const pieceOpts = (list, blank) => (blank ? opt("", blank) : "") + list.map((p) => opt(p.pid, `${nameOf(p)}${p.zone ? " · " + zoneLabel(p.zone) : ""}`)).join("");
  const priceField = (printed) => `<label>Price <input id="g-price" type="number" min="0" max="20" placeholder="${printed ?? "printed"}"><span class="faint" style="font-size:11px">Leave blank for the printed price. Enter a Cheap or Costly price here.</span></label>`;
  const val = (dlg, id) => $(`#${id}`, dlg)?.value;
  const withPrice = (dlg, a) => { const v = val(dlg, "g-price"); if (v !== "" && v != null) a.price = +v; return a; };
  const myHand = (f) => zoneArr(`hand:${me.seat}`).map(P).filter((p) => p && !p.hidden && f(p));
  const boardProgs = (f = () => true) => zoneArr("board").map(P).filter((p) => p && f(p));
  const textBox = (id) => `<div class="g-text" id="${id}"></div>`;
  const showText = (dlg, selId, boxId) => { const s2 = $(`#${selId}`, dlg), box = $(`#${boxId}`, dlg); const f = () => { const p = P(s2.value); box.innerHTML = p && !p.hidden ? richText(pieceText(p)) : ""; }; s2.addEventListener("change", f); f(); };
  function openGuided(key, x) {
    const party = (state.rules?.night?.party || []).map(P).filter(Boolean);
    const target = state.rules?.night?.target;
    if (key === "day") return dayDialog(x.act);
    if (key === "notes") {
      const hidden = Object.values(state.pieces).filter((p) => p && (p.hidden || (!p.faceUp && !p.revealed)) && progOfZone(p.zone) && P(progOfZone(p.zone))?.counters?.notes);
      return formDialog("Spend 1 Notes to reveal", sel("g-t", "Hidden piece or prepared Plan", pieceOpts(hidden)), (d) => ({ type: "spendNotes", target: val(d, "g-t") }));
    }
    if (key === "discard") {
      const hand = zoneArr(`hand:${me.seat}`).map(P).filter(Boolean);
      const k = hand.length - 7;
      return formDialog(`Discard ${k} card${k === 1 ? "" : "s"}`, `<p class="soft">Your choice stays hidden until both seats have chosen.</p>${hand.map((p) => `<label class="chk"><input type="checkbox" class="g-dis" value="${p.pid}"> ${esc(nameOf(p))}</label>`).join("")}`, (d) => ({ type: "duskDiscard", cards: [...d.querySelectorAll(".g-dis:checked")].map((i) => i.value) }));
    }
    if (key === "commit") {
      const friends = zoneArr("home:friends").map(P).filter(Boolean);
      const kit = [...zoneArr("home:tools"), ...zoneArr("home:helpers")].map(P).filter(Boolean);
      return formDialog("Commit to tonight's job", `${sel("g-prog", "Program", boardProgs().map((p) => opt(p.pid, nameOf(p))).join(""))}
        <fieldset><legend>1 to 3 friends with effort</legend>${friends.map((f) => `<label class="chk"><input type="checkbox" class="g-f" value="${f.pid}" ${(f.counters.effort || 0) < 1 ? "disabled" : ""}> ${esc(nameOf(f))} · ${capChips(info(f)?.caps)} · ${f.counters.effort || 0} effort${f.counters.fatigue ? " · fatigued" : ""}</label>`).join("")}</fieldset>
        <fieldset><legend>Up to 2 carried items</legend>${kit.map((k) => `<label class="chk"><input type="checkbox" class="g-k" value="${k.pid}"> ${esc(nameOf(k))} · ${Object.entries(clientCaps(k)).map(([c, v]) => chip(c, v)).join(" or ")}</label>`).join("") || '<p class="faint">No deployed tools or waiting helpers.</p>'}</fieldset>`,
        (d) => ({ type: "duskCommit", pid: val(d, "g-prog"), friends: [...d.querySelectorAll(".g-f:checked")].map((i) => i.value), kit: [...d.querySelectorAll(".g-k:checked")].map((i) => i.value) }), { ok: "Commit" });
    }
    const leaderSel = () => sel("g-leader", "Leader (reserves 1 effort)", party.map((f) => opt(f.pid, `${nameOf(f)} · ${Object.entries(clientCaps(f)).map(([c, v]) => c + " " + v).join(", ")} · ${f.counters.effort || 0} effort`)).join(""));
    if (key === "challenge") return formDialog(`Take route ${x.route}`, `<p>Spends 1 cue.</p>${leaderSel()}`, (d) => ({ type: "nightChallenge", route: x.route, leader: val(d, "g-leader") }));
    if (key === "anchor") {
      const figs = [...zoneArr(`p:${target}:power`), ...zoneArr(`p:${target}:support`)].map(P).filter((q) => q && !q.hidden && (q.faceUp || q.revealed) && (q.kind === "specialist" || q.kind === "power" || typeOf(q) === "Power"));
      return formDialog("Work an anchor", `<p>Spends 1 cue and advances no stage. A gap always fails.</p>${sel("g-fig", "Face-up fixture or specialist here", pieceOpts(figs))}${textBox("g-ft")}${leaderSel()}`, (d) => ({ type: "nightAnchor", figure: val(d, "g-fig"), leader: val(d, "g-leader") }), { wire: (d) => { const s2 = $("#g-fig", d), b = $("#g-ft", d); const f = () => { const q = P(s2.value); const a = q && (q.kind === "specialist" ? DATA.specialists[q.ref]?.anchor : DATA.powers[q.ref]?.anchor); b.innerHTML = a ? `Anchor: ${reqChips(a)}` : ""; }; s2.onchange = f; f(); } });
    }
    if (key === "withdraw") return formDialog("Withdraw", `<p>One party member takes Fatigue and the Night ends.</p>${sel("g-f", "Friend", pieceOpts(party))}`, (d) => ({ type: "nightWithdraw", friend: val(d, "g-f") }));
    if (key === "nlook") return lookInDialog(true);
    if (key === "intervene") return interveneDialog();
    if (key === "reply") {
      const n = state.rules?.night, fits = (p) => !n?.attempt || !replyWindowProblem(DATA.deckCards[p.ref]?.text, n.attempt, n, P(target));
      const cards = [...myHand((p) => /Reply/.test(typeOf(p))), ...zoneArr(`p:${target}:plans`).map(P).filter((p) => p && !p.hidden && p.owner === "crew" && /Reply/.test(typeOf(p)))].filter(fits).filter((p) => { const caps = clientCaps(p); return !Object.keys(caps).length || Object.keys(caps).some((c) => n?.attempt?.clauses.some((x) => x.cap === c)); });
      return formDialog("Play a Reply", `${sel("g-card", "Reply (from hand pays its price; prepared here is free)", pieceOpts(cards))}${textBox("g-ct")}<div id="g-auto"></div>
        <label class="chk"><input type="checkbox" id="g-contrib"> It makes a contribution (uses the external slot)</label>
        <label class="chk"><input type="checkbox" id="g-cancel"> It cancels the World's intervention</label>${changeRows()}
        ${sel("g-rf", "Friend it names (I'll Take the Phone, Tea Before the Bus)", pieceOpts((n?.party || []).map(P).filter(Boolean), "(none)"))}
        <label>What else it does (for the log) <input id="g-note" maxlength="200"></label></div>${priceField()}`,
        (d) => withPrice(d, { type: "nightReply", card: val(d, "g-card"), contribution: $("#g-contrib", d).checked, cancel: $("#g-cancel", d).checked, changes: readChanges(d), friend: val(d, "g-rf") || undefined, note: val(d, "g-note") }), { wire: (d) => { showText(d, "g-card", "g-ct"); $("#g-card", d).addEventListener("change", () => prefillReply(d)); prefillReply(d); } });
    }
    if (key === "allocate") return allocateDialog();
  }
  const changeRows = () => `<fieldset><legend>Route changes</legend>${[0, 1].map((i) => `<div class="g-row"><select id="g-op${i}"><option value="">no change</option><option value="add">add</option><option value="raise">raise</option><option value="lower">lower</option></select><select id="g-cap${i}">${ALL_CAPS.map((c) => opt(c, c)).join("")}</select><select id="g-by${i}"><option>1</option><option>2</option></select></div>`).join("")}</fieldset>`;
  const readChanges = (d) => [0, 1].map((i) => ({ op: val(d, `g-op${i}`), cap: val(d, `g-cap${i}`), by: +val(d, `g-by${i}`) })).filter((c) => c.op);
  // Mirrors server/rules.mjs worldPlanWindowProblem.
  function worldPlanWindowProblem(text, at, prog, crewSupplies, worldSupplies) {
    const head = String(text || "").replace(/^Broadcast\.\s*/, "").split(".")[0];
    const has = (cap) => at.clauses.find((x) => x.cap === cap);
    const stageName = at.kind === "stage" ? at.stage : null;
    let m;
    if (/^Anchor attempt/.test(head)) return at.kind === "anchor" ? null : "That Plan is for an anchor attempt.";
    if (/^Any attempt/.test(head)) {
      if ((m = head.match(/requiring (\w+)/)) && !has(m[1])) return `That Plan needs ${m[1]} on the route.`;
      if ((m = head.match(/with (\w+) 1 or 2/)) && !(has(m[1]) && has(m[1]).need <= 2)) return `That Plan needs ${m[1]} 1 or 2 on the route.`;
      return null;
    }
    if ((m = head.match(/^(Stage|Approach|Undertaking|Securing)\b/))) {
      if (at.kind !== "stage") return "That Plan is for a stage, not an anchor.";
      if (m[1] !== "Stage" && stageName !== m[1]) return `That Plan is for ${m[1]}.`;
      if ((m = head.match(/requiring (\w+)/)) && !has(m[1])) return `That Plan needs ${m[1]} on the route.`;
      if ((m = head.match(/with (\w+) 1 or 2/)) && !(has(m[1]) && has(m[1]).need <= 2)) return `That Plan needs ${m[1]} 1 or 2 on the route.`;
      if ((m = head.match(/with an existing (\w+) clause below 3/)) && !(has(m[1]) && has(m[1]).need < 3)) return `That Plan needs an existing ${m[1]} clause below 3.`;
      if (/World Supplies below 12/.test(head) && worldSupplies >= 12) return "That Plan needs World Supplies below 12.";
      if (/while crew has Supplies/.test(head) && crewSupplies <= 0) return "That Plan needs the crew to have Supplies.";
    }
    return null;
  }
    // Mirrors server/rules.mjs replyWindowProblem: hides Replies whose printed window doesn't fit this attempt.
  function replyWindowProblem(text, at, n, prog) {
    const t = String(text || ""), stageName = at.kind === "stage" ? at.stage : null, securing = (prog?.counters?.stage ?? 0) === 2;
    if (/^Reply to Look In/.test(t)) return "cue";
    if (/^Reply to a Take/.test(t) && at.kind !== "stage") return "stage only";
    if (/^Reply to an intervention/.test(t) && !at.intervention) return "no intervention";
    if (/During Securing only/.test(t) && !securing) return "Securing only";
    if (/Reply on Undertaking or Securing to a pending intervention adding or raising/.test(t) && (!["Undertaking", "Securing"].includes(stageName) || !n.pendingIncrease)) return "window";
    if (/Reply on Approach or an anchor/.test(t) && !(at.kind === "anchor" || stageName === "Approach")) return "window";
    if (/Reply on a stage/.test(t) && at.kind !== "stage") return "stage only";
    if (/after an earlier stage attempt this Night ended without clearing/.test(t) && !n.failedEarlier) return "needs an earlier failure";
    return null;
  }
  // Replies whose timing is Look In (C15) are played with the cue, before it resolves.
  function cueReplies(on) { return Object.values(state.pieces).filter((p) => p && !p.hidden && p.kind === "card" && p.owner === "crew" && (p.zone === "hand:crew" || p.zone === `p:${state.rules?.night?.target}:plans`) && new RegExp(`^Reply to ${on}`).test(DATA.deckCards[p.ref]?.text || "")); }
  function cueReplyFields(on) { const rs = cueReplies(on); return rs.length ? `${sel("g-r", `Reply to ${on} (optional)`, pieceOpts(rs, "(none)"))}<label>Reply note <input id="g-rn" placeholder="e.g. the named Plan"></label>` : ""; }
  function cueReplyValues(d) { const r = d.querySelector("#g-r")?.value; return r ? { reply: r, replyNote: d.querySelector("#g-rn")?.value || undefined } : {}; }
  function lookInDialog(night) {
    const friends = Object.values(state.pieces).filter((p) => p?.kind === "friend" && (p.counters.effort || 0) >= 1);
    const progs = night ? [P(state.rules.night.target)] : boardProgs();
    const hidden = Object.values(state.pieces).filter((p) => p && (p.hidden || (!p.faceUp && !p.revealed)) && progOfZone(p.zone));
    return formDialog("Look In", `<p>${night ? "Spends 1 cue. " : ""}Spend 1 effort from any friend (even one at home): +1 Notes at the program (cap 2), or reveal a face-down figure or Plan there.</p>
      ${sel("g-f", "Friend", pieceOpts(friends))}${sel("g-prog", "Program", progs.map((p) => opt(p.pid, nameOf(p))).join(""))}
      ${sel("g-mode", "Mode", opt("notes", "Gain 1 Notes") + opt("reveal", "Reveal a hidden piece"))}${sel("g-t", "Piece to reveal", pieceOpts(hidden, "(none)"))}${night ? cueReplyFields("Look In") : ""}`,
      (d) => night ? { type: "nightLookIn", friend: val(d, "g-f"), mode: val(d, "g-mode"), target: val(d, "g-t"), ...cueReplyValues(d) } : { type: "dayAct", act: "lookIn", friend: val(d, "g-f"), pid: val(d, "g-prog"), mode: val(d, "g-mode"), target: val(d, "g-t") });
  }
  // Card effects: read the chosen source's printed text and pre-fill the form (public/effects.js). Players check it and confirm.
  function effectCtx(p) {
    const n = state.rules.night, at = n.attempt, prog = P(n.target);
    const card = p.kind === "card" ? DATA.deckCards[p.ref] : null;
    const kind = p.kind === "helper" ? "helper" : p.kind === "specialist" ? "specialist" : p.kind === "power" || card?.type === "Power" ? "power" : "plan";
    const text = kind === "power" ? DATA.powers[p.ref]?.intervention : kind === "specialist" ? DATA.specialists[p.ref]?.effect : kind === "plan" ? card?.text : DATA.holdings[p.ref]?.helperText;
    const hosted = Object.values(state.pieces).filter((q) => q && q.host === p.pid && q.kind === "card").map((q) => DATA.deckCards[q.ref]?.text || "");
    const ins = [kind === "helper" ? text : "", ...hosted].map((x) => +((String(x).match(/Insistent (\d)/) || [])[1] || 0));
    const restrict = kind === "helper" ? ((String(text).match(/can raise only (\w+) or (\w+)/) || []).slice(1)) : [];
    const who = (pid) => { const q = P(pid); return q ? { pid, name: nameOf(q), caps: clientCaps(q), leader: pid === at.leader, fatigue: !!q.counters?.fatigue, effort: q.counters?.effort || 0, calledAway: !!q.counters?.stun } : null; };
    return { kind, text, insistent: Math.max(0, ...ins), restrict, at: { kind: at.kind, stage: at.stage, clauses: at.clauses }, familiar: isFamiliar(DATA.programmes[prog.ref], prog.counters.dial),
      fromPrep: p.zone === `p:${n.target}:plans`, party: n.party.map(who).filter(Boolean), kit: n.kit.filter((pid) => !P(pid)?.counters?.used).map(who).filter(Boolean) };
  }
  const setVal = (d, id, v) => { const el = $(`#${id}`, d); if (el) { if (el.type === "checkbox") el.checked = !!v; else el.value = v ?? ""; } };
  function effectNote(d, notes, manual, filled) {
    const box = $("#g-auto", d); if (!box) return;
    box.innerHTML = filled || notes.length || manual.length ? `<p class="auto-note">${filled ? "<b>Filled in from the card.</b> Check it, then Do it. " : ""}${notes.map(esc).join("; ")}${notes.length ? ". " : ""}${manual.map((x) => `<b>${esc(x)}</b>`).join(" ")}</p>` : "";
  }
  function prefillIntervention(d) {
    const p = P(val(d, "g-src"));
    d._extraSuppress = [];
    for (const i of [0, 1]) { setVal(d, `g-op${i}`, ""); setVal(d, `g-by${i}`, "1"); }
    ["g-prevent", "g-negate"].forEach((id) => setVal(d, id, false)); setVal(d, "g-sup", ""); setVal(d, "g-block", "");
    const offer = ["W15", "W32"].includes(p?.ref);
    $("#g-effects", d).hidden = offer;
    $("#g-nominate", d).hidden = p?.ref !== "W15";
    if (offer) return effectNote(d, ["After invocation and any local Drive, the crew chooses the effect before playing a Reply"], [], false);
    if (!p || p.hidden || !window.TOWSEffects) return effectNote(d, [], [], false);
    const e = TOWSEffects.intervention(effectCtx(p));
    e.changes.slice(0, 2).forEach((c, i) => { setVal(d, `g-op${i}`, c.op); setVal(d, `g-cap${i}`, c.cap); setVal(d, `g-by${i}`, String(Math.min(2, c.by))); });
    setVal(d, "g-prevent", e.prevent); setVal(d, "g-negate", e.negate);
    // A named source goes in the form; "every Signal" (W10) and further capabilities ride along unseen.
    const named = e.suppress.filter((x) => x.pid !== "*");
    if (named[0]) { setVal(d, "g-sup", named[0].pid); setVal(d, "g-supcap", named[0].cap); }
    d._extraSuppress = [...named.slice(1), ...e.suppress.filter((x) => x.pid === "*")];
    if (named.length > 1) e.notes.push(`talks over ${named.length} contributions`);
    if (e.blockAssist) setVal(d, "g-block", e.blockAssist);
    effectNote(d, e.notes, e.manual, e.changes.length || e.prevent || e.negate || e.suppress.length || e.blockAssist);
  }
  function prefillReply(d) {
    const p = P(val(d, "g-card"));
    if (!p || !window.TOWSEffects || !state.rules?.night?.attempt) return effectNote(d, [], [], false);
    const n = state.rules.night;
    const party = n.party.map((pid) => { const q = P(pid); return q && { pid, name: nameOf(q), leader: pid === n.attempt.leader, fatigue: !!q.counters?.fatigue }; }).filter(Boolean);
    const e = TOWSEffects.reply({ text: DATA.deckCards[p.ref]?.text, party });
    setVal(d, "g-contrib", e.contribution); setVal(d, "g-cancel", e.cancel); setVal(d, "g-rf", e.friend || "");
    effectNote(d, e.notes, e.manual, e.contribution || e.cancel || e.friend);
  }
  function interveneDialog() {
    const n = state.rules.night, t = n.target;
    const local = [...zoneArr(`p:${t}:power`), ...zoneArr(`p:${t}:support`)].map(P).filter((q) => q && q.owner === "world" && !q.counters?.used && (n.attempt?.kind === "stage" || !["specialist", "helper"].includes(q.kind)));
    const targets = boardProgs(p => p.pid !== t && p.counters.dial < DATA.programmes[p.ref].positions.length - 1);
    const planFits = (q) => (q.ref !== "W15" || targets.length > 0) && !worldPlanWindowProblem(DATA.deckCards[q.ref]?.text, n.attempt, P(t), state.players.crew.supplies, state.players.world.supplies);
    const plans = zoneArr(`p:${t}:plans`).map(P).filter((q) => q && q.owner === "world" && !q.hidden && planFits(q));
    const hand = n.handPlanUsed ? [] : myHand((p) => /Night Plan/.test(typeOf(p)) && planFits(p));
    const party = [...n.party, ...n.kit].map(P).filter(Boolean);
    return formDialog("World intervention (1 response)", `${sel("g-src", "Source", `${opt("", "(no source: describe it below)")}${local.length ? `<optgroup label="Pieces here">${pieceOpts(local)}</optgroup>` : ""}${plans.length ? `<optgroup label="Prepared here (free)">${pieceOpts(plans)}</optgroup>` : ""}${hand.length ? `<optgroup label="From hand (Costly 1, once per Night)">${pieceOpts(hand)}</optgroup>` : ""}`)}${textBox("g-st")}<div id="g-auto"></div>
      <div id="g-nominate" hidden>${sel("g-named", "Name another live program below final", pieceOpts(targets))}</div>
      <div id="g-effects">${sel("g-mode", "Fixture payment", opt("safe", "Safe: 2 Supplies") + opt("overdrive", "Overdrive: 1 Supply and 1 Strain (Strain 0 or 1)"))}
      ${changeRows()}
      <label class="chk"><input type="checkbox" id="g-prevent"> Prevent the attempt</label><label class="chk"><input type="checkbox" id="g-negate"> Cut Off after allocation</label>
      <div class="g-row">${sel("g-sup", "Talk over", pieceOpts(party, "(nobody)"))}${sel("g-supcap", "capability", ALL_CAPS.map((c) => opt(c, c)).join(""))}</div>
      ${sel("g-block", "Block the assistant from supplying", opt("", "(no block)") + ALL_CAPS.map((c) => opt(c, c)).join(""))}
      <label>What else it does (for the log) <input id="g-note" maxlength="200"></label>${priceField()}`,
      (d) => {
        const source = val(d, "g-src") || null, ref = P(source)?.ref;
        if (ref === "W15") return withPrice(d, { type: "nightIntervene", source, target: val(d, "g-named") });
        if (ref === "W32") return withPrice(d, { type: "nightIntervene", source });
        const a = { type: "nightIntervene", source, mode: val(d, "g-mode"), changes: readChanges(d), prevent: $("#g-prevent", d).checked, negate: $("#g-negate", d).checked, note: val(d, "g-note"), blockAssist: val(d, "g-block") || null };
        // Prefilled extras follow the visible choice: "every X" always, a named item's other capabilities only while it stays chosen.
        const supPid = val(d, "g-sup");
        const sup = [...(supPid ? [{ pid: supPid, cap: val(d, "g-supcap") }] : []), ...(d._extraSuppress || []).filter((x) => x.pid === "*" || (x.pid === supPid && x.cap !== val(d, "g-supcap")))];
        if (sup.length) a.suppress = sup;
        return withPrice(d, a);
      }, { wire: (d) => { showText(d, "g-src", "g-st"); $("#g-src", d).addEventListener("change", () => prefillIntervention(d)); prefillIntervention(d); } });
  }
  function allocateDialog() {
    const n = state.rules.night, at = n.attempt;
    const leader = P(at.leader);
    const others = n.party.filter((pid) => pid !== at.leader).map(P).filter((f) => f && (f.counters.effort || 0) >= 1 && !f.counters.stun);
    const ext = n.kit.map(P).filter((k) => k && !k.counters?.used);
    if (at.reply?.contribution && P(at.reply.card)) ext.splice(0, ext.length, P(at.reply.card));
    else if (at.reply?.reserve) ext.splice(0, ext.length);
    const onRoute = (caps) => Object.fromEntries(Object.entries(caps).filter(([k]) => at.clauses.some((c) => c.cap === k)));
    const dlg = formDialog("Allocate and pay", `<p>Needs ${clauseChips(at.clauses)}. The leader spends 1 effort even if contributing nothing. Each source supplies one capability.</p>
      <div class="g-row"><span class="g-lab">Leader: ${esc(nameOf(leader))}</span><select id="g-lc">${capOpts(onRoute(clientCaps(leader)))}</select></div>
      <div class="g-row"><span class="g-lab">Assistant</span><select id="g-as">${pieceOpts(others, "(none)")}</select><select id="g-ac"></select></div>
      <div class="g-row"><span class="g-lab">External source</span><select id="g-ex">${pieceOpts(ext, "(none)")}</select><select id="g-ec"></select></div>
      ${sel("g-boost", "Boost (at most one)", opt("", "none") + opt("fatigue:leader", "Leader pushes: Fatigue, +1") + opt("fatigue:assistant", "Assistant pushes: Fatigue, +1"))}
      ${at.reply?.fix ? sel("g-fix", `Capability fixed by ${esc(nameOf(P(at.reply.card)))}`, opt("", "(none)") + at.clauses.map((c) => opt(c.cap, c.cap)).join("")) : ""}
      <div class="g-preview" id="g-prev"></div>`,
      (d) => {
        const contrib = [];
        if (val(d, "g-lc")) contrib.push({ source: leader.pid, cap: val(d, "g-lc") });
        if (val(d, "g-as") && val(d, "g-ac")) contrib.push({ source: val(d, "g-as"), cap: val(d, "g-ac") });
        if (val(d, "g-ex") && val(d, "g-ec")) contrib.push({ source: val(d, "g-ex"), cap: val(d, "g-ec") });
        const a = { type: "nightAllocate", contrib, assistant: val(d, "g-as") || null, fix: d.querySelector("#g-fix")?.value || undefined };
        const b = val(d, "g-boost");
        if (b) { const [kind, who] = b.split(":"); a.boost = { kind, friend: who === "leader" ? leader.pid : val(d, "g-as") }; }
        return a;
      }, { ok: "Allocate and pay", wire: (d) => {
        const fill = (srcId, capId) => { const p = P(val(d, srcId)); $(`#${capId}`, d).innerHTML = p ? capOpts(onRoute(clientCaps(p))) : ""; };
        const preview = () => {
          const tot = {};
          const add = (pid, capName, bonus) => { if (!pid || !capName) return; const p = P(pid); let v = (clientCaps(p)[capName] || 0) + bonus; if (at.suppress?.some((x) => (x.pid === pid || x.pid === "*") && x.cap === capName)) v = 0; tot[capName] = (tot[capName] || 0) + v; };
          const b = val(d, "g-boost") || "";
          add(leader.pid, val(d, "g-lc"), b.endsWith(":leader") ? 1 : 0);
          add(val(d, "g-as"), val(d, "g-ac"), b.endsWith(":assistant") ? 1 : 0);
          add(val(d, "g-ex"), val(d, "g-ec"), 0);
          const fx = d.querySelector("#g-fix")?.value;
          $("#g-prev", d).innerHTML = at.clauses.map((c) => { const ok = c.cap === fx || (tot[c.cap] || 0) >= c.need; return `<span class="${ok ? "met" : "gap"}">${chip(c.cap, c.need)} ${c.cap === fx ? "fixed" : `${tot[c.cap] || 0}/${c.need}`} ${ok ? "met" : "gap"}</span>`; }).join(" ");
        };
        $("#g-as", d).onchange = () => { fill("g-as", "g-ac"); preview(); };
        $("#g-ex", d).onchange = () => { fill("g-ex", "g-ec"); preview(); };
        for (const id of ["g-lc", "g-ac", "g-ec", "g-boost", "g-fix"]) d.querySelector(`#${id}`)?.addEventListener("change", preview);
        fill("g-as", "g-ac"); fill("g-ex", "g-ec"); preview();
      } });
    return dlg;
  }
  function dayDialog(act) {
    const seat = me.seat;
    const hand = (f) => myHand(f);
    const progSel = (f) => sel("g-prog", "Program", boardProgs(f).map((p) => opt(p.pid, `${nameOf(p)} · ${DATA.programmes[p.ref].positions[p.counters.dial].pos}`)).join(""));
    const D = (title, inner, collect, opts) => formDialog(title, `<p class="soft">Spends 1 Day action.</p>${inner}`, (d) => { const a = collect(d); return a && { type: "dayAct", act, ...a }; }, opts);
    const friends = Object.values(state.pieces).filter((p) => p?.kind === "friend");
    switch (act) {
      case "prepare": return D("Prepare a Night Plan", `${sel("g-card", "Plan", pieceOpts(hand((p) => /Night Plan/.test(typeOf(p)))))}${textBox("g-ct")}${progSel()}${priceField()}<p class="faint">It goes face down with a numbered marker. Its seat, place and price are public. Limit 3 prepared, unbound included.</p>`, (d) => withPrice(d, { card: val(d, "g-card"), pid: val(d, "g-prog") }), { wire: (d) => showText(d, "g-card", "g-ct") });
      case "reclaim": return D("Reclaim a prepared Plan", sel("g-card", "Plan", pieceOpts(Object.values(state.pieces).filter((p) => p && !p.hidden && p.owner === seat && p.kind === "card" && (/:plans$/.test(p.zone) || p.zone === `unbound:${seat}`)))), (d) => ({ card: val(d, "g-card") }));
      case "dayPlan": return D("Play a Day Plan", `${sel("g-card", "Day Plan", pieceOpts(hand((p) => typeOf(p) === "Day Plan")))}${textBox("g-ct")}${priceField()}<p class="faint">The table pays and discards it. Carry out its text by hand.</p>`, (d) => withPrice(d, { card: val(d, "g-card") }), { wire: (d) => showText(d, "g-card", "g-ct") });
      case "deploy": {
        const figs = Object.values(state.pieces).filter((p) => p && !p.hidden && progOfZone(p.zone) && (p.faceUp || p.revealed) && (["power", "specialist"].includes(p.kind) || (p.kind === "card" && typeOf(p) === "Power")));
        return D("Deploy", `${sel("g-card", "Card", pieceOpts(hand((p) => ["Tool", "Power", "Attachment"].includes(typeOf(p)))))}${textBox("g-ct")}${progSel()}${sel("g-host", "Host (attachments on a figure)", pieceOpts(figs, "(none)"))}${priceField()}<p class="faint">Tools go to the crew's home; fixtures to an empty fixture slot; attachments to their host.</p>`, (d) => withPrice(d, { card: val(d, "g-card"), pid: val(d, "g-prog"), host: val(d, "g-host") || null }), { wire: (d) => showText(d, "g-card", "g-ct") });
      }
      case "hire": {
        const hs = Object.values(state.pieces).filter((p) => p && !p.hidden && p.kind === "holding" && DATA.holdings[p.ref]?.owner === seat && (p.zone === "home:holdings" || progOfZone(p.zone)));
        return D("Ask a helper", `${sel("g-h", "Holding", pieceOpts(hs))}${textBox("g-ht")}${sel("g-cap", "Club Volunteer's capability (H18 only)", ALL_CAPS.map((c) => opt(c, c)).join(""))}${priceField()}`, (d) => withPrice(d, { holding: val(d, "g-h"), cap: val(d, "g-cap") }), { wire: (d) => showText(d, "g-h", "g-ht") });
      }
      case "lookIn": return lookInDialog(false);
      case "rest": return D("Rest", `<p>Pay 1 Supply: restore 1 effort to a friend, up to 3.</p>${sel("g-f", "Friend", pieceOpts(friends))}${priceField(1)}`, (d) => withPrice(d, { friend: val(d, "g-f") }));
      case "callOff": {
        const ts = Object.values(state.pieces).filter((p) => p && p.owner === "world" && (p.zone === "standby" || progOfZone(p.zone)) && (p.kind === "specialist" || p.kind === "helper" || p.hiddenKind === "specialist" || (p.kind === "card" && typeOf(p) === "Attachment")));
        return D("Clear Out", `<p>Pay 3 Supplies and 1 effort: remove a World specialist, helper or attachment anywhere, standby included.</p>${sel("g-f", "Friend paying effort", pieceOpts(friends.filter((f) => (f.counters.effort || 0) >= 1)))}${sel("g-t", "Target", pieceOpts(ts))}${priceField(3)}`, (d) => withPrice(d, { friend: val(d, "g-f"), target: val(d, "g-t") }));
      }
      case "steer": return D("Steer (once per Day)", `<p>Pay 1 Supply: move a live program above I back one position.</p>${progSel((p) => p.counters.dial > 0)}${priceField(1)}`, (d) => withPrice(d, { pid: val(d, "g-prog") }));
      case "introduce": return D("Introduce", `<p>Pay 1 Supply: bring one of the next two programs in the listings in at I and resolve its arrivals.</p>${sel("g-prog", "Program", zoneArr("queue").slice(0, 2).map((pid) => opt(pid, nameOf(P(pid)))).join(""))}${priceField(1)}`, (d) => withPrice(d, { pid: val(d, "g-prog") }));
      case "reroute": {
        const ps = Object.values(state.pieces).filter((p) => p && p.owner === "world" && (p.zone === "standby" || progOfZone(p.zone)) && (["power", "specialist"].includes(p.kind) || ["power", "specialist"].includes(p.hiddenKind) || typeOf(p) === "Power"));
        return D("Reroute", `<p>Pay the directory move price: move a fixture or specialist to another live program with space.</p>${sel("g-pc", "Piece", pieceOpts(ps))}${progSel()}${priceField()}`, (d) => withPrice(d, { piece: val(d, "g-pc"), pid: val(d, "g-prog") }));
      }
      case "contain": case "demobilise": {
        const ps = Object.values(state.pieces).filter((p) => p && p.owner === "world" && (p.kind === "power" || typeOf(p) === "Power") && (p.zone === "standby" || progOfZone(p.zone)));
        return D(act === "contain" ? "Contain" : "Stand Down", `<p>Pay 1 Supply: ${act === "contain" ? "reduce one fixture's Strain by up to 2, even in standby" : "remove one of your fixtures at zero Strain"}.</p>${sel("g-pc", "Fixture", pieceOpts(ps))}${priceField(1)}`, (d) => withPrice(d, { piece: val(d, "g-pc") }));
      }
      case "recruit": return D("Call In", `<p>Pay 2 Supplies: a listed specialist at a program with a World holding and a support vacancy.</p>${sel("g-ref", "Specialist", Object.values(DATA.specialists).map((x) => opt(x.id, `${x.id} ${x.name} (${x.faction})`)).join(""))}${progSel()}<label class="chk"><input type="checkbox" id="g-fd"> Enter face down</label>${priceField(2)}`, (d) => withPrice(d, { ref: val(d, "g-ref"), pid: val(d, "g-prog"), faceDown: $("#g-fd", d).checked }));
      case "seal": return D("Seal", `<p>Free. Shut route A or B on one stage; the other route must be open now. One seal per stage. Each seal adds 1 to the crew's Secure award.</p>${progSel()}${sel("g-st", "Stage", ["Approach", "Undertaking", "Securing"].map((x) => opt(x, x)).join(""))}${sel("g-rt", "Route to shut", opt("A", "A") + opt("B", "B"))}`, (d) => ({ pid: val(d, "g-prog"), stage: val(d, "g-st"), route: val(d, "g-rt") }));
    }
  }
  function ruleDialog(violations, action) {
    const dlg = document.createElement("dialog");
    dlg.className = "gdlg rule";
    dlg.innerHTML = `<form method="dialog"><h3>The rules say no</h3><ul>${violations.map((v) => `<li>${esc(v)}</li>`).join("")}</ul><p class="soft">If a card or ruling allows it, you can do it anyway. The log marks it as an override so the playtest can see where the rules and the table disagree.</p><div class="buttons"><button value="cancel">Cancel</button><button value="ok">Do it anyway</button></div></form>`;
    document.body.appendChild(dlg);
    dlg.addEventListener("close", () => { if (dlg.returnValue === "ok") send({ ...action, override: true }); dlg.remove(); });
    dlg.showModal();
  }

  // ---------- spawn dialog ----------
  function spawnDialog() {
    const dlg = document.createElement("dialog");
    const opts = (obj, f) => Object.values(obj).map((x) => `<option value="${x.id}">${x.id} ${esc(f(x))}</option>`).join("");
    const zones = ["standby", "home:tools", "home:helpers", "home:holdings", ...zoneArr("board").flatMap((pid) => ["power", "holding", "support", "attach"].map((s) => `p:${pid}:${s}`))];
    dlg.innerHTML = `<form method="dialog"><h3>Add a piece</h3>
      <label>Type <select id="sp-kind"><option value="specialist">Station specialist (S)</option><option value="power">Fixture token (X / W)</option><option value="helper">Helper (from a holding)</option><option value="holding">Holding (H)</option><option value="marker">Plain marker</option></select></label>
      <label id="sp-ref-l">Which <select id="sp-ref"></select></label>
      <label id="sp-cap-l" hidden>Capability (H18 Club Volunteer) <input id="sp-cap" placeholder="for example Voice 1"></label>
      <label id="sp-label-l" hidden>Marker label <input id="sp-label" placeholder="for example Rigging gang count" maxlength="40"></label>
      <label>Where <select id="sp-zone">${zones.map((z) => `<option value="${esc(z)}" ${z === lastZone ? "selected" : ""}>${esc(zoneLabel(z))}</option>`).join("")}</select></label>
      <label><input type="checkbox" id="sp-down" style="width:auto"> Face down (identity only visible to the owner)</label>
      <label><input type="checkbox" id="sp-temp" style="width:auto"> Temporary holding</label>
      <div class="buttons"><button value="cancel">Cancel</button><button class="primary" value="ok" id="sp-ok">Add</button></div></form>`;
    document.body.appendChild(dlg);
    const kind = $("#sp-kind", dlg), ref = $("#sp-ref", dlg);
    const fill = () => {
      const k = kind.value;
      ref.innerHTML = k === "specialist" ? opts(DATA.specialists, (x) => `${x.name} (${x.faction})`) : k === "power" ? opts(DATA.powers, (x) => `${x.name} (${x.faction})`) : k === "helper" ? opts(DATA.holdings, (x) => `${x.helper} — from ${x.name}`) : k === "holding" ? opts(DATA.holdings, (x) => `${x.name} (${x.owner})`) : "";
      $("#sp-ref-l", dlg).hidden = k === "marker"; $("#sp-label-l", dlg).hidden = k !== "marker";
      $("#sp-cap-l", dlg).hidden = !(k === "helper" && ref.value === "H18");
    };
    ref.onchange = () => { $("#sp-cap-l", dlg).hidden = !(kind.value === "helper" && ref.value === "H18"); };
    kind.onchange = fill; fill();
    dlg.addEventListener("close", () => {
      if (dlg.returnValue === "ok") send({ type: "spawn", kind: kind.value, ref: ref.value, to: $("#sp-zone", dlg).value, faceUp: !$("#sp-down", dlg).checked, temp: $("#sp-temp", dlg).checked, cap: $("#sp-cap", dlg).value, label: $("#sp-label", dlg).value });
      dlg.remove();
    });
    dlg.showModal();
  }
  function endDialog() {
    const dlg = document.createElement("dialog");
    const sc = state.players;
    const guess = sc.crew.score > sc.world.score ? "crew" : sc.world.score > sc.crew.score ? "world" : "draw";
    dlg.innerHTML = `<form method="dialog"><h3>End the game</h3><p class="soft">Scores now: Crew ${sc.crew.score}, World ${sc.world.score}, cycle ${state.meta.cycle}.</p>
      <label>Result <select id="en-w"><option value="crew" ${guess === "crew" ? "selected" : ""}>Crew wins</option><option value="world" ${guess === "world" ? "selected" : ""}>World wins</option><option value="draw" ${guess === "draw" ? "selected" : ""}>Draw</option><option value="">Abandoned / no result</option></select></label>
      <label>How it ended <select id="en-r"><option>Reached 10 points</option><option>End of cycle 10</option><option>Surrender</option><option>Stopped early</option></select></label>
      <div class="buttons"><button value="cancel">Cancel</button><button class="primary" value="ok">End game</button></div></form>`;
    document.body.appendChild(dlg);
    dlg.addEventListener("close", () => { if (dlg.returnValue === "ok") send({ type: "endGame", winner: $("#en-w", dlg).value, reason: $("#en-r", dlg).value }); dlg.remove(); });
    dlg.showModal();
  }
  // A program's ending from the book, shown to both seats when it departs Secured, Salvaged or aired.
  const OUTCOME_ENDING = { Secured: "Secure", Salvaged: "Salvage", Concluded: "Airs" };
  function endingHtml(p) {
    const k = OUTCOME_ENDING[p.outcome], list = k && DATA.yearsLater?.endings?.[p.ref]?.[k];
    if (!list?.length) return "";
    const prose = (t) => esc(t).replace(/\*([^*]+)\*/g, "<em>$1</em>");
    return list.map((x) => `<p class="yl-text">${x.label ? `<b class="faint" style="font-family:Atkinson,system-ui;font-size:12px">${esc(x.label)}.</b> ` : ""}${prose(x.text)}</p>`).join("") + (list.length > 1 ? `<p class="faint" style="font-size:12px">Read the one that fits what was conceded.</p>` : "");
  }
  const seenKey = () => `tows:${roomId}:${state.gameId}:endings`;
  function seenEndings() {
    let v = null; try { v = JSON.parse(store.get(seenKey()) || "null"); } catch {}
    if (!Array.isArray(v)) { v = zoneArr("resolved").filter((pid) => P(pid)?.outcome); store.set(seenKey(), JSON.stringify(v)); } // joining late: start from now
    return v;
  }
  function endingsSection() {
    if (!DATA.yearsLater?.endings || state.meta.phase === "Setup") return "";
    const seen = seenEndings();
    const fresh = zoneArr("resolved").map(P).filter((p) => p && /^P\d\d$/.test(p.ref || "") && OUTCOME_ENDING[p.outcome] && !seen.includes(p.pid)).reverse();
    if (!fresh.length) return "";
    const word = { Secured: "Secured", Salvaged: "Salvaged", Concluded: "Aired" };
    return `<section class="section endings">${fresh.map((p) => `<div class="ending-card ${p.outcome === "Concluded" ? "world" : "crew"}"><div class="yl-head"><b><span class="mono">${p.ref}</span> ${esc(DATA.programmes[p.ref].name)} · ${word[p.outcome]}</b><button class="small" data-act="seenEnding" data-pid="${p.pid}">Done reading</button></div>${endingHtml(p)}</div>`).join("")}</section>`;
  }
  // After the final score: the rulebook's prompts, then the Years later reading dealt from what this match did.
  // The table picks the lines (programs that aired, in the order they aired; the win section), so nobody adds anything up.
  function yearsLaterHtml() {
    const Y = DATA.yearsLater, e = state.meta.ended || {};
    const prose = (t) => esc(t).replace(/\*([^*]+)\*/g, "<em>$1</em>");
    const gone = zoneArr("resolved").map(P).filter((p) => p && /^P\d\d$/.test(p.ref || ""));
    const aired = gone.filter((p) => p.outcome === "Concluded");
    const secured = gone.filter((p) => p.outcome === "Secured");
    const name = (p) => `<span class="mono">${p.ref}</span> ${esc(DATA.programmes[p.ref].name)}`;
    const skip = `<button type="button" class="small yl-skip" data-yl="skip">Skip</button>`;
    const line = (head, text, extra = "") => `<div class="yl-line"><div class="yl-head"><b>${head}</b>${skip}</div><p class="yl-text">${prose(text)}</p>${extra}</div>`;
    const winPrompt = e.winner === "crew" ? Y.prompts.crew : e.winner === "world" ? Y.prompts.world : e.winner === "draw" ? Y.prompts.draw : "";
    let h = `<h3>After the final score</h3><p>${prose(Y.prompts.after)}</p>${winPrompt ? `<p><b>${e.winner === "draw" ? "A draw." : cap(e.winner) + " victory."}</b> ${prose(winPrompt)}</p>` : ""}`;
    h += `<h3 style="margin-top:18px">Years later</h3><p class="faint">${prose(Y.intro[0].replace(/^Read on after[^.]*\.\s*/, ""))} ${prose(Y.intro[2] || "")}</p>`;
    h += aired.length ? `<p class="faint">The line for each program that aired, in the order it aired.</p>` + aired.map((p) => {
      const coda = Y.codas[p.ref];
      return line(name(p), Y.lines[p.ref] || "", coda ? `<details class="yl-coda"><summary>Read the coda instead, only if both players want it</summary><p class="faint">${prose(coda.when)}</p><p class="yl-text">${prose(coda.text)}</p></details>` : "");
    }).join("") : `<p class="faint">No program aired this match, so there are no program lines.</p>`;
    if (e.winner === "world" && (e.scores?.world || 0) >= 10) {
      h += `<h3 style="margin-top:18px">The World won</h3><p>${prose(Y.worldWin.intro)}</p><div class="yl-glimpses">${Y.worldWin.glimpses.map((g) => `<details><summary>${esc(g.title)}</summary><p class="yl-text">${prose(g.text)}</p></details>`).join("")}</div>`;
    } else if (e.winner === "crew") {
      const kept = secured.filter((p) => Y.crewWin.kept[p.ref]);
      h += `<h3 style="margin-top:18px">The Crew won</h3><p>${prose(Y.crewWin.intro)}</p>${kept.length ? `<p class="faint">What 47 kept, for each of these programs the Crew Secured.</p>` + kept.map((p) => line(name(p), Y.crewWin.kept[p.ref])).join("") : ""}${line("The Handover", Y.crewWin.handover.join("\n\n"))}`;
    }
    return h;
  }
  function yearsLaterDialog() {
    const dlg = document.createElement("dialog");
    dlg.className = "yl";
    dlg.innerHTML = `<form method="dialog">${yearsLaterHtml()}<div class="buttons"><button class="primary" value="ok">Close</button></div></form>`;
    dlg.addEventListener("click", (ev) => {
      const b = ev.target.closest("[data-yl=skip]"); if (!b) return;
      const l = b.closest(".yl-line"); const on = !l.classList.contains("skipped");
      l.classList.toggle("skipped", on); b.textContent = on ? "Read it" : "Skip";
    });
    document.body.appendChild(dlg);
    dlg.addEventListener("close", () => dlg.remove());
    dlg.showModal();
  }
  function surveyDialog() {
    const dlg = document.createElement("dialog");
    const scale = (id, lo, hi) => `<select id="${id}"><option value="">—</option>${[1, 2, 3, 4, 5].map((n) => `<option>${n}</option>`).join("")}</select><span class="faint" style="font-size:11px">1 ${lo} · 5 ${hi}</span>`;
    dlg.innerHTML = `<form method="dialog"><h3>Two-minute survey (${esc(cap(me.seat))})</h3>
      <label>How much did you enjoy it? ${scale("sv-fun", "not at all", "a lot")}</label>
      <label>How clear were the rules while playing? ${scale("sv-clarity", "lost", "clear")}</label>
      <label>The game's length felt… <select id="sv-length"><option value="">—</option><option>too short</option><option>about right</option><option>too long</option></select></label>
      <label>What confused you most?<textarea id="sv-confusing" rows="2"></textarea></label>
      <label>A moment you'll remember?<textarea id="sv-memorable" rows="2"></textarea></label>
      <label>Anything else for the designer?<textarea id="sv-other" rows="2"></textarea></label>
      <div class="buttons"><button value="cancel">Later</button><button class="primary" value="ok">Send</button></div></form>`;
    document.body.appendChild(dlg);
    dlg.addEventListener("close", () => {
      if (dlg.returnValue === "ok") send({ type: "survey", answers: Object.fromEntries(["fun", "clarity", "length", "confusing", "memorable", "other"].map((k) => [k, $("#sv-" + k, dlg).value])) });
      dlg.remove();
    });
    dlg.showModal();
  }

  // ---------- events ----------
  function wire(app) {
    app.querySelectorAll("[data-pid][draggable]").forEach((el) => {
      el.addEventListener("dragstart", (e) => { dragPid = el.dataset.pid; e.dataTransfer.setData("text/plain", dragPid); e.dataTransfer.effectAllowed = "move"; });
      el.addEventListener("dragend", () => { dragPid = null; });
    });
    app.querySelectorAll(".zone").forEach((z) => {
      if (selected) z.classList.add("targetable");
      z.addEventListener("dragover", (e) => { e.preventDefault(); z.classList.add("drop-ok"); });
      z.addEventListener("dragleave", () => z.classList.remove("drop-ok"));
      z.addEventListener("drop", (e) => {
        e.preventDefault(); e.stopPropagation(); z.classList.remove("drop-ok");
        const pid = e.dataTransfer.getData("text/plain") || dragPid;
        if (pid) moveTo(pid, z.dataset.zone);
      });
    });
    app.addEventListener("click", onClick);
    app.querySelectorAll("select[data-act=host]").forEach((s) => (s.onchange = () => send({ type: "host", pid: s.dataset.pid, host: s.value || null })));
    const dep = $("#dep-outcome", app);
    if (dep) dep.onchange = () => { const pts = suggestPoints(P(dep.dataset.pid), dep.value); $("#dep-crew").value = pts.crew; $("#dep-world").value = pts.world; };
    app.querySelectorAll("select[data-act=seal]").forEach((s) => (s.onchange = () => send({ type: "seal", pid: s.dataset.pid, stage: s.dataset.stage, route: s.value || null })));
  }
  // Hover preview: the whole card or slip, so a piece on the board can be read without selecting it.
  function peekHtml(p) {
    const i = info(p);
    if (!i) return "";
    const owner = p.owner || (p.kind === "programme" ? "" : "");
    let body = "";
    if (p.kind === "card") body = `<div class="pk-type">${esc(i.type)} · ${i.cost} Supplies</div><div class="pk-text">${richText(i.text)}</div>${i.fiction ? `<div class="pk-lore">${esc(i.fiction)}</div>` : ""}`;
    else if (p.kind === "programme") { const row = i.positions[p.counters.dial]; body = `<div class="pk-type">${i.size} · ${esc(deskLine(i))} · at ${row.pos}</div>${STAGES.map((st) => `<div class="pk-stage"><b>${st}</b>${routeHtml(p, i, row, st)}</div>`).join("")}<div class="pk-lore">${esc(i.story)}</div>`; }
    else if (p.kind === "friend") body = `<div class="pk-text">${capChips(i.caps)}</div><div class="pk-lore">${esc(i.text)}</div>`;
    else body = `${i.faction ? `<div class="pk-type">${esc(deskLine(i))}</div>` : ""}<div class="pk-text">${richText(pieceText(p))}</div>`;
    return `<div class="pk-band ${owner}"><span class="mono">${esc(p.ref || "")}</span> ${esc(nameOf(p))}</div><div class="pk-body">${body}${!p.faceUp && p.kind !== "programme" && p.kind !== "friend" ? '<div class="state-word">face down: only its owner sees this</div>' : ""}</div>`;
  }
  let peekFor = null;
  document.addEventListener("mouseover", (e) => {
    const el = e.target.closest?.("[data-pid]");
    const peek = $("#peek");
    if (!peek) return;
    if (!el || !state || el.closest(".side") || el.closest("dialog") || el.classList.contains("prog-head")) { peek.hidden = true; peekFor = null; return; }
    if (el.dataset.pid === peekFor) return;
    const p = P(el.dataset.pid);
    const html = p && !p.hidden && !(p.kind === "card" && el.closest(".hand-zone")) ? peekHtml(p) : "";
    if (!html) { peek.hidden = true; peekFor = null; return; }
    peekFor = el.dataset.pid; peek.innerHTML = html; peek.hidden = false;
    const r = el.getBoundingClientRect(), w = peek.offsetWidth, h = peek.offsetHeight;
    let x = r.right + 8, y = r.top;
    if (x + w > innerWidth - 8) x = Math.max(8, r.left - w - 8);
    if (y + h > innerHeight - 8) y = Math.max(8, innerHeight - h - 8);
    peek.style.left = x + "px"; peek.style.top = y + "px";
  });
  document.addEventListener("scroll", () => { const pk = $("#peek"); if (pk) pk.hidden = true; peekFor = null; }, true);
  function moveTo(pid, z) {
    const p = P(pid);
    if (!p || !z || z === p.zone) return;
    lastZone = z;
    if (z.startsWith("decktop:")) return send({ type: "move", pid, to: `deck:${z.slice(8)}`, index: 0 });
    if (p.kind === "programme" && !["board", "queue", "resolved"].includes(z)) return toast("Programs go on the board, the listings or the resolved pile.");
    if (p.kind !== "programme" && (z === "board" || z === "queue")) return toast("Drop it on one of the programme's zones instead.");
    send({ type: "move", pid, to: z });
  }
  function onClick(e) {
    const t = e.target.closest("[data-act],[data-tab],[data-pid],.zone");
    if (!t) return;
    if (t.dataset.tab) { sideTab = t.dataset.tab; return render(); }
    const act = t.dataset.act;
    if (!act && t.dataset.pid) {
      e.stopPropagation();
      selected = selected === t.dataset.pid ? null : t.dataset.pid;
      sideTab = "piece";
      return render();
    }
    if (!act && t.classList.contains("zone")) {
      lastZone = t.dataset.zone;
      if (selected) { const s = selected; selected = null; moveTo(s, t.dataset.zone); render(); }
      return;
    }
    const pid = t.dataset.pid, d = +t.dataset.d;
    switch (act) {
      case "player": return send({ type: "player", seat: t.dataset.seat, key: t.dataset.key, delta: d });
      case "cycle": return send({ type: "phase", cycle: state.meta.cycle + d });
      case "phase": return send({ type: "phase", phase: t.dataset.phase, auto: true });
      case "nextPhase": {
        const i = PHASES.indexOf(state.meta.phase);
        if (i < 0 || i === PHASES.length - 1) return send({ type: "phase", phase: "Dawn", cycle: state.meta.cycle + (i < 0 ? 0 : 1), auto: true });
        return send({ type: "phase", phase: PHASES[i + 1], auto: true });
      }
      case "departNow": { const p = P(pid), oc = p.counters.salvaging ? "Salvaged" : "Secured"; return confirmSend(`Depart ${DATA.programmes[p.ref].name} as ${oc}${oc === "Secured" ? ` for ${suggestPoints(p, oc).crew} crew point(s)` : ""}? Friends go home and World pieces go to standby.`, { type: "depart", pid, outcome: oc, points: suggestPoints(p, oc) }); }
      case "dawn": return send({ type: "dawnUpkeep" });
      case "advanceAll": return confirmSend("Advance every live program one position and resolve arrivals?", { type: "advanceAll" });
      case "spawn": return spawnDialog();
      case "undo": return send({ type: "undo" });
      case "g": return send(JSON.parse(t.dataset.g));
      case "gd": return openGuided(t.dataset.gd, JSON.parse(t.dataset.x || "{}"));
      case "runAftermath": return send({ type: "aftermath", sacrifice: [...document.querySelectorAll(".bump:checked")].map((i) => i.value) });
      case "rulesToggle": return confirmSend(G() ? "Turn rule checks off? The table becomes a free sandbox again." : "Turn rule checks on? The table will refuse moves that break a rule (you can still force one).", { type: "setRules", mode: G() ? "free" : "guided" });
      case "feedfilter": feedFilter = t.dataset.v; return render();
      case "guide": guidePref = guideIsOpen() ? "0" : "1"; store.set("tows:guide", guidePref); return render();
      case "dock": dockOpen = !dockOpen; store.set("tows:dock", dockOpen ? "1" : "0"); return render();
      case "end": return endDialog();
      case "survey": return surveyDialog();
      case "yearsLater": return yearsLaterDialog();
      case "seenEnding": { const v = seenEndings(); v.push(t.dataset.pid); store.set(seenKey(), JSON.stringify(v)); return render(); }
      case "chime": { store.set("tows:chime", chimeOn() ? "off" : "on"); if (chimeOn()) chime(true); return render(); }
      case "reopen": return send({ type: "reopen" });
      case "newgame": return confirmSend("Start a new game at this table? The current game's log is kept.", { type: "setup", options: {} });
      case "setup": { const guidedOn = $("#rules")?.checked !== false; return send({ type: "setup", options: { faceUpStation: !!$("#faceup")?.checked, bumpBooksFinale: !!$("#bumpfinale")?.checked, rules: guidedOn ? "guided" : "free", prelude: guidedOn && !!$("#prelude")?.checked } }); }
      case "dial": return send({ type: "counter", pid, key: "dial", delta: d, arrivals: d > 0 });
      case "dialNoArr": return send({ type: "counter", pid, key: "dial", delta: 1 });
      case "stage": return send({ type: "counter", pid, key: "stage", delta: d });
      case "arrive": return send({ type: "arrive", pid });
      case "select": selected = pid; sideTab = "piece"; return render();
      case "deselect": selected = null; return render();
      case "ctr": return send({ type: "counter", pid, key: t.dataset.key, delta: d });
      case "set": return send({ type: "counter", pid, key: t.dataset.key, value: +t.dataset.v });
      case "flip": return send({ type: "flip", pid });
      case "reveal": return send({ type: "reveal", pid });
      case "remove": selected = null; return send({ type: "remove", pid });
      case "quick": return moveTo(pid, t.dataset.to);
      case "moveto": return moveTo(pid, $("#moveto").value);
      case "draw": return send({ type: "draw", seat: t.dataset.seat, n: 1 });
      case "shuffle": return send({ type: "shuffle", zone: t.dataset.zone });
      case "depart": return send({ type: "depart", pid, outcome: $("#dep-outcome").value, points: { crew: +$("#dep-crew").value || 0, world: +$("#dep-world").value || 0 } });
      case "note": {
        const ta = $("#note"); const text = ta.value.trim(); if (!text) return toast("Write something first.");
        send({ type: "note", text, tag: $("#notetag").value || null }); ta.value = ""; sideTab = "log"; toast("Added to the log. Thank you."); return;
      }
    }
  }
  function confirmSend(q, action) {
    const dlg = document.createElement("dialog");
    dlg.innerHTML = `<form method="dialog"><p>${esc(q)}</p><div class="buttons"><button value="cancel">Cancel</button><button class="primary" value="ok">Yes</button></div></form>`;
    document.body.appendChild(dlg);
    dlg.addEventListener("close", () => { if (dlg.returnValue === "ok") send(action); dlg.remove(); });
    dlg.showModal();
  }
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && selected) { selected = null; render(); } });

  fetch("data/cards.json").then((r) => r.json()).then((d) => {
    DATA = d;
    const seat = store.get(`tows:${roomId}:seat`), name = store.get("tows:name");
    if (roomId && seat && name && store.get(`tows:${roomId}:token:${seat}`)) { me = { seat, name }; connect(); }
    else lobby();
  });
})();
