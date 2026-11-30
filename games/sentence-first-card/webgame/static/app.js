"use strict";

const byId = id => document.getElementById(id);
const stages = ["Find the Way In", "Make Sense of It", "Have the Last Word"];
const romans = ["I", "II", "III", "IV"];
const table = {
  user: null, games: [], game: null, catalog: {doors: {}, cards: {}, aspects: {}},
  tab: "hand", query: "", group: "", count: 32, register: false, busy: false,
  pending: null, pollBusy: false, consentMode: "create", epoch: 0
};

function element(tag, value, css) {
  const node = document.createElement(tag);
  if (value !== null && value !== undefined) node.textContent = String(value);
  if (css) node.className = css;
  return node;
}
function button(text, click, css) {
  const node = element("button", text, css);
  node.type = "button";
  node.addEventListener("click", click);
  return node;
}
function link(text, href) {
  const node = element("a", text);
  node.href = href;
  return node;
}
function details(label, children, key) {
  const wrap = element("details");
  if (key) wrap.dataset.key = key;
  const content = element("div", null, "detail-content");
  content.append(...children);
  wrap.append(element("summary", label), content);
  return wrap;
}
function labelFor(key) {
  const value = String(key ?? "").replaceAll("_", " ");
  return value ? value[0].toUpperCase() + value.slice(1) : "";
}
function textValue(value) {
  if (value === null || value === undefined) return "—";
  if (typeof value === "boolean") return value ? "Yes" : "No";
  if (Array.isArray(value)) return value.map(textValue).join(", ") || "None";
  if (typeof value === "object") {
    return Object.entries(value).map(([key, item]) => labelFor(key) + " " + textValue(item)).join(" · ") || "None";
  }
  return String(value);
}
function fields(entries) {
  const dl = element("dl", null, "data");
  for (const [key, value] of entries) {
    if (value === undefined || value === null) continue;
    const row = element("div");
    row.append(element("dt", labelFor(key)), element("dd", textValue(value)));
    dl.append(row);
  }
  return dl;
}
function list(items) {
  const ul = element("ul", null, "compact-list");
  for (const item of items) ul.append(element("li", item));
  return ul;
}
function notice(message) {
  byId("message").textContent = message || "";
}
async function request(path, data) {
  const opts = {credentials: "same-origin", cache: "no-store"};
  if (data !== undefined) Object.assign(opts, {
    method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(data)
  });
  const response = await fetch(path, opts);
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(typeof payload.error === "string" ? payload.error : "Request failed (" + response.status + ").");
    error.status = response.status;
    throw error;
  }
  return payload;
}
const gamePath = id => "/api/games/" + encodeURIComponent(id);
const seatName = seat => seat === "alice" ? "Alice" : seat === "wonderland" ? "Wonderland" : labelFor(seat);
const fragment = () => new URLSearchParams(location.hash.slice(1));
function showMode(mode) {
  table.consentMode = mode;
  for (const m of ["create", "join"]) {
    byId("show-" + m).setAttribute("aria-pressed", String(mode === m));
    byId(m + "-form").hidden = mode !== m;
  }
}
function authMode(register) {
  table.register = register;
  byId("show-login").setAttribute("aria-pressed", String(!register));
  byId("show-register").setAttribute("aria-pressed", String(register));
  byId("auth-submit").textContent = register ? "Create account" : "Sign in";
  byId("password").autocomplete = register ? "new-password" : "current-password";
  byId("password").minLength = register ? 8 : 1;
  byId("password").maxLength = 256;
  byId("username").maxLength = 40;
  byId("auth-hint").textContent = register
    ? "Choose a study pseudonym of 2–40 letters, digits, dots, dashes or underscores. Use a password of at least 8 characters."
    : "Sign in to create a private table or return to your seat.";
}
function renderLobby() {
  const saved = byId("saved-seats");
  saved.replaceChildren();
  if (table.games.length) {
    saved.append(element("h3", "Your tables"));
    for (const g of table.games) {
      const item = button(seatName(g.seat) + " · " + g.id + " · " + labelFor(g.status), () => goGame(g.id));
      saved.append(item);
    }
  }
  byId("auth").hidden = Boolean(table.user);
  byId("room-forms").hidden = !table.user;
  byId("sign-out").hidden = !table.user;
}
async function loadMe() {
  const me = await request("/api/me");
  table.user = me.user;
  table.games = me.games || [];
  renderLobby();
}
function goGame(id) {
  const hash = "#game=" + encodeURIComponent(id);
  if (location.hash === hash) route();
  else location.hash = hash;
}
function inviteValue(raw) {
  const text = raw.trim();
  if (text.includes("#")) return new URLSearchParams(text.split("#")[1]).get("join") || "";
  return text.replace(/^join=/, "");
}
async function route() {
  const epoch = ++table.epoch;
  const p = fragment();
  const id = p.get("game");
  const invite = p.get("join");
  table.game = null;
  table.tab = "hand";
  table.pending = null;
  table.busy = false;
  table.query = ""; table.group = ""; table.count = 32;
  byId("table").hidden = true;
  byId("lobby").hidden = false;
  byId("leave").hidden = true;
  byId("phase-title").textContent = "Your table";
  byId("table-announcement").textContent = "";
  document.title = "Sentence First · A game for two";
  notice("");
  if (invite) {
    showMode("join");
    byId("room-input").value = invite;
  }
  if (!table.user) {
    if (invite || id) notice("Sign in to take your seat at this table.");
    return;
  }
  if (!id) { await loadMe().catch(e => notice(e.message)); return; }
  try {
    const game = await request(gamePath(id));
    if (epoch !== table.epoch) return;
    table.pending = readPending(id);
    byId("table").hidden = false;
    byId("lobby").hidden = true;
    byId("leave").hidden = false;
    applyView(game);
  } catch (e) {
    if (epoch === table.epoch) notice(e.message);
  }
}
function pendingKey(id) { return "sentence-first.pending." + table.user + "." + id; }
function readPending(id) {
  try { return JSON.parse(sessionStorage.getItem(pendingKey(id))); } catch { return null; }
}
function savePending(id, pending) {
  table.pending = pending;
  try {
    if (pending) sessionStorage.setItem(pendingKey(id), JSON.stringify(pending));
    else sessionStorage.removeItem(pendingKey(id));
  } catch { /* In this browser the receipt is retained for the current page only. */ }
}
function commandId() {
  if (crypto.randomUUID) return crypto.randomUUID();
  const bytes = crypto.getRandomValues(new Uint8Array(16));
  bytes[6] = (bytes[6] & 15) | 64; bytes[8] = (bytes[8] & 63) | 128;
  const hex = Array.from(bytes, v => v.toString(16).padStart(2, "0")).join("");
  return [hex.slice(0,8),hex.slice(8,12),hex.slice(12,16),hex.slice(16,20),hex.slice(20)].join("-");
}
async function sendChoice(action) {
  const g = table.game;
  if (!g || table.busy || (table.pending && table.pending.action !== action)) return;
  const pending = table.pending || {id: commandId(), revision: g.revision, action};
  savePending(g.id,pending);
  table.busy = true;
  const epoch = table.epoch;
  renderDecision();
  notice("");
  try {
    const receipt = await request(gamePath(g.id) + "/commands", pending);
    const next = receipt.id ? receipt : await request(gamePath(g.id));
    if (epoch !== table.epoch) return;
    savePending(g.id,null);
    table.busy = false;
    if (next.revision >= table.game.revision) applyView(next, true);
    else renderDecision();
    if (!byId("decision").contains(document.activeElement)) byId("decision").focus({preventScroll:true});
  } catch (e) {
    if (epoch !== table.epoch) return;
    if (e.status && e.status < 500) {
      savePending(g.id,null);
      await refresh(true);
      notice(e.message);
    } else {
      notice("The table has not confirmed that choice. Use Retry same choice to recover its receipt.");
    }
  } finally {
    if (epoch === table.epoch) { table.busy = false; renderDecision(); }
  }
}
async function refresh(force = false) {
  const g = table.game;
  if (!g || table.pollBusy || (!force && (table.busy || document.hidden))) return;
  table.pollBusy = true;
  const epoch = table.epoch;
  try {
    const path = gamePath(g.id) + (force ? "" : "?after=" + encodeURIComponent(g.revision));
    const next = await request(path);
    if (epoch !== table.epoch || next.revision < table.game.revision) return;
    if (byId("message").dataset.offline) { delete byId("message").dataset.offline; notice(""); }
    if (next.unchanged) return;
    if (force || next.revision !== table.game.revision || next.status !== table.game.status ||
        next.opponent !== table.game.opponent) applyView(next);
  } catch (e) {
    if (epoch !== table.epoch) return;
    if (e.status === 401) {
      table.user = null; table.games = []; renderLobby(); await route();
    } else {
      byId("message").dataset.offline = "1";
      notice("Connection interrupted. The table will reconnect and restore your seat.");
    }
  } finally { table.pollBusy = false; }
}
async function submitForm(event, run) {
  event.preventDefault();
  const submit = event.target.querySelector('[type="submit"]');
  if (submit.disabled) return;
  submit.disabled = true; notice("");
  try { await run(); } catch (e) { notice(e.message); }
  finally { submit.disabled = false; }
}
byId("show-create").onclick = () => showMode("create");
byId("show-join").onclick = () => showMode("join");
byId("show-login").onclick = () => authMode(false);
byId("show-register").onclick = () => authMode(true);
byId("auth-form").onsubmit = event => submitForm(event, async () => {
  await request(table.register ? "/api/register" : "/api/login", {
    username: byId("username").value.trim(), password: byId("password").value
  });
  byId("password").value = "";
  await loadMe();
  await route();
});
byId("create-form").onsubmit = event => submitForm(event, async () => {
  const created = await request("/api/games", {
    seat: new FormData(byId("create-form")).get("seat"), consent: true
  });
  goGame(created.id);
});
byId("join-form").onsubmit = event => submitForm(event, async () => {
  const invite = inviteValue(byId("room-input").value);
  if (!invite) throw new Error("Enter the invitation link supplied by the other player.");
  const joined = await request("/api/join", {invite, consent:true});
  goGame(joined.id);
});
byId("leave").onclick = () => { location.hash = ""; };
byId("sign-out").onclick = async () => {
  try { await request("/api/logout",{}); table.user=null; table.games=[]; location.hash=""; renderLobby(); await route(); }
  catch(e) { notice(e.message); }
};
byId("copy-invite").onclick = async () => {
  const input = byId("invite-url");
  try { await navigator.clipboard.writeText(input.value); notice("Invitation copied."); }
  catch { input.focus(); input.select(); notice("The invitation is selected. Copy it and send it to the other player."); }
};
function doorName(id) { return table.catalog.doors?.[id]?.name || id; }
function cardFor(id) {
  if (typeof id === "object") return id || {};
  return table.catalog.cards?.[id] || {name:id};
}
function rowName(value) {
  return typeof value === "number" ? romans[value - 1] || String(value) : value;
}
function requirements(data) {
  if (!data || !Object.keys(data).length) return "No requirement";
  return Object.entries(data).map(([cap, amount]) => cap + " " + amount).join(" + ");
}
function phaseName(phase) {
  const names = {waiting:"Waiting for the other seat",finished:"The ending",prologue:"Down the Rabbit-Hole",
    opener_placement:"Down the Rabbit-Hole", setup_figures:"Set the main table", setup_residue:"Opening bonus",
    commit:"Choosing a Door", hand_trim:"Discard to seven", morning_book:"Book the Trial", morning_refill:"Refill the Hall",
    recovery_pieces:"Recover pieces", recovery_notions:"Recover loose Notions", prize_place:"Receive a Place",
    prize_book:"Book the Trial", prize_muddle:"Name what Alice let pass", prize_shut:"Shut excess Doors", visit_action:"Through the Door",
    visit_hints:"Declare the attempt", visit_objection:"Objection", visit_bargain:"Consider the bargain",
    visit_retort:"Retort", visit_payment:"Pay and contribute", visit_gaps:"An unmet requirement",
    wandering:"Wandering",morning:"Morning",prize_giving:"Prize-Giving"};
  return names[phase] || labelFor(phase || "Your table");
}
function applyView(g, ownMove = false) {
  if (!g || !g.id) return;
  const previous = table.game;
  const openKeys = new Set(Array.from(byId("table").querySelectorAll("details[open][data-key]"), n => n.dataset.key));
  const active = document.activeElement;
  const focusKey = active?.dataset?.focus;
  const note = byId("study-response")?.value;
  if (!previous || previous.revision !== g.revision || previous.id !== g.id) {
    table.query = ""; table.group = ""; table.count = 32;
  }
  table.game = g;
  const s = g.state || {};
  byId("room-line").textContent = "Table " + g.id + (s.chapter > 0 ? " · Chapter " + s.chapter : "");
  byId("phase-title").textContent = g.status === "waiting" ? "A table for two" :
    g.status === "finished" ? "The ending" : phaseName(s.phase);
  document.title = byId("phase-title").textContent + " · Sentence First";
  byId("seat-identity").textContent = "You play " + seatName(g.seat);
  const invite = g.status === "waiting" && g.invite;
  byId("invitation").hidden = !invite;
  if (invite) byId("invite-url").value = location.origin + location.pathname + "#join=" + encodeURIComponent(g.invite);
  const ticker = byId("ticker");
  ticker.replaceChildren();
  for (const side of ["alice","wonderland"]) {
    if (!s.scores) continue;
    const line = element("span");
    line.append(element("strong",seatName(side) + " "),document.createTextNode([s.scores[side] + " points",
      s.comfits?.[side] !== undefined ? s.comfits[side] + " Comfits" : null,
      s.turns?.[side] !== undefined ? s.turns[side] + " Turns" : null].filter(Boolean).join(" · ")));
    ticker.append(line);
  }
  ticker.hidden = !ticker.childElementCount;
  renderDecision();
  renderBoard();
  renderNotebook();
  if (previous && g.revision !== previous.revision) {
    const last = (g.events || []).at(-1)?.text || "";
    byId("table-announcement").textContent = [last, byId("decision-title").textContent].filter(Boolean).join(" ");
  }
  if (note !== undefined && byId("study-response")) byId("study-response").value = note;
  for (const n of byId("table").querySelectorAll("details[data-key]")) if (openKeys.has(n.dataset.key)) n.open = true;
  if (!ownMove && focusKey) {
    const target = Array.from(byId("table").querySelectorAll("[data-focus]")).find(x => x.dataset.focus === focusKey);
    if (target) target.focus({preventScroll:true});
  }
}
function renderDecision() {
  const g = table.game;
  if (!g) return;
  const box = byId("decision");
  const s = g.state || {};
  const options = (g.choices || []).filter(x => x.id !== "wake_up");
  const title = element("h2");
  title.id = "decision-title";
  box.replaceChildren(title);
  if (g.status === "waiting") {
    title.textContent = "Your seat is ready";
    box.append(element("p","The game begins when the other player joins your invitation."));
    return;
  }
  if (g.status === "finished") {
    title.textContent = finishText(s.result);
    const last = (g.events || []).filter(ev => ["ending","door_ending","trial_ending","narrative","story"].includes(ev.kind)).slice(-4);
    for (const ev of last) box.append(element("p", ev.text,"outcome"));
    const ending=(g.events || []).findLast(ev=>ev.kind==="ending");
    if (["alice","wonderland"].includes(s.result) && ending && ending.data?.reason!=="wake_up") {
      box.append(details("Record your optional closing answer",[endingAspect(g,s)],"ending-aspect"));
    }
    box.append(button("View match record",() => switchTab("record")));
    return;
  }
  title.textContent = options.length ? "Your choice" : "Waiting for " + seatName(g.seat === "alice" ? "wonderland" : "alice");
  const v = s.visit;
  const attempt=s.attempt;
  if (attempt) {
    if (attempt.lead) box.append(element("p","Lead · "+attempt.lead+(attempt.route ? " · Route "+attempt.route : "")));
    if (attempt.requirements) box.append(element("p","Requirements · "+requirements(attempt.requirements)));
    if (attempt.objection?.name) box.append(element("p","Objection · "+attempt.objection.name+(attempt.objection.cancelled?" · cancelled":"")));
    if (attempt.retort?.name) box.append(element("p","Retort · "+attempt.retort.name));
    if (attempt.gaps && Object.keys(attempt.gaps).length) box.append(element("p","Unmet at the check · "+textValue(attempt.gaps)));
  }
  if (s.your_selection?.door) {
    const draft=s.your_selection;
    const visitors=draft.visitors || [];
    box.append(element("p","Your selection · "+doorName(draft.door)+(visitors.length?" · "+visitors.join(", "):"")));
    if(draft.kit?.length) box.append(element("p","Carried items · "+draft.kit.map(id=>s.pieces[id]?.name || id).join(", ")));
  }
  if (v && v.door) {
    box.append(element("p", [doorName(v.door),Number.isInteger(v.stage) ? stages[v.stage] : null,
      v.minute !== undefined ? "Minute " + v.minute : null].filter(Boolean).join(" · "),"card-meta"));
  }
  if (s.prompt) box.append(element("p",textValue(s.prompt)));
  if (table.pending) {
    box.append(element("p",table.busy ? "Sending your choice…" : "Your last choice still needs a receipt."));
    if (!table.busy) box.append(button("Retry same choice",() => sendChoice(table.pending.action),"primary"));
    return;
  }
  if (!options.length) return;
  const filter = element("div",null,"option-fields");
  const optionArea = element("div");
  if (s.phase === "visit_payment" && options.length > 6 && options.every(x => x.id.startsWith("pay:"))) {
    box.append(paymentPicker(options,s));
    return;
  }
  const actionGroup = option => option.group || option.id.split(/[/:]/)[0];
  const groups = [...new Set(options.map(actionGroup))];
  if (groups.length > 1 && options.length > 10) {
    const label = element("label","Action"); label.htmlFor = "option-group";
    const select = element("select"); select.id = "option-group"; select.dataset.focus = "group";
    select.add(new Option("All actions",""));
    for (const group of groups) select.add(new Option(labelFor(group),group));
    select.value = table.group;
    select.onchange = () => { table.group = select.value; table.count=32; fillOptions(); };
    filter.append(label,select);
  }
  if (options.length > 12) {
    const label = element("label","Find a choice"); label.htmlFor = "option-query";
    const query = element("input"); query.type = "search"; query.id = "option-query";
    query.className = "search-input"; query.value = table.query; query.dataset.focus = "search";
    query.oninput = () => { table.query = query.value; table.count=32; fillOptions(); };
    filter.append(label,query);
  }
  if (filter.childElementCount) box.append(filter);
  box.append(optionArea);
  function fillOptions() {
    optionArea.replaceChildren();
    const needle = table.query.trim().toLowerCase();
    const matches = options.filter(o => (!table.group || actionGroup(o)===table.group) &&
      (!needle || [o.label,o.detail].filter(Boolean).join(" ").toLowerCase().includes(needle)));
    if (options.length > 12) optionArea.append(element("p",matches.length + (matches.length===1?" choice":" choices"),"status-note"));
    const ul=element("ul",null,"action-list");
    for (const option of matches.slice(0,table.count)) {
      const btn=button(option.label || labelFor(option.id), () => sendChoice(option.id));
      btn.dataset.focus = "choice-" + option.id;
      const attemptRoute = option.id.startsWith("try:") ? decodeURIComponent(option.id.split(":")[1]) : null;
      const caption = attemptRoute && table.catalog.doors?.[v?.door]?.captions?.[v.stage]?.[attemptRoute];
      if (caption || option.detail) btn.append(element("small",[caption,option.detail].filter(Boolean).map(textValue).join(" · ")));
      const item=element("li"); item.append(btn); ul.append(item);
    }
    optionArea.append(ul);
    if (matches.length > table.count) optionArea.append(button("Show more choices",() => {table.count+=32;fillOptions();}));
    if (!matches.length) optionArea.append(element("p","No choices match this filter."));
  }
  fillOptions();
}
function paymentPicker(options, state) {
  const container=element("form");
  const dimensions=[
    {label:"Lead’s capability", fields:[0]},
    {label:"Second visitor and capability",fields:[1,2]},
    {label:"Pocket source and capability",fields:[3,4]},
    {label:"Who puts her foot down?",fields:[5]}
  ];
  const choices=options.map(option=>({option, parts:option.id.split(":").slice(1).map(decodeURIComponent)}));
  const picks=[];
  let finalChoice=null;
  const update=() => {
    container.replaceChildren();
    let pool=choices;
    for (const [index,dimension] of dimensions.entries()) {
      const field=element("div",null,"option-fields");
      const id="pay-part-"+index, label=element("label",dimension.label); label.htmlFor=id;
      const select=element("select"); select.id=id;
      const groupKey=choice=>JSON.stringify(dimension.fields.map(i=>choice.parts[i]));
      const unique=[...new Set(pool.map(groupKey))];
      select.add(new Option("Choose…",""));
      for(const key of unique) {
        const names=JSON.parse(key).filter(Boolean).map(name=>state.pieces?.[name]?.name || name);
        select.add(new Option(names.join(" · ") || "None",key));
      }
      if(unique.length===1)picks[index]=unique[0];
      select.value=picks[index] || "";
      select.onchange=()=>{
        picks.splice(index,picks.length-index,select.value);
        update();
        byId(id)?.focus({preventScroll:true});
      };
      field.append(label,select);container.append(field);
      if(!select.value){finalChoice=null;break;}
      pool=pool.filter(x=>groupKey(x)===select.value);
      if(index===dimensions.length-1)finalChoice=pool.length===1 ? pool[0].option : null;
    }
    if(finalChoice) {
      container.append(element("p",finalChoice.label,"status-note"));
      const submit=element("button","Pay these contributions","primary");submit.type="submit";container.append(submit);
    }
  };
  container.onsubmit=e=>{e.preventDefault();if(finalChoice)sendChoice(finalChoice.id);};
  update();
  return container;
}
function endingAspect(game,state) {
  const form=element("form");
  const label=element("label",state.result==="alice" ? "Which Alice had the last word?" : "Which Alice sits down?");
  label.htmlFor="closing-aspect";
  const select=element("select");select.id="closing-aspect";select.required=true;
  select.add(new Option("Choose an Alice…",""));
  for(const name of Object.keys(state.aspects||{}))select.add(new Option(name,name));
  const submit=element("button","Save my answer");submit.type="submit";
  form.append(label,select,element("p","Saved by seat in the completed analysis export. You can also write your own reading in the Record.","status-note"),submit);
  form.onsubmit=e=>submitForm(e,async()=>{
    await request(gamePath(game.id)+"/notes",{text:label.textContent+" "+select.value});
    notice("Closing answer saved."); select.value="";
  });
  return form;
}
function finishText(result) {
  if (typeof result === "string") return result.toLowerCase() === "draw" ? "The game is drawn" :
    ["alice","wonderland"].includes(result.toLowerCase()) ? seatName(result.toLowerCase()) + " wins" : labelFor(result);
  if (result?.winner) return finishText(result.winner);
  return "Game complete";
}
function pieceSummary(id, piece) {
  const who = piece.name || "Unrevealed " + labelFor(piece.kind || "piece").toLowerCase();
  return who + " (" + id + ")" + (piece.used ? " · used" : "") +
    (piece.kind === "personage" && piece.temper !== undefined ? " · Temper " + piece.temper : "") +
    (piece.paid !== undefined ? " · " + piece.paid + " Comfits paid" : "");
}
function pieceDetails(id, p) {
  const printed = p.name ? table.catalog.profiles?.[p.name] : null;
  const rows = Object.entries(p).filter(([key]) => !["name","card"].includes(key));
  const content=[fields(rows)];
  if (printed?.fields) content.push(fields(Object.entries(printed.fields)));
  return details(pieceSummary(id,p), content, "piece-" + id);
}
function routeGrid(d) {
  const shell=element("div");
  for (const [row,routes] of Object.entries(d.rows || {})) {
    const heading=element("h4","Row " + row);
    const grid=element("table",null,"route-table");
    const thead=element("thead"), header=element("tr"), body=element("tbody");
    for (const name of ["Stage",...Object.keys(routes).map(r => r === "single" ? "Requirement" : "Route " + r)]) {
      const th=element("th",name); th.scope="col"; header.append(th);
    }
    thead.append(header);
    for (let i=0;i<3;i++) {
      const tr=element("tr"), th=element("th",stages[i]); th.scope="row"; tr.append(th);
      for (const [route,vectors] of Object.entries(routes)) {
        const caption=d.captions?.[i]?.[route];
        const cell=element("td");
        if (caption) cell.append(element("span",caption,"stage-caption"),element("br"));
        cell.append(document.createTextNode(requirements(vectors[i])));
        tr.append(cell);
      }
      body.append(tr);
    }
    grid.append(thead,body); shell.append(heading,grid);
  }
  return shell;
}
function doorCard(id, s) {
  const d=table.catalog.doors?.[id] || {};
  const r=s.doors?.[id] || {};
  const here=s.visit?.door === id;
  const article=element("article",null,"door" + (here ? " is-target" : ""));
  const row=rowName(r.row);
  article.append(element("p", [id,d.quarter,d.size,row ? "Row " + row : null].filter(Boolean).join(" · "),"card-meta"),
    element("h3",d.name || id));
  if (d.entry) article.append(element("p",d.entry,"entry"));
  const stage=here && Number.isInteger(s.visit.stage) ? s.visit.stage : null;
  if (stage !== null && stage < 3 && d.rows?.[row]) {
    const ul=element("ul",null,"compact-list current-stage");
    for (const [route,vectors] of Object.entries(d.rows[row])) {
      const caption=d.captions?.[stage]?.[route];
      const routeName=route === "single" ? "" : "Route " + route + " · ";
      const seal=r.seals?.[String(stage)];
      const tight=d.tight_from && romans.indexOf(row)>=romans.indexOf(d.tight_from);
      const open=seal ? route!==seal : !tight || route===d.tight_pattern?.[stage];
      ul.append(element("li",routeName + (caption ? caption + " · " : "") + requirements(vectors[stage])+(open?"":" · closed")));
    }
    article.append(element("p","Printed requirements · " + stages[stage],"card-meta"),ul);
  }
  const bits=[];
  if (d.tight_from && d.tight_pattern) bits.push("Tight from " + d.tight_from + " · " + d.tight_pattern.join(" / "));
  if (d.heart_from) bits.push("Printed heart · active from " + d.heart_from);
  if (d.panel) bits.push(textValue(d.panel));
  if (bits.length) article.append(element("p",bits.join(". "),"status-note"));
  const marks=[["Clean / Sentence",d.clean != null ? d.clean+" / "+d.sentence : null],["Clean reward",d.clean_place],["Notice row",d.notice_row],["Sentence row",d.sentence_row],["Sentence tokens",r.tokens],["Notice token",r.notice],["Hints",r.hints]];
  if (r.seals && Object.keys(r.seals).length) marks.push(["Invented rules",Object.entries(r.seals).map(([i,route])=>stages[Number(i)]+" closes "+route)]);
  const inhabitants=Object.entries(s.pieces || {}).filter(([,p]) => p.loc===id);
  const inside=[fields(marks)];
  if (inhabitants.length) {
    inside.push(element("h4","At this Door"));
    for (const [uid,p] of inhabitants) inside.push(pieceDetails(uid,p));
  }
  article.append(details("Marks and pieces" + (inhabitants.length ? " (" + inhabitants.length + ")" : ""),inside,"door-"+id+"-marks"));
  if (d.rows) article.append(details("All routes and rows",[routeGrid(d)],"door-"+id+"-routes"));
  if (d.outcomes) article.append(details("Printed endings",[fields(Object.entries(d.outcomes))],"door-"+id+"-outcomes"));
  return article;
}
function renderBoard() {
  const box=byId("board"), g=table.game, s=g.state || {};
  box.replaceChildren();
  if (g.status==="waiting") return;
  const recent=(g.events||[]).filter(ev=>["entry","door_ending","opener_ending","ending","trial_ending"].includes(ev.kind)).slice(-1)[0];
  if (recent?.text) {
    const reading=element("div",null,"outcome");
    const scene=recent.data?.door || recent.door;
    if (scene) reading.append(element("strong",doorName(scene)),element("br"));
    reading.append(document.createTextNode(recent.text));
    box.append(reading);
  }
  const title=element("h2",s.chapter ? "Live Doors" : "Opener cards"); title.id="board-title"; box.append(title);
  const grid=element("div",null,"board-grid");
  for (const id of s.board || []) grid.append(doorCard(id,s));
  if (grid.childElementCount) box.append(grid);
  else box.append(element("p","No live Doors."));
  if (s.visit) {
    const v=s.visit;
    const ordered = [
      ["Door",doorName(v.door)],["Visitors",v.visitors],["Carried items",(v.kit || []).map(x=>s.pieces?.[x]?.name || x)],
      ["Minute",v.minute],["Stage",stages[v.stage]],["Objections left",v.objections],["Conceded this visit",v.muddled]
    ];
    const extra=Object.entries(v).filter(([k])=>!["door","visitors","kit","minute","stage","objections","muddled"].includes(k));
    box.append(details("Current visit",[fields([...ordered,...extra])],"visit"));
  }
  if (s.aspects) {
    const cards=element("div",null,"board-grid");
    for (const [name,aspect] of Object.entries(s.aspects)) {
      const card=element("article",null,"piece");
      card.append(element("h3",name));
      const caps=table.catalog.aspects?.[name];
      if (caps) card.append(element("p",requirements(caps).replaceAll(" + "," or ")));
      card.append(element("p",aspect.composure + " Composure" + (aspect.flustered ? " · Flustered" : "") + (aspect.shushed ? " · Shushed" : "")));
      cards.append(card);
    }
    box.append(details("The six Alices",[cards],"aspects"));
  }
  const loose=Object.entries(s.pieces || {}).filter(([,p])=>!(s.board || []).includes(p.loc));
  if (loose.length) box.append(details("Riverbank, loose and off-stage pieces",loose.map(([id,p])=>pieceDetails(id,p)),"elsewhere"));
  if ((s.hall || []).length) box.append(details("Hall order ("+s.hall.length+")",[list(s.hall.map((id,i)=>(i+1)+". "+doorName(id)))],"Hall"));
  const trials=Object.values(table.catalog.doors||{}).filter(d=>d.pool?.toLowerCase()==="trial");
  if (s.chapter && trials.length) {
    const titles=s.trial ? [doorName(s.trial) + (s.trial_entered ? " · entered" : " · booked")] : trials.map(t=>t.name);
    box.append(details("The court",[list(titles),...(!s.trial ? trials.map(t=>details(t.name,[routeGrid(t)],"trial-"+t.id)) : [])],"court"));
  }
  const publicFacts=Object.entries(s).filter(([k])=>!["phase","actor","chapter","board","doors","hall","aspects","pieces","hand","discards","scores","turns","comfits","visit","result","prompt"].includes(k));
  if (publicFacts.length) box.append(details("Other table marks",[fields(publicFacts)],"marks"));
}
function switchTab(tab) {
  table.tab=tab;
  renderNotebook();
}
function renderNotebook() {
  const g=table.game, s=g.state || {}, page=byId("notebook-page");
  page.replaceChildren();
  for(const btn of document.querySelectorAll("[data-tab]")) btn.setAttribute("aria-pressed", String(btn.dataset.tab===table.tab));
  if(table.tab==="hand") {
    page.append(element("h2","Your hand"));
    if (!(s.hand || []).length) page.append(element("p",s.chapter ? "Your hand is empty." : "The draw decks stay closed during the opening.","status-note"));
    const cards=element("div",null,"card-list");
    for(const id of s.hand || []) {
      const c=cardFor(id), card=element("article",null,"piece");
      card.append(element("p",[c.kind ? labelFor(c.kind):null,c.price!==undefined?c.price+" Comfits":null].filter(Boolean).join(" · "),"card-meta"),
        element("h3",c.name),element("p",c.text || ""));
      if(c.flavour)card.append(element("p",c.flavour,"entry"));
      cards.append(card);
    }
    page.append(cards);
    for (const [side,known] of Object.entries(s.known_hands || {})) {
      if (known.length) page.append(details(seatName(side)+"’s publicly known hand cards",[list(known.map(id=>cardFor(id).name))],"known-"+side));
    }
    const piles=[];
    for (const [side,pile] of Object.entries(s.discards || {})) {
      piles.push(element("h4",seatName(side)),list(pile.map(id=>cardFor(id).name)));
    }
    if (piles.length) page.append(details("Public discards",piles,"discards"));
  } else if (table.tab==="record") {
    page.append(element("h2","Table record"));
    const events=g.events || [];
    if (!events.length) page.append(element("p","The first entry appears when play begins."));
    const ol=element("ol",null,"history compact-list");
    for(const ev of [...events].reverse()) {
      const item=element("li",ev.text || labelFor(ev.kind));
      if (ev.seq!==undefined) item.value=ev.seq;
      ol.append(item);
    }
    ol.reversed=true;
    page.append(ol);
    if(g.status==="active" || g.status==="finished") {
      const form=element("form"), title=element("label","Your optional playtest note"), note=element("textarea"), save=element("button","Save note");
      title.htmlFor="study-response"; note.id="study-response"; note.rows=4; note.maxLength=2000; note.required=true; save.type="submit";
      form.append(title,note,element("p","This note is private during play. Both players can read it by seat in the completed analysis export.","status-note"),save);
      form.onsubmit=e=>submitForm(e,async()=>{await request(gamePath(g.id)+"/notes",{text:note.value,revision:g.revision}); note.value=""; notice("Playtest note saved.");});
      page.append(form);
    }
  } else {
    page.append(element("h2","Private table"));
    page.append(fields([["Room",g.id],["Your seat",seatName(g.seat)],["Other player",g.opponent || "Waiting"],["Revision",g.revision],
      ...Object.entries(g.editions || {})]));
    if (g.status!=="waiting") page.append(element("h3","Match exports"));
    const links=element("div",null,"button-row");
    for(const [scope,name] of [["public","Public record"],["seat","Your seat record"],["analysis","Complete analysis"]]) {
      if(g.status==="waiting" || (scope==="analysis" && g.status!=="finished"))continue;
      const download=link(name,gamePath(g.id)+"/export?scope="+scope); download.download=""; links.append(download);
    }
    page.append(links);
    const rules=link("Illustrated rulebook","/rules.pdf"); rules.target="_blank"; rules.rel="noopener"; page.append(element("p"));page.lastChild.append(rules);
    if(g.status==="active") {
      const wake=details("Wake Up Early",[
        element("p","Ending the match early awards the win to the other seat."),
        button("End my match and award the win",()=>sendChoice("wake_up"))
      ],"wake"); wake.className="danger";page.append(wake);
    }
  }
}
for (const btn of document.querySelectorAll("[data-tab]")) btn.onclick=()=>switchTab(btn.dataset.tab);
for(const jump of document.querySelectorAll("[data-jump]")) {
  jump.onclick=event=>{
    event.preventDefault();
    const tab=jump.dataset.jump;
    if(tab!=="decision") switchTab(tab);
    const target=byId(tab==="decision" ? "decision" : "notebook-page");
    target.tabIndex=-1; target.focus();
  };
}
window.addEventListener("hashchange",route);
document.addEventListener("visibilitychange",()=>{if(!document.hidden)refresh();});
window.addEventListener("online",()=>refresh());
async function start() {
  try {
    const [catalog] = await Promise.all([request("/api/catalog"),loadMe()]);
    table.catalog=catalog;
    await route();
  } catch (e) { notice("The table could not load. " + e.message); }
  window.setInterval(refresh,1800);
}
start();
