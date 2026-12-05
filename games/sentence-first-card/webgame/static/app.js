"use strict";

const byId = id => document.getElementById(id);
const stages = ["Find the Way In", "Make Sense of It", "Have the Last Word"];
const romans = ["I", "II", "III", "IV"];
const table = {
  user: null, games: [], game: null, catalog: {doors: {}, cards: {}, aspects: {}},
  tab: "hand", query: "", group: "", count: 32, register: false, busy: false,
  pending: null, poll: null, consentMode: "create", epoch: 0,
  ready: false, loading: false, retry: null, payment: [], notes: {}, savingNotes: new Set()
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
  if (key === "minute") return table.catalog.visit_unit || "Minute";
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
  delete byId("message").dataset.offline;
}
async function request(path, data) {
  const controller = new AbortController();
  const opts = {credentials: "same-origin", cache: "no-store", signal: controller.signal};
  if (data !== undefined) Object.assign(opts, {
    method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(data)
  });
  const timeout = setTimeout(() => controller.abort(), 15000);
  try {
    const response = await fetch(path, opts);
    if (!response.ok) {
      const payload = await response.json().catch(() => ({}));
      const error = new Error(typeof payload.error === "string" ? payload.error : "Request failed (" + response.status + ").");
      error.status = response.status;
      throw error;
    }
    return await response.json();
  } catch (error) {
    if (controller.signal.aborted) throw new Error("The server took too long to reply.");
    throw error;
  } finally {
    clearTimeout(timeout);
  }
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
      const action = {waiting:"Open invitation", active:"Resume game", finished:"View result"}[g.status] || "Open table";
      const otherPlayer = g.opponent ? " vs " + g.opponent : "";
      const item = button(action + " · " + seatName(g.seat) + otherPlayer + " · " + g.id, () => goGame(g.id));
      saved.append(item);
    }
  }
  byId("auth").hidden = Boolean(table.user);
  byId("room-forms").hidden = !table.user;
  byId("sign-out").hidden = !table.user;
}
async function loadMe(epoch = table.epoch) {
  const me = await request("/api/me");
  if (epoch !== table.epoch) return;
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
  if (!table.ready) return;
  byId("door-inspector")?.close();
  const epoch = ++table.epoch;
  const p = fragment();
  const id = p.get("game");
  const invite = p.get("join");
  table.game = null;
  table.tab = "hand";
  table.pending = null;
  table.notes = {};
  table.savingNotes = new Set();
  table.poll = null;
  table.retry = null;
  table.busy = false;
  table.query = ""; table.group = ""; table.count = 32;
  byId("table").hidden = true;
  byId("lobby").hidden = false;
  byId("leave").hidden = true;
  byId("phase-title").textContent = "Your table";
  for (const id of ["board","decision","notebook-page","ticker","room-line","seat-identity"]) byId(id).replaceChildren();
  byId("invitation").hidden = true;
  byId("invite-url").value = "";
  byId("table-announcement").textContent = "";
  document.title = "Sentence First · A game for two";
  notice("");
  if (invite) {
    showMode("join");
    byId("room-input").value = invite;
    if (p.get("placement") === "open") notice("This invitation uses open placement. Both players must agree before the game starts.");
  }
  if (!table.user) {
    if (invite || id) notice("Sign in to take your seat at this table.");
    return;
  }
  if (!id) {
    try { await loadMe(epoch); } catch (e) { if (epoch === table.epoch) retryLoad(e, route); }
    return;
  }
  try {
    const game = await request(gamePath(id));
    if (epoch !== table.epoch) return;
    table.pending = readPending(id);
    for (const kind of ["study","closing","feedback"]) table.notes[kind] = storedDraft(id,kind);
    byId("table").hidden = false;
    byId("lobby").hidden = true;
    byId("leave").hidden = false;
    applyView(game);
  } catch (e) {
    if (epoch !== table.epoch) return;
    if (e.status === 401) return signInAgain();
    retryLoad(e,route);
  }
}
function retryLoad(error, retry) {
  table.retry = retry;
  notice(error.message + " ");
  byId("message").append(button("Try again", retry));
}
function signInAgain() {
  for (const id of ["auth-form","create-form","join-form"]) byId(id).reset();
  authMode(false); showMode("create");
  table.user=null; table.games=[]; renderLobby(); return route();
}
const sessionSignal="sentence-first.account-change";
function announceAccountChange() {
  try { localStorage.setItem(sessionSignal,commandId()); } catch { /* Returning tabs also verify their account. */ }
}
function reloadAccount() {
  signInAgain();
  return checkAccount();
}
async function checkAccount() {
  if (!table.ready) return;
  const epoch=table.epoch;
  try {
    const me=await request("/api/me");
    if (epoch!==table.epoch) return;
    if (table.user!==me.user) {
      table.user=me.user; table.games=me.games || []; renderLobby();
      await route();
    } else if (table.game) await refresh();
    else {table.games=me.games || []; renderLobby();}
  } catch { if (table.game && epoch===table.epoch) await refresh(); }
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
  const pending = table.pending || {id: commandId(), revision: g.revision, action,
    label:g.choices?.find(choice=>choice.id===action)?.label || (action==="wake_up" ? "Wake Up Early" : null)};
  savePending(g.id,pending);
  table.busy = true;
  const epoch = table.epoch;
  renderDecision();
  notice("");
  let accepted = false;
  try {
    const receipt = await request(gamePath(g.id) + "/commands",
      {id:pending.id,revision:pending.revision,action:pending.action,seat:g.seat});
    accepted = Number.isInteger(receipt.receipt) || Boolean(receipt.id);
    const next = receipt.id ? receipt : await request(gamePath(g.id));
    if (epoch !== table.epoch) return;
    if (next.seat !== g.seat) return reloadAccount();
    savePending(g.id,null);
    table.busy = false;
    if (next.revision >= table.game.revision) applyView(next, true);
    else renderDecision();
    if (document.activeElement === document.body) byId("decision").focus({preventScroll:true});
  } catch (e) {
    if (epoch !== table.epoch) return;
    table.busy = false;
    if (e.status === 401) return signInAgain();
    if (e.status === 403) return reloadAccount();
    if (!accepted && [400,404,409,422].includes(e.status)) {
      savePending(g.id,null);
      await refresh(true);
      if (epoch === table.epoch) notice(e.message);
    } else {
      notice("The table has not confirmed that choice. Use Retry same choice to recover its receipt.");
    }
    if (epoch === table.epoch) renderDecision();
  }
}
async function refresh(force = false) {
  const g = table.game;
  if (!g || (!force && (table.poll || table.busy || document.hidden))) return;
  const path = gamePath(g.id) + (force ? "" : "?after=" + encodeURIComponent(g.revision));
  const poll = request(path);
  table.poll = poll;
  try {
    const next = await poll;
    if (table.poll !== poll || next.revision < table.game.revision) return;
    if (byId("message").dataset.offline) notice("");
    if (next.unchanged) return;
    if (next.seat !== g.seat) return reloadAccount();
    if (force || next.revision !== table.game.revision || next.status !== table.game.status ||
        next.opponent !== table.game.opponent) applyView(next);
  } catch (e) {
    if (table.poll !== poll) return;
    if (e.status === 401) return signInAgain();
    if (!byId("message").textContent || byId("message").dataset.offline) {
      notice("Connection interrupted. The table will reconnect and restore your seat.");
      byId("message").dataset.offline = "1";
    }
  } finally { if (table.poll === poll) table.poll = null; }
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
  announceAccountChange();
  await loadMe();
  await route();
});
async function takeSeat(path,data) {
  const epoch=table.epoch;
  try {
    const room=await request(path,data);
    if (epoch===table.epoch) {
      for (const checkbox of document.querySelectorAll("#room-forms input[type=checkbox]")) checkbox.checked=false;
      goGame(room.id);
    }
  } catch (e) {
    if (epoch!==table.epoch) return;
    if (e.status===401) return signInAgain();
    if (e.status && e.status<500 && !(path==="/api/join" && e.status===404)) throw e;
    try { await loadMe(epoch); } catch { /* The user can refresh their saved tables on return. */ }
    if (epoch===table.epoch) notice("Check Your tables for the seat before trying again. " + e.message);
  }
}
byId("create-form").onsubmit = event => submitForm(event, async () => {
  const form = new FormData(byId("create-form"));
  await takeSeat("/api/games", {
    seat: form.get("seat"), consent: form.has("consent"), open_placement: form.has("open_placement"),
    // The live Door choice is offered only at the current table; the control table plays five.
    ...(byId("create-form").querySelector("[name=live_doors]").closest("label").hidden ? {} : {live_doors: Number(form.get("live_doors") || 4)})
  });
});
byId("join-form").onsubmit = event => submitForm(event, async () => {
  const invite = inviteValue(byId("room-input").value);
  if (!invite) throw new Error("Enter the invitation link supplied by the other player.");
  const form = new FormData(byId("join-form"));
  await takeSeat("/api/join", {invite, consent:form.has("consent"), open_placement:form.has("open_placement")});
});
byId("leave").onclick = () => { location.hash = ""; };
byId("sign-out").onclick = async () => {
  try { await request("/api/logout",{}); announceAccountChange(); location.hash=""; await signInAgain(); }
  catch(e) {
    await checkAccount();
    if (!table.user) {announceAccountChange();location.hash="";}
    else notice("Sign-out has not been confirmed. " + e.message);
  }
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
    prize_sentence_place:"Place the Sentence reward", prize_book:"Book the Trial", prize_muddle:"Name what Alice let pass", prize_shut:"Shut excess Doors", visit_action:"Through the Door",
    visit_hints:"Declare the attempt", visit_objection:"Objection", visit_bargain:"Consider the bargain",
    visit_retort:"Retort", visit_scout_retort:"Retort before the Peek", visit_consider:"Choose how much Temper to remove", visit_payment:"Pay and contribute", visit_gaps:"An unmet requirement",
    wandering:"Wandering",morning:"Morning",prize_giving:"Prize-Giving"};
  return names[phase] || labelFor(phase || "Your table");
}
function minuteLabel(state) {
  const minute = state.visit?.minute;
  if (!Number.isInteger(minute)) return null;
  const unit = table.catalog.visit_unit || "Minute";
  return state.phase === "visit_action" ? "Next " + unit + " " + (minute + 1) + " of 6" : unit + " " + minute + " of 6";
}
function applyView(g, ownMove = false) {
  if (!g || !g.id) return;
  const previous = table.game;
  if (previous?.revision !== g.revision) byId("door-inspector")?.close();
  // Notes append independently of the game revision. A slower position read can predate a note receipt.
  if (previous?.id===g.id && previous.seat===g.seat && previous.my_notes?.length > (g.my_notes?.length || 0)) {
    g.my_notes=previous.my_notes;
  }
  const openKeys = new Set(Array.from(byId("table").querySelectorAll("details[open][data-key]"), n => n.dataset.key));
  const active = document.activeElement;
  const focusKey = active?.dataset?.focus;
  const wasChoosing = byId("decision").contains(active);
  const selection = active?.tagName === "TEXTAREA" || active?.type === "search"
    ? [active.selectionStart, active.selectionEnd, active.selectionDirection] : null;
  const oldOptions = previous?.choices || [], newOptions = g.choices || [];
  if (previous?.state?.phase !== g.state?.phase || oldOptions.length !== newOptions.length ||
      oldOptions.some((choice,index) => choice.id !== newOptions[index].id)) {
    table.query = ""; table.group = ""; table.count = 32; table.payment = [];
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
  if (invite) byId("invite-url").value = location.origin + location.pathname + "#join=" + encodeURIComponent(g.invite) + (g.open_placement ? "&placement=open" : "");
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
  for (const n of byId("table").querySelectorAll("details[data-key]")) if (openKeys.has(n.dataset.key)) n.open = true;
  if (focusKey && (!ownMove || !wasChoosing)) {
    const target = Array.from(byId("table").querySelectorAll("[data-focus]")).find(x => x.dataset.focus === focusKey);
    if (target) {
      target.focus({preventScroll:true});
      if (selection) target.setSelectionRange(...selection);
    }
  }
}
function peeveWarnings(state, option) {
  const [op, ...encoded] = option.id.split(":");
  if (!["commit","try","pay","peek"].includes(op)) return [];
  const args = encoded.map(decodeURIComponent);
  const visit = state.visit, door = op === "commit" ? state.your_selection?.door : visit?.door;
  if (!door) return [];
  const local = Object.values(state.pieces || {}).filter(p =>
    p.known && p.loc === door && p.kind === "personage" && !p.peeve && p.temper < 3);
  const row = rowName(state.doors?.[door]?.row);
  const route = table.catalog.doors?.[door]?.rows?.[row]?.[args[0]]?.[visit?.stage] || {};
  const [leadCap, second, secondCap, pocket, pocketCap] = args;
  const paidItem = pocket && !["satisfy","retort"].includes(pocket);
  const paidCaps = [leadCap, second && secondCap, pocket && pocket !== "satisfy" && pocketCap];
  const warnings = [];
  for (const p of local) {
    const trigger = table.catalog.peeve_triggers?.[p.name];
    let when;
    if (op === "commit" && state.chapter && trigger === "visit") when = "when Alice visits";
    if (op === "peek" && trigger === "peek") when = "when Alice pays for the Peek";
    if (op === "try") {
      if (trigger === "commit_item" && visit.kit?.some(id => !state.pieces[id]?.used && !state.pieces[id]?.shushed)) when = "if Alice contributes a carried item";
      else if (trigger?.startsWith("commit_") && route[trigger.slice(7)]) when = "if Alice contributes " + trigger.slice(7);
      if (state.chapter && visit.objections > 0 && trigger === "wonderland_voice") when = "if Wonderland voices a Notion";
      if (state.chapter && visit.objections > 0 && trigger === "wonderland_verse") when = "if Wonderland voices a Verse";
      if (trigger === "alice_speaking" && (state.chapter || route.Nerve)) when = "if Alice speaks up";
    }
    if (op === "pay") {
      if (trigger === "commit_item" && paidItem) when = "when Alice commits the item";
      else if (trigger?.startsWith("commit_") && paidCaps.includes(trigger.slice(7))) when = "when Alice commits " + trigger.slice(7);
      if (trigger === "alice_speaking" && [leadCap, second && secondCap, paidItem && pocketCap].includes("Nerve")) {
        const objection = state.attempt?.objection;
        when = objection?.op === "overruled" && !objection.cancelled
          ? "if the Try reaches Speaking Up after payment" : "when Alice speaks up through Nerve";
      }
    }
    if (when) warnings.push(p.name + " takes offence " + when +
      (p.temper === 2 ? " and throws a tantrum." : "."));
  }
  return warnings;
}

function addPeeveWarning(node, state, option) {
  const warnings = peeveWarnings(state, option);
  if (warnings.length) node.append(element("small", "Pet Peeve · " + warnings.join(" "), "peeve-warning"));
}

function tryReceipt(game, inRecord = false) {
  const events = game.events || [];
  const start = events.findLastIndex(e => e.kind === "declared");
  if (start < 0) return null;
  const declaration = events[start], data = declaration.data;
  const visit = game.state.visit;
  const steps = [];
  let group;
  for (const event of events.slice(start)) {
    if (["entry","commit","visit_end","peek_declared","peek_paid","slip","morning","wandering","prize_income","ending","opener_ending"].includes(event.kind)) break;
    if (event.revision !== group?.revision) {
      group = {revision:event.revision, events:[]};
      steps.push(group);
    }
    group.events.push(event);
  }
  if (!inRecord && group?.revision !== game.revision &&
      (!visit || visit.door !== data.door || visit.minute !== data.minute || game.state.chapter !== declaration.chapter)) return null;
  const list = element("ol",null,"try-steps");
  let movement = "", reread = "";
  for (const step of steps) {
    const first = step.events[0];
    const kinds = step.events.map(e => e.kind);
    const label = kinds.includes("declared") ? "Declaration" : kinds.includes("payment") ? "Payment and resolution" :
      kinds.includes("retort") || kinds.includes("retort_pass") ? "Alice’s Retort" :
      kinds.includes("objection") || kinds.includes("objection_pass") ? "Wonderland’s Objection" : null;
    const item = element("li"), effects = element("ul");
    item.append(element("strong",label || first.text));
    let lastPeeve = null;
    for (const ev of step.events) {
      const d = ev.data;
      let text = ev.text;
      if (ev.kind === "payment" && d.paid?.length) {
        text += " " + d.paid.map(p => (p.kind === "item" ? "Carried item" : p.kind === "retort" ? "Retort" : p.source) + " · " + p.cap + " " + p.value).join(", ") + ".";
      }
      if (ev.kind === "peeve") text += " Temper " + d.temper + ".";
      if (ev.kind === "tantrum") {
        reread = "";
        movement = d.old_row === d.row ? "The Door stays on row " + rowName(d.row) :
          "The Door moves from row " + rowName(d.old_row) + " to " + rowName(d.row);
        text += " " + movement + ".";
      }
      if (["requirements","checked"].includes(ev.kind) && d.requirements) {
        text += " Row " + rowName(d.row) + " · " + requirements(d.requirements) + ".";
        if (movement) reread = requirements(d.requirements);
      }
      if (ev.kind === "checked") text += d.gaps?.length ? " Unmet: " + d.gaps.join(", ") + "." : " All requirements met.";
      if (label || ev !== first || text !== first.text) {
        const line = element("li",text);
        if (ev.kind === "tantrum" && lastPeeve && lastPeeve.piece === d.piece) {
          const consequence = element("ul");
          consequence.append(line);
          lastPeeve.line.append(consequence);
        } else effects.append(line);
        if (ev.kind === "peeve") lastPeeve = {piece:d.piece,line};
      }
    }
    if (effects.childElementCount) item.append(effects);
    list.append(item);
  }
  if (movement && !reread && game.state.attempt && visit?.door === data.door && visit.minute === data.minute) {
    reread = requirements(game.state.attempt.requirements);
  }
  const caption = data.soft ? "Soft spot" : data.route === "single" ? stages[data.stage] : "Route " + data.route;
  return details(["Try record", data.lead, caption, movement, reread].filter(Boolean).join(" · "), [list], (inRecord ? "record-" : "") + "try-" + declaration.seq);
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
  if (table.pending) {
    title.textContent = table.busy ? "Sending your choice…" : "Confirm your last choice";
    if (table.pending.label) box.append(element("p",table.pending.label));
    box.append(element("p", table.busy ? "Waiting for the table’s receipt." :
      "The connection ended before you received a receipt. You can safely retry this choice, even if play has moved on."));
    if (!table.busy) box.append(button("Retry same choice",() => sendChoice(table.pending.action),"primary"));
    return;
  }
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
      box.append(details("Record your optional closing answer",[noteForm("closing",g)],"ending-aspect"));
    }
    box.append(button("View match record",() => switchTab("record")));
    const analysis = link("Download complete analysis", gamePath(g.id) + "/export?scope=analysis");
    analysis.download = "";
    const downloadLine = element("p");
    downloadLine.append(analysis, document.createTextNode(" · Includes both hands, choices and notes."));
    box.append(downloadLine);
    if (g.closing_prompt) {
      if (g.my_notes?.some(n => n.question_id === g.closing_prompt.id)) {
        box.append(element("p","Your playtest answer is saved in the analysis export.","status-note"));
      } else {
        box.append(element("h3","One optional playtest question"),noteForm("feedback",g));
      }
    }
    return;
  }
  title.textContent = options.length ? "Your choice" : "Waiting for " + seatName(g.seat === "alice" ? "wonderland" : "alice");
  const v = s.visit;
  const attempt=s.attempt;
  if (attempt) {
    if (attempt.lead) box.append(element("p","Lead · "+attempt.lead+(attempt.route ? " · Route "+attempt.route : "")));
    if (attempt.requirements) box.append(element("p","Requirements · "+requirements(attempt.requirements)));
    if (attempt.objection?.name) box.append(element("p","Objection · "+attempt.objection.name+(attempt.objection.cancelled?" · cancelled":"")));
    if (attempt.objection?.target) box.append(element("p","Named target · "+declaredTarget(s,attempt.objection.target)));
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
      minuteLabel(s)].filter(Boolean).join(" · "),"card-meta"));
  }
  if (v?.scout) {
    const mode = v.scout.target === "hint" ? "gain a Hint at "+doorName(v.door) : "reveal "+declaredTarget(s,v.scout.target);
    box.append(element("p",v.scout.payer+" will Peek to "+mode+". Resolve the Retort before spending Composure."));
  }
  if (s.prompt) box.append(element("p",textValue(s.prompt)));
  const receipt = tryReceipt(g);
  if (receipt) box.append(receipt);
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
      addPeeveWarning(btn,s,option);
      const item=element("li"); item.append(btn); ul.append(item);
      const [action,source,destination] = option.id.split("/");
      const door = action === "award" ? destination : action === "commit" ? s.your_selection?.door : source;
      const isLiveChoice = ["door","place","figure","hint","assign","award","commit"].includes(action) && s.board?.includes(door);
      if (isLiveChoice || (["book","admit"].includes(action) && table.catalog.doors?.[door])) {
        const inspect = button("Inspect",() => inspectDoor(door,option.id),"inspect-door");
        inspect.dataset.focus = "inspect-" + option.id;
        inspect.setAttribute("aria-label","Inspect " + doorName(door));
        inspect.setAttribute("aria-haspopup","dialog");
        item.classList.add("door-choice");
        item.append(inspect);
      }
    }
    optionArea.append(ul);
    if (matches.length > table.count) optionArea.append(button("Show more choices",() => {table.count+=32;fillOptions();}));
    if (!matches.length) optionArea.append(element("p","No choices match this filter."));
  }
  fillOptions();
}
function inspectDoor(id, choice) {
  const dialog = element("dialog",null,"door-inspector");
  dialog.id = "door-inspector";
  dialog.setAttribute("aria-labelledby","inspected-door-title");
  const card = doorCard(id,table.game.state,true);
  const title = card.querySelector("h3");
  title.id = "inspected-door-title";
  title.tabIndex = -1;
  const back = button("Return to choice",() => dialog.close());
  dialog.append(back,card);
  document.body.append(dialog);
  dialog.addEventListener("close",() => {
    dialog.remove();
    const origin = Array.from(byId("decision").querySelectorAll("[data-focus]"))
      .find(node => node.dataset.focus === "inspect-" + choice);
    if (!byId("table").hidden) (origin || byId("decision")).focus();
  },{once:true});
  dialog.showModal();
  title.focus({preventScroll:true});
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
  const picks=table.payment;
  let finalChoice=null;
  const update=() => {
    container.replaceChildren();
    let pool=choices;
    const selectedParts = [];
    for (const [index,dimension] of dimensions.entries()) {
      const field=element("div",null,"option-fields");
      const id="pay-part-"+index, label=element("label",dimension.label); label.htmlFor=id;
      const select=element("select"); select.id=id; select.dataset.focus=id;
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
      for (const i of dimension.fields) selectedParts[i] = pool[0].parts[i];
      if(index===dimensions.length-1)finalChoice=pool.length===1 ? pool[0].option : null;
    }
    if(finalChoice) {
      const preview=element("p",finalChoice.label,"status-note");
      addPeeveWarning(preview,state,finalChoice);
      container.append(preview);
      const submit=element("button","Pay these contributions","primary");submit.type="submit";container.append(submit);
    } else if (selectedParts.length) {
      addPeeveWarning(container,state,{id:"pay:" + selectedParts.map(encodeURIComponent).join(":")});
    }
  };
  container.onsubmit=e=>{e.preventDefault();if(finalChoice)sendChoice(finalChoice.id);};
  update();
  return container;
}
function draftKey(id,kind) { return "sentence-first.note." + table.user + "." + id + "." + kind; }
function storedDraft(id,kind) {
  try { return JSON.parse(sessionStorage.getItem(draftKey(id,kind))); } catch { return null; }
}
function saveDraft(game,kind,draft) {
  table.notes[kind] = draft;
  try {
    if (draft) sessionStorage.setItem(draftKey(game.id,kind),JSON.stringify(draft));
    else sessionStorage.removeItem(draftKey(game.id,kind));
  } catch { /* The draft remains in the open tab if storage is unavailable. */ }
}
function noteForm(kind,game) {
  const closing = kind === "closing", state = game.state;
  const form = element("form");
  const prompt = kind === "feedback" ? game.closing_prompt : null;
  const question = prompt ? prompt.question : closing ? (state.result === "alice" ? "Which Alice had the last word?" : "Which Alice sits down?") : "Your optional playtest note";
  const label = element("label",question), input = element(closing ? "select" : "textarea");
  input.id = prompt ? "feedback-answer" : closing ? "closing-aspect" : "study-response";
  label.htmlFor = input.id; input.required = true; input.dataset.focus = input.id;
  if (closing) {
    input.add(new Option("Choose an Alice…",""));
    for (const name of Object.keys(state.aspects || {})) input.add(new Option(name,name));
  } else { input.rows=4; input.maxLength=4000; }
  const draft = table.notes[kind];
  input.value = draft?.value || "";
  input.disabled = Boolean(draft?.id);
  const save = element("button"); save.type = "submit";
  const hint = element("p",closing ? "Your answer is included by seat in the completed analysis export." :
    "Private during play. Both players can read it by seat in the completed analysis export.","status-note");
  const status = element("p",null,"status-note");
  const redate = button("Use the current position",() => {
    saveDraft(game,kind,{value:input.value,revision:table.game.revision});
    update(); input.focus();
  });
  function update() {
    const current = table.notes[kind];
    const stale = Boolean(current && !current.id && current.revision !== table.game.revision);
    const busy = table.savingNotes.has(kind);
    status.textContent = stale ? "This draft began at revision " + current.revision + ". Play has advanced to " +
      table.game.revision + ". Review that position before recording the note there." : current?.id ?
      (busy ? "Saving…" : "Your last submission needs a receipt.") : "";
    status.hidden = !status.textContent;
    redate.hidden = !stale;
    input.disabled = Boolean(current?.id);
    save.disabled = busy || stale;
    save.textContent = current?.id && !busy ? "Retry same note" : closing || prompt ? "Save my answer" : "Save note";
  }
  input.oninput = () => {
    const current = table.notes[kind];
    saveDraft(game,kind,input.value ? {value:input.value,revision:current?.revision ?? table.game.revision} : null);
    update();
  };
  if (prompt) {
    hint.textContent = "About revision " + prompt.revision + " · Included by seat in the completed analysis export.";
  }
  form.append(label,input,hint,status,redate,save);
  form.onsubmit = async event => {
    event.preventDefault();
    if (save.disabled || !input.value.trim()) return;
    const draft = table.notes[kind] || {value:input.value,revision:game.revision};
    const pending = {...draft,id:draft.id || commandId()};
    const epoch = table.epoch;
    table.savingNotes.add(kind); saveDraft(game,kind,pending); update();
    try {
      await request(gamePath(game.id)+"/notes",{seat:game.seat,id:pending.id,revision:pending.revision,
        ...(prompt ? {question_id:prompt.id,context_revision:prompt.revision} : {}),
        text:closing ? question + " " + pending.value : pending.value});
      if (epoch !== table.epoch) return;
      saveDraft(game,kind,null);
      input.value = "";
      notice(closing ? "Closing answer saved." : "Playtest note saved.");
    } catch (e) {
      if (epoch !== table.epoch) return;
      if (e.status === 401) return signInAgain();
      if (e.status === 403) return reloadAccount();
      if ([400,404,409,422].includes(e.status)) {
        saveDraft(game,kind,{value:pending.value,revision:pending.revision});
        notice(e.message);
      } else {
        notice("Your note still needs a receipt. Use Retry same note to confirm it.");
      }
    } finally {
      if (epoch === table.epoch) {
        table.savingNotes.delete(kind);
        update();
        await refresh(true);
      }
    }
  };
  update();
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
    (piece.rerun ? " · Rerun, face up and sideways" : "") +
    (piece.host ? " · worn by " + piece.host : "") +
    (piece.kind === "personage" && piece.temper !== undefined ? " · Temper " + piece.temper : "") +
    (piece.paid !== undefined ? " · " + piece.paid + " Comfits paid" : "");
}
function declaredTarget(state, id) {
  const piece = state.pieces?.[id];
  if (!piece) return id;
  return pieceSummary(id,piece) + (state.doors?.[piece.loc] ? " at " + doorName(piece.loc) : "");
}
function pieceDetails(id, p) {
  const printed = p.name ? table.catalog.profiles?.[p.name] : null;
  const rows = Object.entries(p).filter(([key]) =>
    !["name","card"].includes(key) && (p.kind === "personage" || !["temper","peeve"].includes(key)));
  const content=[fields(rows)];
  if (printed?.fields) content.push(fields(Object.entries(printed.fields)));
  if (p.host && table.catalog.cards?.[p.card]?.text) content.push(element("p",table.catalog.cards[p.card].text));
  return details(pieceSummary(id,p), content, "piece-" + id);
}
function tightRoute(d, row, stage) {
  if (d.tight_from && romans.indexOf(row) >= romans.indexOf(d.tight_from)) {
    return d.tight_pattern?.[stage];
  }
}

