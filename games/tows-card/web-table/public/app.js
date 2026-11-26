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
  const FAT = ["none", "new", "old"];
  const params = new URLSearchParams(location.search);
  const roomId = params.get("room");

  let DATA = null, ws = null, state = null, feed = [], me = { seat: null, name: "" };
  let selected = null; // pid
  let sideTab = "piece";
  let lastZone = "standby";
  let dragPid = null;
  let renderedFor = null; // the piece the side panel currently shows
  let retry = 0;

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
  function kindLabel(p) {
    if (p.hidden) return p.hiddenKind === "card" ? "card" : "hidden";
    if (p.kind === "card") return info(p)?.type || "card";
    return p.kind;
  }
  function pieceText(p) {
    const i = info(p);
    if (!i) return "";
    if (p.kind === "card") return i.text;
    if (p.kind === "friend") return i.caps;
    if (p.kind === "power") return `Intervention: ${i.intervention} · Drive: ${i.drive} · Anchor: ${i.anchor}`;
    if (p.kind === "specialist") return `${i.effect} · Pay ${i.pay}, move ${i.move} · Anchor: ${i.anchor}`;
    if (p.kind === "holding") return `Hire ${i.hire}: ${i.helper}${i.helperText ? " (" + i.helperText + ")" : ""}`;
    if (p.kind === "helper") return i.owner === "crew" ? i.helperText : `World helper: raises one existing stage clause by 1${i.helperText ? ". " + i.helperText : ""}`;
    return "";
  }
  function zoneLabel(z) {
    const m = /^p:([^:]+):(\w+)$/.exec(z);
    if (m) return `${nameOf(P(m[1]))} › ${m[2]}`;
    return ({
      standby: "Standby", queue: "Queue", resolved: "Resolved pile", board: "Live board", boxed: "Put away",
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
        <p>A shared online table for two players. Nothing is enforced: you move the cards and counters, your opponent sees it live, and every move is logged for the playtest.</p>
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
        <button data-s="world" class="${seat === "world" ? "primary" : ""}" aria-pressed="${seat === "world"}">World<br><span class="faint">Channel 47</span></button>
        <button data-s="spectator" aria-pressed="${seat === "spectator"}">Watch<br><span class="faint">no hand</span></button>
      </div>
      <button class="primary" id="go">Sit down</button></div>`;
    $("#cp").onclick = () => { navigator.clipboard?.writeText(link); toast("Link copied"); };
    app.querySelectorAll(".seat-pick button").forEach((b) => (b.onclick = () => {
      seat = b.dataset.s;
      app.querySelectorAll(".seat-pick button").forEach((x) => { x.setAttribute("aria-pressed", x === b); x.className = x === b ? (seat === "crew" ? "crew" : "primary") : ""; });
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
      else if (msg.type === "state") { state = msg.state; feed = msg.feed; render(); }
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

  // ---------- rendering ----------
  function render() {
    if (!state) return;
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
      ${queueSection()}
      <section class="section"><h2>Live programmes <span class="faint">${zoneArr("board").length} on the board · drop a queued programme here to bring it in</span></h2>
        <div class="zone board" data-zone="board">${zoneArr("board").map(progCard).join("")}</div></section>
      <section class="section"><h2>Standby <span class="faint">World pieces waiting, abilities inactive</span></h2>${zoneHtml("standby", "")}</section>
      ${homeSection()}
      ${handsSection(mine, opp)}`}
      </div><aside class="side">${sidePanel()}</aside></div>`;
    wire(app);
    for (const f of fields) {
      const el = document.getElementById(f.id);
      if (!el || (fieldsFor !== selected && !["note", "notetag"].includes(f.id))) continue;
      el.value = f.value;
      if (f.focus) { el.focus(); if (f.start != null && el.setSelectionRange) try { el.setSelectionRange(f.start, f.end); } catch {} }
    }
    renderedFor = selected;
    window.scrollTo(0, scrollY);
    const fb = $(".side-body");
    if (fb && sideTab === "log" && atBottom) fb.scrollTop = fb.scrollHeight;
  }

  function tracker(seat, key, label, max) {
    const v = state.players[seat][key];
    const can = me.seat === "crew" || me.seat === "world";
    return `<span class="tracker" title="${esc(label)}">${esc(label)} ${can ? `<button class="small" data-act="player" data-seat="${seat}" data-key="${key}" data-d="-1" aria-label="${esc(label)} down">−</button>` : ""}<b>${v}${max ? "" : ""}</b>${can ? `<button class="small" data-act="player" data-seat="${seat}" data-key="${key}" data-d="1" aria-label="${esc(label)} up">+</button>` : ""}</span>`;
  }
  function topbar() {
    const s = state.seats;
    const seatLine = (k) => `<span class="who">${cap(k)}</span> <span class="dot ${s[k]?.connected ? "on" : ""}"></span> <span class="soft">${esc(s[k]?.name || "empty")}${me.seat === k ? " (you)" : ""}</span>`;
    const first = state.meta.cycle % 2 === 1 ? "World" : "Crew";
    return `<div class="topbar">
      <span class="title">CH 47 · ${esc(state.roomId)}</span>
      <span class="tracker">Cycle <button class="small" data-act="cycle" data-d="-1" aria-label="Cycle down">−</button><b>${state.meta.cycle}</b><button class="small" data-act="cycle" data-d="1" aria-label="Cycle up">+</button></span>
      <span class="phase" role="group" aria-label="Phase">${PHASES.map((ph) => `<button class="small" data-act="phase" data-phase="${ph}" aria-pressed="${state.meta.phase === ph}">${ph}</button>`).join("")}</span>
      <span class="faint">${first} acts first this cycle</span>
      <span style="flex:1"></span>
      <button class="small" data-act="dawn" title="Reset uses, Drives, Steer and Stun; turn Fatigue old; raise effort; +3 Supplies each; draw 1 each; 4 Day actions each">Dawn upkeep</button>
      <button class="small" data-act="advanceAll" title="Move every live programme one position, with arrivals, in creation order">Advance all</button>
      <button class="small" data-act="clearOld" title="Aftermath step 8">Clear old Fatigue</button>
      <button class="small" data-act="spawn">Add piece</button>
      <button class="small" data-act="undo">Undo my last</button>
      <button class="small" data-act="end">End game</button>
    </div>
    <div class="row" style="margin-bottom:6px">
      <div class="seatbox crew">${seatLine("crew")} ${tracker("crew", "score", "Score")} ${tracker("crew", "supplies", "Supplies")} ${tracker("crew", "signal", "Signal reserve")} ${tracker("crew", "dayActions", "Day actions")} ${tracker("crew", "cues", "Cues")}</div>
      <div class="seatbox world">${seatLine("world")} ${tracker("world", "score", "Score")} ${tracker("world", "supplies", "Supplies")} ${tracker("world", "dayActions", "Day actions")} ${tracker("world", "responses", "Responses")} ${tracker("world", "steer", "Steer used")}</div>
    </div>`;
  }
  function endedBanner() {
    const e = state.meta.ended;
    const token = me.seat ? store.get(`tows:${roomId}:token:${me.seat}`) : "";
    const done = state.surveyDone?.includes(me.seat);
    return `<div class="ended-banner">Game over: ${e.winner === "draw" ? "a draw" : e.winner ? cap(e.winner) + " wins" : "no result"} · Crew ${e.scores.crew} – World ${e.scores.world} · cycle ${e.cycle}
      ${me.seat === "crew" || me.seat === "world" ? `<a href="/api/log/${esc(roomId)}?token=${esc(token)}" style="color:inherit">Download the full game log</a>
      ${done ? "<span>Thanks for the survey</span>" : `<button class="small" data-act="survey">Two-minute survey</button>`}` : ""}
      <button class="small" data-act="reopen">Reopen</button><button class="small" data-act="newgame">New game</button></div>`;
  }
  function setupPanel() {
    return `<section class="section" style="max-width:640px"><h2>Set up a game</h2>
      <p class="soft">This deals the opening board from the playtest rules: five shuffled minor programmes at I, II, III, I, II with their arrivals; 13 more in the public queue and 12 put away; The Archivist at the second programme; H14 Loading-Door Rota and all six friends at the crew's home; 5 Supplies each, 2 signal reserve, five cards each. The World then adds its three free specialists with <b>Add piece</b>.</p>
      <label><input type="checkbox" id="faceup"> Playtest variant: face-up station personnel</label>
      <p><button class="primary" data-act="setup">Deal the opening board</button></p>
      <p class="faint">Both players should be seated first. Either player can deal.</p></section>`;
  }
  function queueSection() {
    const q = zoneArr("queue");
    return `<section class="section"><h2>Queue <span class="faint">${q.length} public · ${zoneCount("boxed")} put away · ${zoneCount("resolved")} resolved</span></h2>
      <div class="zone queue" data-zone="queue">${q.map((pid, i) => { const p = P(pid); const d = DATA.programmes[p.ref]; return `<div class="qcard ${selected === pid ? "selected" : ""}" data-pid="${pid}" draggable="true"><span class="pos">#${i + 1} · ${d.size} · ${d.id}</span><span class="n">${esc(d.name)}</span><span class="faint">Secure ${d.securePoints} · World ${d.worldPoints} · final ${d.final}</span></div>`; }).join("")}</div>
      <details style="margin-top:4px"><summary class="faint">Resolved pile</summary>${zoneHtml("resolved", "")}</details></section>`;
  }
  function routeHtml(p, prog, row, stage) {
    const seal = p.seals?.[stage];
    return row.stages[stage].map((r) => {
      const closed = seal ? seal === r.route : row.tight && r.closedWhenTight;
      const forcedOpen = row.tight && r.closedWhenTight && seal && seal !== r.route;
      return `<span class="route ${closed ? "closed" : ""}">${r.hard ? '<span class="hard" title="hard route">◆</span>' : "&nbsp;&nbsp;"} ${r.route}: ${esc(r.req)}${seal === r.route ? ' <span class="sealed">SEALED</span>' : ""}${forcedOpen ? ' <span class="faint">(open: other sealed)</span>' : ""}</span>`;
    }).join("");
  }
  function progCard(pid) {
    const p = P(pid), prog = DATA.programmes[p.ref], c = p.counters;
    const row = prog.positions[c.dial];
    const slot = (name, cls, capN) => zoneHtml(`p:${pid}:${name}`, cls, name, capN);
    return `<div class="prog ${selected === pid ? "selected" : ""}">
      <div class="prog-head piece-handle" data-pid="${pid}" draggable="true"><h3>${esc(prog.name)}</h3><span class="dial d${c.dial}" title="Dial position">${row.pos}</span></div>
      <div class="prog-meta"><span>${prog.id} · ${prog.size}</span><span>final ${prog.final}</span><span>Hold ${prog.hold || "none"}${c.holdPaid ? " (paid)" : ""}</span><span>Secure ${prog.securePoints}</span><span>World ${prog.worldPoints}</span>${row.tight ? '<span class="tight">TIGHT</span>' : ""}${c.salvaging ? '<span class="tight">SALVAGING</span>' : ""}<span>#${c.creation ?? "?"}</span></div>
      <div class="stages">${STAGES.map((st, i) => `<div class="stage ${c.stage === i ? "current" : c.stage > i ? "cleared" : ""}"><div class="sn"><span>${st}</span>${c.stage > i ? "<span>cleared</span>" : c.stage === i ? "<span>current</span>" : ""}</div>${routeHtml(p, prog, row, st)}</div>`).join("")}</div>
      ${row.effect ? `<div class="panel-effect">${esc(row.effect)}</div>` : ""}
      <div class="prog-markers">${c.notes ? `<span class="badge">Notes ${c.notes}</span>` : ""}
        <button class="small" data-act="dial" data-pid="${pid}" data-d="-1" aria-label="Dial back">◀</button><button class="small" data-act="dial" data-pid="${pid}" data-d="1" aria-label="Dial forward with arrivals">▶</button>
        <button class="small" data-act="stage" data-pid="${pid}" data-d="1">Clear stage</button>
        <button class="small" data-act="select" data-pid="${pid}">More…</button></div>
      <div class="slots">${slot("power", "", 1)}${slot("holding", "", 1)}<div class="wide">${slot("support", "", 4)}</div>${slot("attach", "")}${slot("plans", "")}<div class="wide">${slot("visitors", "")}</div></div>
    </div>`;
  }
  function zoneHtml(z, cls, label, capN) {
    const arr = zoneArr(z);
    const lab = label ? `<div class="zone-label"><span>${esc(label)}</span>${capN ? `<span class="cap ${arr.length > capN ? "over" : ""}">${arr.length}/${capN}</span>` : ""}</div>` : "";
    return `<div class="zone ${cls}" data-zone="${esc(z)}">${lab}${arr.map(pieceHtml).join("") || (label ? "" : '<span class="faint" style="font-size:11px;padding:4px">empty</span>')}</div>`;
  }
  function pieceHtml(pid) {
    const p = P(pid);
    if (!p) return "";
    if (p.kind === "programme") {
      const d = DATA.programmes[p.ref];
      return `<div class="piece ${selected === pid ? "selected" : ""}" data-pid="${pid}" draggable="true"><span class="k">${d.id}</span>${esc(d.name)}${p.outcome ? ` <span class="badge">${esc(p.outcome)}${p.departedCycle ? " c" + p.departedCycle : ""}</span>` : ""}</div>`;
    }
    const c = p.counters || {};
    const badges = [];
    if (c.strain) badges.push(`<span class="badge ${c.strain >= 3 ? "tally" : ""}">Strain ${c.strain}${c.strain >= 3 ? " BROKEN" : ""}</span>`);
    if (c.used) badges.push('<span class="badge used">used</span>');
    if (c.drive) badges.push('<span class="badge">Drive fired</span>');
    if (p.kind === "friend") badges.push(`<span class="badge">effort ${c.effort || 0}</span>`);
    if (c.fatigue) badges.push(`<span class="badge ${c.fatigue === 1 ? "tally" : ""}">Fatigue ${FAT[c.fatigue]}</span>`);
    if (c.stun) badges.push('<span class="badge tally">Stun</span>');
    if (c.marker != null) badges.push(`<span class="badge">#${c.marker}</span>`);
    if (p.kind === "marker") badges.push(`<span class="badge">${c.value || 0}</span>`);
    if (p.temp) badges.push('<span class="badge">temp</span>');
    const cls = ["piece", p.owner || "", p.kind, p.hidden ? "hidden" : "", !p.hidden && !p.faceUp ? "facedown" : "", p.revealed ? "revealed" : "", selected === pid ? "selected" : "", c.used ? "used-state" : ""].join(" ");
    const txt = !p.hidden && p.kind === "card" && p.zone.startsWith("hand:") ? `<span class="txt">${esc(info(p)?.text)}</span>` : "";
    const caps = p.kind === "friend" ? `<span class="caps">${esc(info(p)?.caps)}</span>` : "";
    const costTag = !p.hidden && p.kind === "card" ? `<span class="k">${p.ref} · ${info(p)?.cost}S</span>` : `<span class="k">${p.hidden ? "?" : p.ref || ""}</span>`;
    return `<div class="${cls}" data-pid="${pid}" draggable="true" title="${esc(nameOf(p))}${!p.hidden && !p.faceUp ? " (face down: only you see this)" : ""}">${costTag}${esc(nameOf(p))}${caps}<span class="badges">${badges.join("")}</span>${txt}</div>`;
  }
  function homeSection() {
    return `<section class="section"><h2>Crew home</h2><div class="row">
      <div class="grow">${zoneHtml("home:friends", "", "Friends")}</div>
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
      return `<div class="grow">${zoneHtml(`hand:${seat}`, "", `${cap(seat)} hand${me.seat === seat ? " (only you see these)" : ""} · ${n}${n > 7 ? " — over 7 at Dusk" : ""}`)}</div>`;
    };
    const order = mine ? [mine, opp] : ["crew", "world"];
    return order.map((seat) => `<section class="section"><h2>${cap(seat)}${seat === mine ? " — you" : ""}</h2>
      <div class="row">${handOf(seat)}</div>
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
  function feedHtml() {
    return `<div class="feed">${feed.map((e) => `<div class="ev ${e.seat} ${e.action === "note" ? "note" : ""}"><span class="when">${new Date(e.t).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })} · c${e.cycle} ${e.phase}</span> <b>${esc(e.player)}</b> ${esc(e.text)}</div>`).join("") || '<p class="faint">No moves yet.</p>'}</div>`;
  }
  function helpHtml() {
    return `<div class="help"><h4>Moving things</h4><ul><li>Drag any card, programme or token onto a zone.</li><li>Or click a piece to select it, then click any dashed zone to send it there (works on phones and tablets).</li><li>Selected pieces show their full text and controls in the Selected tab.</li></ul>
      <h4>Hidden information</h4><ul><li>Your hand and your face-down pieces are visible only to you. Drop a hand card on a programme's Plans zone to prepare it face down.</li><li>“Reveal” shows a face-down piece's identity to both players while it stays face down (Notes, Look In).</li><li>Decks are hidden; discards are public.</li></ul>
      <h4>Helpers, not rules</h4><ul><li>Dawn upkeep, Advance all and the dial ▶ button do the bookkeeping the rules describe. They never stop you from doing anything else, and Undo reverses your last change.</li><li>Room limits are shown (for example 3/4) but not enforced.</li><li>Use Depart on a programme when it is Secured, Salvaged, concluded or bumped. This records the outcome for the playtest.</li></ul>
      <h4>Playtest log</h4><ul><li>Everything you do is logged with time, cycle and phase. Notes you add are the most useful part. Flag rules questions and confusing moments as they happen.</li><li>When you finish, press End game, record the result, and fill in the two-minute survey.</li></ul>
      <p class="faint">Card text: ml_card_game playtest sources (r10 values, which r12 keeps) with the r11/r12 vocabulary. The One Who Stayed theme text is CC BY 4.0, produced with AI assistance.</p></div>`;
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
    if (!p) return `<p class="soft">Click any card, programme or token to see its full text and controls here.</p>${selected === null && state.meta.phase !== "Setup" ? spawnHint() : ""}`;
    const i = info(p), c = p.counters || {};
    let h = `<div class="detail"><h3>${esc(nameOf(p))}</h3><div class="sub">${esc(kindLabel(p))}${p.owner ? " · " + cap(p.owner) : ""}${p.ref && !p.hidden ? " · " + p.ref : ""} · in ${esc(zoneLabel(p.zone))}${!p.hidden && !p.faceUp ? " · face down" : ""}${p.revealed ? " · identity known to both" : ""}</div>`;
    if (p.hidden) h += `<p class="soft">You can't see this piece's identity.</p>`;
    if (p.kind === "card" && i) h += `<div class="sub">Cost ${i.cost} Supplies · ${i.count} in deck</div><div class="text">${esc(i.text)}</div>${i.fiction ? `<div class="fiction">${esc(i.fiction)}</div>` : ""}`;
    else if (p.kind === "programme") h += programmeDetail(p);
    else if (i) {
      h += `<div class="text">${esc(pieceText(p))}</div>`;
      if (i.faction) h += `<div class="sub">${i.faction} ${esc(DATA.factions[i.faction] || "")}</div>`;
      if (p.kind === "friend") h += `<div class="fiction">${esc(i.text)}</div>`;
    }
    if (p.kind !== "programme") {
      if (p.kind === "friend") h += ctr(p.pid, "effort", "Effort", c.effort || 0) + `<div class="ctl"><span class="lab">Fatigue</span>${FAT.map((f, k) => `<button class="small" data-act="set" data-pid="${p.pid}" data-key="fatigue" data-v="${k}" aria-pressed="${(c.fatigue || 0) === k}">${f}</button>`).join("")}</div>` + toggle(p, "stun", "Stun");
      if (p.kind === "power" || (p.kind === "card" && i?.type === "Power") || (p.hidden && p.hiddenKind === "power")) h += ctr(p.pid, "strain", "Strain", c.strain || 0) + toggle(p, "drive", "Drive fired");
      if (p.kind !== "friend" && p.kind !== "marker") h += toggle(p, "used", "Used");
      if (p.kind === "helper" || (p.kind === "card" && i?.type === "Tool")) h += toggle(p, "stun", "Stun");
      if (p.kind === "marker") h += ctr(p.pid, "value", "Value", c.value || 0);
      if (p.kind === "card" && /:plans$/.test(p.zone)) h += ctr(p.pid, "marker", "Marker #", c.marker ?? 0);
      if (p.kind === "card" && /:attach$/.test(p.zone) && !/programme attachment/i.test(i?.text || "")) {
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
  function spawnHint() { return `<p class="soft">Use <b>Add piece</b> in the top bar to create powers, specialists, helpers, holdings or a plain marker.</p>`; }
  function toggle(p, key, label) {
    const on = !!p.counters?.[key];
    return `<div class="ctl"><span class="lab">${label}</span><button class="small" data-act="set" data-pid="${p.pid}" data-key="${key}" data-v="${on ? 0 : 1}" aria-pressed="${on}">${on ? "yes" : "no"}</button></div>`;
  }
  function programmeDetail(p) {
    const d = DATA.programmes[p.ref], c = p.counters;
    const live = p.zone === "board";
    let h = `<div class="sub">${d.size} · ${d.faction} ${esc(DATA.factions[d.faction] || "")} · final ${d.final} · Hold ${d.hold || "none"} · tight from ${d.tightFrom} · Secure ${d.securePoints} · World ${d.worldPoints}</div>
      <div class="fiction">${esc(d.story)}</div><div class="text"><b>Arrivals:</b> ${esc(d.arrivalsText || "none")}<br><b>Reward:</b> ${esc(d.reward)}</div>`;
    h += `<table><tr><th></th>${STAGES.map((s) => `<th>${s}</th>`).join("")}<th>Panel</th></tr>${d.positions.map((r, k) => `<tr class="${k === c.dial ? "cur" : ""}"><td>${r.pos}${r.tight ? "<br>tight" : ""}${r.final ? "<br>final" : ""}</td>${STAGES.map((s) => `<td>${r.stages[s].map((x) => `<span class="route ${r.tight && x.closedWhenTight ? "closed" : ""}">${x.hard ? "◆" : ""}${x.route}: ${esc(x.req)}</span>`).join("")}</td>`).join("")}<td>${esc(r.effect)}</td></tr>`).join("")}</table>`;
    if (p.outcome) h += `<p><b>Outcome:</b> ${esc(p.outcome)} (cycle ${p.departedCycle})</p>`;
    if (!live) return h;
    h += `<div class="ctl"><span class="lab">Dial</span><button class="small" data-act="dial" data-pid="${p.pid}" data-d="-1">◀ back</button><b class="mono">${d.positions[c.dial].pos}</b><button class="small" data-act="dial" data-pid="${p.pid}" data-d="1">forward + arrivals ▶</button><button class="small" data-act="dialNoArr" data-pid="${p.pid}">forward, no arrivals</button></div>
      <div class="ctl"><span class="lab">Stage</span>${STAGE_NAMES.map((s, k) => `<button class="small" data-act="set" data-pid="${p.pid}" data-key="stage" data-v="${k}" aria-pressed="${c.stage === k}">${s}</button>`).join("")}</div>
      ${ctr(p.pid, "notes", "Notes", c.notes || 0)}${toggle(p, "holdPaid", "Hold paid")}${toggle(p, "salvaging", "Salvaging")}
      <div class="ctl"><span class="lab">Seals</span>${STAGES.map((s) => `<select data-act="seal" data-pid="${p.pid}" data-stage="${s}" aria-label="Seal on ${s}"><option value="">${s}: none</option><option value="A" ${p.seals?.[s] === "A" ? "selected" : ""}>${s}: A shut</option><option value="B" ${p.seals?.[s] === "B" ? "selected" : ""}>${s}: B shut</option></select>`).join("")}</div>
      <div class="ctl"><button class="small" data-act="arrive" data-pid="${p.pid}">Resolve arrivals for ${d.positions[c.dial].pos} again</button></div>
      <fieldset><legend>Depart this programme</legend>
        <label class="soft" style="font-size:12px">Outcome <select id="dep-outcome"><option value="Secured">Secured (crew)</option><option value="Salvaged">Salvaged</option><option value="Concluded">World conclusion</option><option value="Bumped">Bumped (excess)</option><option value="Other">Other</option></select></label>
        <div class="ctl"><label class="soft" style="font-size:12px">Crew points <input id="dep-crew" type="number" min="0" max="10" value="0" style="width:60px"></label><label class="soft" style="font-size:12px">World points <input id="dep-world" type="number" min="0" max="10" value="0" style="width:60px"></label></div>
        <p class="faint" style="font-size:11px">Points are added to the scores now. Leave them at 0 if you'll pay them by hand (for example, under the Aftermath cap). Survivors go to standby, helpers and temporary holdings vanish, Plans become unbound and visitors go home.</p>
        <button class="small primary" data-act="depart" data-pid="${p.pid}">Depart</button></fieldset>`;
    return h;
  }

  // ---------- spawn dialog ----------
  function spawnDialog() {
    const dlg = document.createElement("dialog");
    const opts = (obj, f) => Object.values(obj).map((x) => `<option value="${x.id}">${x.id} ${esc(f(x))}</option>`).join("");
    const zones = ["standby", "home:tools", "home:helpers", "home:holdings", ...zoneArr("board").flatMap((pid) => ["power", "holding", "support", "attach"].map((s) => `p:${pid}:${s}`))];
    dlg.innerHTML = `<form method="dialog"><h3>Add a piece</h3>
      <label>Type <select id="sp-kind"><option value="specialist">Station specialist (S)</option><option value="power">Power token (X / W)</option><option value="helper">Helper (from a holding)</option><option value="holding">Holding (H)</option><option value="marker">Plain marker</option></select></label>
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
    app.querySelectorAll("select[data-act=seal]").forEach((s) => (s.onchange = () => send({ type: "seal", pid: s.dataset.pid, stage: s.dataset.stage, route: s.value || null })));
  }
  function moveTo(pid, z) {
    const p = P(pid);
    if (!p || !z || z === p.zone) return;
    lastZone = z;
    if (z.startsWith("decktop:")) return send({ type: "move", pid, to: `deck:${z.slice(8)}`, index: 0 });
    if (p.kind === "programme" && !["board", "queue", "resolved"].includes(z)) return toast("Programmes go on the board, the queue or the resolved pile.");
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
      case "dawn": return send({ type: "dawnUpkeep" });
      case "advanceAll": return confirmSend("Advance every live programme one position and resolve arrivals?", { type: "advanceAll" });
      case "clearOld": return send({ type: "clearOldFatigue" });
      case "spawn": return spawnDialog();
      case "undo": return send({ type: "undo" });
      case "end": return endDialog();
      case "survey": return surveyDialog();
      case "reopen": return send({ type: "reopen" });
      case "newgame": return confirmSend("Start a new game at this table? The current game's log is kept.", { type: "setup", options: {} });
      case "setup": return send({ type: "setup", options: { faceUpStation: !!$("#faceup")?.checked } });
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
        send({ type: "note", text, tag: $("#notetag").value || null }); ta.value = ""; sideTab = "log"; return;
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