function routeAccess(d, row, stage, route, seal) {
  if (seal) return route === seal ? "Closed by live seal" : "Open under live seal";
  const printed = tightRoute(d,row,stage);
  if (printed && printed !== route) return "Closed on Tight row";
  return printed ? "Open on Tight row" : "Open";
}

function routeGrid(d, live = {}, onlyRow = null, activeStage = null) {
  const shell=element("div");
  for (const [row,routes] of Object.entries(d.rows || {})) {
    if (onlyRow && row !== onlyRow) continue;
    const tight = Boolean(tightRoute(d,row,0));
    const current = row === rowName(live.row);
    const heading=element("h4",[current ? "Current row " + row : "Row " + row,tight ? "Tight" : null].filter(Boolean).join(" · "));
    const grid=element("table",null,"route-table");
    if (live.row && !current) grid.classList.add("reference-row");
    if (tight) grid.classList.add("tight-row");
    grid.setAttribute("aria-label",heading.textContent);
    const thead=element("thead"), header=element("tr"), body=element("tbody");
    for (const name of ["Stage",...Object.keys(routes).map(r => r === "single" ? "Requirement" : "Route " + r)]) {
      const th=element("th",name); th.scope="col"; header.append(th);
    }
    thead.append(header);
    for (let i=0;i<3;i++) {
      const tr=element("tr"), th=element("th",stages[i]); th.scope="row"; tr.append(th);
      if (current && i === activeStage) {
        tr.classList.add("active-stage");
        th.append(element("small","Current stage","route-cue"));
      }
      for (const [route,vectors] of Object.entries(routes)) {
        const caption=d.captions?.[i]?.[route];
        const cell=element("td");
        if (route !== "single") {
          const mobileLabel = element("span", "Route " + route, "narrow-route-label");
          mobileLabel.setAttribute("aria-hidden","true");
          cell.append(mobileLabel);
        }
        if (caption) cell.append(element("span",caption,"stage-caption"),element("br"));
        cell.append(document.createTextNode(requirements(vectors[i])));
        if (d.tight_pattern?.[i] === route) {
          cell.classList.add("printed-route");
          cell.append(element("small",tight ? "Printed route" : "Printed route from row " + d.tight_from,tight ? "route-cue" : "sr-only"));
        }
        const seal = current && live.seals?.[String(i)];
        if (current) {
          const status = routeAccess(d,row,i,route,seal);
          cell.classList.add(status.startsWith("Closed") ? "closed-route" : "open-route");
          cell.append(element("small",status,seal ? "route-cue live-seal" : "route-cue"));
        }
        tr.append(cell);
      }
      body.append(tr);
    }
    grid.append(thead,body);
    shell.append(heading);
    if (d.tight_from && !tight && (onlyRow || row === Object.keys(d.rows)[0])) {
      shell.append(element("p","Both routes are available before row " + d.tight_from + " unless sealed. Bold marks the route that binds from that row.","status-note"));
    }
    shell.append(grid);
  }
  return shell;
}
function doorCard(id, s, inspecting = false) {
  const d=table.catalog.doors?.[id] || {};
  const r=s.doors?.[id] || {};
  const here=s.visit?.door === id;
  const article=element("article",null,"door" + (here ? " is-target" : ""));
  const row=rowName(r.row);
  article.append(element("p", [id,d.quarter,d.size,row ? "Row " + row : null].filter(Boolean).join(" · "),"card-meta"),
    element("h3",d.name || id));
  const rewardInHeader = d.sentence_place_reward && table.catalog.guide_pages > 0;
  if (rewardInHeader) article.append(element("p", "On Sentence, Wonderland gains " + d.sentence_place_reward + ".", "status-note"));
  if (d.entry) article.append(element("p",d.entry,"entry"));
  const stage=here && Number.isInteger(s.visit.stage) ? s.visit.stage : null;
  if (d.heart_from && row) {
    const active = romans.indexOf(row) >= romans.indexOf(d.heart_from);
    article.append(element("p",active ? "♥ Active on this row" : "♥ Inactive · active from row " + d.heart_from,
      active ? "heart-active" : "status-note"));
    if (inspecting && d.pool === "ordinary" && !s.trial && !s.trial_entered) {
      article.append(element("p", "A clean or muddled finish at any row lets Wonderland book a Trial at Prize-Giving.", "status-note"));
    }
  }
  if (inspecting && d.rows) article.append(routeGrid(d,r,row || "I",stage));
  if (stage !== null && stage < 3 && d.rows?.[row]) {
    const ul=element("ul",null,"compact-list current-stage");
    for (const [route,vectors] of Object.entries(d.rows[row])) {
      const caption=d.captions?.[stage]?.[route];
      const routeName=route === "single" ? "" : "Route " + route + " · ";
      const seal=r.seals?.[String(stage)];
      const status=routeAccess(d,row,stage,route,seal);
      ul.append(element("li",routeName + (caption ? caption + " · " : "") + requirements(vectors[stage]) + " · " + status,
        status.startsWith("Closed") ? "closed-route" : "open-route"));
    }
    article.append(element("p","Printed requirements · " + stages[stage],"card-meta"),ul);
  }
  const bits=[];
  if (d.tight_from && d.tight_pattern) bits.push("Tight from " + d.tight_from + " · " + d.tight_pattern.join(" / "));
  if (d.heart_from && !row) bits.push("Printed heart · active from " + d.heart_from);
  if (d.panel) bits.push(textValue(d.panel));
  if (bits.length) article.append(element("p",bits.join(". "),"status-note"));
  const marks=[["Clean / Sentence",d.clean != null ? d.clean+" / "+d.sentence : null],["Clean reward",d.clean_place],["Notice row",d.notice_row],["Sentence row",d.sentence_row],["Sentence tokens",r.tokens],["Notice token",r.notice],["Hints",r.hints]];
  if (d.sentence_place_reward && !rewardInHeader) marks.push(["Sentence reward",d.sentence_place_reward]);
  if (r.seals && Object.keys(r.seals).length) marks.push(["Invented rules",Object.entries(r.seals).map(([i,route])=>stages[Number(i)]+" closes "+route)]);
  const inhabitants=Object.entries(s.pieces || {}).filter(([,p]) => p.loc===id);
  const inside=[fields(marks)];
  if (inhabitants.length) {
    inside.push(element("h4","At this Door"));
    for (const [uid,p] of inhabitants) inside.push(pieceDetails(uid,p));
  }
  article.append(details("Marks and pieces" + (inhabitants.length ? " (" + inhabitants.length + ")" : ""),inside,"door-"+id+"-marks"));
  if (d.rows) article.append(details("All routes and rows",[routeGrid(d,r,null,stage)],"door-"+id+"-routes"));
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
      ["Timing",minuteLabel(s)],["Stage",stages[v.stage]],["Objections left",v.objections],["Conceded this visit",v.muddled]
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
      const trimmings=Object.values(s.pieces || {}).filter(p=>p.host===name);
      if (trimmings.length) card.append(element("p","Wearing "+trimmings.map(p=>p.name).join(", ")));
      cards.append(card);
    }
    box.append(details("The six Alices",[cards],"aspects"));
  }
  const loose=Object.entries(s.pieces || {}).filter(([,p])=>!(s.board || []).includes(p.loc));
  if (loose.length) box.append(details("Riverbank, loose and off-stage pieces",loose.map(([id,p])=>pieceDetails(id,p)),"elsewhere"));
  if (s.hall?.length) {
    const hall=element("section",null,"hall-order");
    hall.append(element("h3","Front of the Hall"));
    const ordered=(ids,start) => {
      const ol=element("ol"); ol.start=start;
      for (const id of ids) ol.append(element("li",doorName(id)));
      return ol;
    };
    hall.append(ordered(s.hall.slice(0,2),1));
    const rest=s.hall.slice(2);
    if (rest.length) hall.append(details("Show remaining " + rest.length + (rest.length===1 ? " Door" : " Doors"),
      [ordered(rest,3)],"Hall"));
    box.append(hall);
  }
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
  if (tab==="record") refresh(true);
}
function handCard(id) {
  const c = cardFor(id);
  const card = element("article",null,"piece");
  const price = c.price === undefined ? "" : c.price + (c.price === 1 ? " Comfit" : " Comfits");
  const meta = [labelFor(c.kind),price].filter(Boolean).join(" · ");
  card.append(element("p",meta,"card-meta"),element("h3",c.name));
  for (const paragraph of (c.text || "").split("\n")) card.append(element("p",paragraph));
  if (id === "c07-3") {
    const note = table.game && table.game.legacy !== false
      ? "On this table, a surviving Objection automatically removes as much Temper as possible, up to 2."
      : "Name the Personage when you object. If the Objection survives Alice’s Retort, choose how much Temper to remove (0, 1 or 2, up to its current Temper).";
    card.append(element("p",note,"status-note"));
  }
  if(c.flavour)card.append(element("p",c.flavour,"entry"));
  if (Number.isInteger(c.page)) {
    const printed = link("Printed card · p. " + c.page, "/rules.pdf#page=" + (c.page + (table.catalog.guide_pages || 0)));
    printed.target = "_blank"; printed.rel = "noopener";
    card.append(printed);
  }
  return card;
}
function renderNotebook() {
  const g=table.game, s=g.state || {}, page=byId("notebook-page");
  page.replaceChildren();
  for(const btn of document.querySelectorAll("[data-tab]")) btn.setAttribute("aria-pressed", String(btn.dataset.tab===table.tab));
  if(table.tab==="hand") {
    page.append(element("h2","Your hand"));
    if (!(s.hand || []).length) page.append(element("p",s.chapter ? "Your hand is empty." : "The draw decks stay closed during the opening.","status-note"));
    const cards=element("div",null,"card-list");
    for (const id of s.hand || []) cards.append(handCard(id));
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
    const receipt=tryReceipt(g,true);
    if (receipt) page.append(receipt);
    if(g.status==="active" || g.status==="finished") {
      page.append(noteForm("study",g));
      if(g.my_notes?.length) page.append(details("Your saved notes ("+g.my_notes.length+")",[
        list(g.my_notes.map(n=>"Revision "+n.revision+" · "+n.message))
      ],"my-notes"));
    }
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
  } else {
    page.append(element("h2","Private table"));
    page.append(fields([["Room",g.id],["Your seat",seatName(g.seat)],["Other player",g.opponent || "Waiting"],["Revision",g.revision],
      ["Referee",g.engine],
      ["Placement",g.open_placement ? "Open · Personages enter face up" : "Standard"],
      ["Live Doors",{3:"Three · the teaching game, easier for Alice",4:"Four · the ordinary game",5:"Five · harder for Alice"}[g.live_doors] || g.live_doors],
      ["Docket rules",g.docket_rules==="0002" ? "0002 · Sentences and Notices paid in full, no bonus for an invented rule" : "0001 · the four-point limit and the invented-rule bonus, as this edition prints"],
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
document.querySelector(".skip").onclick=event=>{event.preventDefault();byId("main").focus();};
window.addEventListener("hashchange",route);
document.addEventListener("visibilitychange",()=>{if(!document.hidden)checkAccount();});
window.addEventListener("pageshow",event=>{if(event.persisted)checkAccount();});
window.addEventListener("storage",event=>{
  if(event.key!==sessionSignal || !table.ready) return;
  reloadAccount();
});
window.addEventListener("online",()=>{if(table.retry)table.retry();else refresh(true);});
async function start() {
  if (table.loading || table.ready) return;
  table.loading = true;
  table.retry = null;
  notice("Opening the playtest table…");
  try {
    const [catalog,me] = await Promise.all([request("/api/catalog"),request("/api/me")]);
    table.catalog=catalog;
    for (const label of document.querySelectorAll(".placement-option")) label.hidden = !me.open_placement_available;
    if (me.variant === "emmy-stock-experiments") {
      const edition = byId("candidate-edition");
      edition.textContent = "Stock experiment · Alice " + me.editions.alice +
        (me.engine ? " · New tables use referee " + me.engine.split(".").at(-1) : "");
      edition.hidden = false;
    }
    table.user=me.user; table.games=me.games || [];
    table.ready=true; renderLobby();
    await route();
  } catch (e) { retryLoad(e,start); }
  finally { table.loading=false; }
}
window.setInterval(refresh,1800);
start();
