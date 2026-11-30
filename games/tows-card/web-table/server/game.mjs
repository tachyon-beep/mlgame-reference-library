// SPDX-License-Identifier: MIT
// Shared-table state for The One Who Stayed. Free actions move pieces and change counters;
// rules.mjs checks them in guided mode and runs the structured steps. Every action becomes a log event.
import { randomBytes, randomInt } from "node:crypto";
import { RULE_ACTIONS, applyRule, checkFree, RuleError, enterPhase, guided, planAftermath, planPrelude, inPrelude } from "./rules.mjs";
export { RuleError };

export const SEATS = ["crew", "world"];
export const PHASES = ["Setup", "Dawn", "Day", "Dusk", "Night", "Aftermath"];
// Phase keys follow the engine; logs show the TOWS names.
const phaseName = (p) => String(p).replace("Aftermath", "Sign-Off");
export const STAGES = ["Approach", "Undertaking", "Securing", "Done"];
export const ROOM_LIMITS = { power: 1, holding: 1, support: 4 };
export const PROG_ZONES = ["power", "holding", "support", "attach", "plans", "visitors"];
const ROOM = { power: 1, holding: 1, support: 4 };
const HIDDEN_ZONES = (z) => z.startsWith("deck:") || z === "boxed";
const HAND = (z) => z.startsWith("hand:") || z.startsWith("unbound:");

const pidGen = () => randomBytes(5).toString("hex");
export const shuffle = (a) => { for (let i = a.length - 1; i > 0; i--) { const j = randomInt(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; };

export function newState(roomId) {
  return {
    roomId, gameId: null, version: 0, createdAt: new Date().toISOString(),
    seats: { crew: null, world: null },
    meta: { cycle: 0, phase: "Setup", options: {}, ended: null, nextCreation: 1, nextMarker: 1 },
    players: {
      crew: { score: 0, supplies: 0, dayActions: 0, cues: 0 },
      world: { score: 0, supplies: 0, dayActions: 0, responses: 0, steer: 0 },
    },
    pieces: {}, zones: {}, surveys: {},
  };
}

// ---------- helpers ----------
export function zone(s, z) { return (s.zones[z] ||= []); }
function detach(s, pid) {
  const p = s.pieces[pid];
  if (!p) return;
  const arr = s.zones[p.zone];
  if (arr) { const i = arr.indexOf(pid); if (i >= 0) arr.splice(i, 1); }
}
export function place(s, pid, to, index) {
  detach(s, pid);
  const p = s.pieces[pid];
  if (p.host && !(to === "standby" || programmeOf(to)?.slot === "attach")) p.host = null;
  const arr = zone(s, to);
  if (index == null || index < 0 || index > arr.length) arr.push(pid); else arr.splice(index, 0, pid);
  p.zone = to;
  // A prepared Rerun can pass through unbound during W29 or the table during invocation.
  if (p.rerun) {
    if (/:plans$/.test(to) || to === `unbound:${p.owner}`) p.revealed = true;
    else if (to !== `table:${p.owner}`) delete p.rerun;
  }
}
export function releasePreparedPlan(s, plan) {
  if (plan.rerun) {
    plan.faceUp = true;
    place(s, plan.pid, `discard:${plan.owner}`);
    return "discarded";
  }
  place(s, plan.pid, `unbound:${plan.owner}`);
  return "unbound";
}
export function create(s, piece, to, index) {
  const pid = pidGen();
  s.pieces[pid] = { pid, faceUp: true, revealed: false, counters: {}, ...piece, zone: to };
  place(s, pid, to, index);
  return pid;
}
export function destroy(s, pid) {
  const p = s.pieces[pid];
  if (!p) return;
  if (p.kind === "programme") for (const z of PROG_ZONES) for (const c of [...(s.zones[`p:${pid}:${z}`] || [])]) destroy(s, c);
  // Attachments hosted on a figure that leaves play go to their owner's discard.
  for (const q of Object.values(s.pieces)) if (q.host === pid && q.kind === "card") { q.faceUp = true; place(s, q.pid, `discard:${q.owner}`); }
  detach(s, pid);
  delete s.pieces[pid];
  for (const z of PROG_ZONES) delete s.zones[`p:${pid}:${z}`];
}
export function programmeOf(zoneName) { const m = /^p:([^:]+):(\w+)$/.exec(zoneName || ""); return m ? { pid: m[1], slot: m[2] } : null; }

export function pieceName(data, p) {
  if (!p) return "?";
  if (p.kind === "card") return `${data.deckCards[p.ref]?.name || p.ref} (${p.ref})`;
  if (p.kind === "programme") return `${data.programmes[p.ref].name} (${p.ref})`;
  if (p.kind === "friend") return data.friends.find((f) => f.id === p.ref)?.name || p.ref;
  if (p.kind === "power") return `${data.powers[p.ref]?.name || p.ref} (${p.ref})`;
  if (p.kind === "specialist") return `${data.specialists[p.ref]?.name || p.ref} (${p.ref})`;
  if (p.kind === "holding") return `${data.holdings[p.ref]?.name || p.ref} (${p.ref})${p.temp ? " [temporary]" : ""}`;
  if (p.kind === "helper") return `${data.holdings[p.ref]?.helper || "helper"} (helper from ${p.ref}${p.cap ? ", " + p.cap : ""})`;
  if (p.kind === "marker") return p.label || "marker";
  return p.ref || p.kind;
}
// Can `viewer` see this piece's identity?
export function visibleTo(s, p, viewer) {
  if (HIDDEN_ZONES(p.zone)) return false;
  if (HAND(p.zone)) return p.owner === viewer || p.revealed;
  if (p.faceUp || p.revealed) return true;
  return p.owner === viewer;
}
export function zoneLabel(data, s, z) {
  const pm = programmeOf(z);
  if (pm) return `${pieceName(data, s.pieces[pm.pid])} › ${pm.slot === "power" ? "fixture" : pm.slot}`;
  return ZONE_NAMES[z] || z;
}
const ZONE_NAMES = {
  standby: "standby", queue: "the listings", resolved: "the resolved pile", board: "the board", boxed: "the put-away programmes", finales: "the finales",
  "home:friends": "crew home (friends)", "home:tools": "crew home (tools)", "home:helpers": "crew home (waiting helpers)", "home:holdings": "crew home (holdings)",
  "hand:crew": "the crew hand", "hand:world": "the World hand", "deck:crew": "the crew deck", "deck:world": "the World deck",
  "discard:crew": "the crew discards", "discard:world": "the World discards", "table:crew": "the crew play area", "table:world": "the World play area",
  "unbound:crew": "crew unbound Plans", "unbound:world": "World unbound Plans",
};

// ---------- setup ----------
export function setupGame(s, data, options = {}) {
  const keepSeats = s.seats, keepSurveys = {};
  const fresh = newState(s.roomId);
  // Drop everything the old game added (pending awards, Night and Dawn state…) before taking the fresh state.
  for (const k of Object.keys(s)) if (!(k in fresh) && !["seats", "surveys", "version"].includes(k)) delete s[k];
  Object.assign(s, fresh, { seats: keepSeats, surveys: keepSurveys, version: s.version });
  s.gameId = `${new Date().toISOString().slice(0, 10)}-${pidGen()}`;
  s.meta.options = { faceUpStation: !!options.faceUpStation, bumpBooksFinale: !!options.bumpBooksFinale };
  s.meta.rules = options.rules === "free" ? "free" : "guided";
  s.meta.cycle = 1; s.meta.phase = "Dawn";
  if (options.prelude && s.meta.rules === "guided") return setupPreludeBoard(s, data);
  const finales = Object.keys(data.programmes).filter((id) => data.programmes[id].finale);
  const ids = Object.keys(data.programmes).filter((id) => !data.programmes[id].finale);
  // The finales wait face up beside the listings. due: who owes a booking; booked: the chosen finale; entered: its Dawn.
  s.meta.finale = { due: null, booked: null, bookedBy: null, bookedCycle: null, trigger: null, entered: null };
  finales.forEach((ref) => create(s, { kind: "programme", ref, owner: null, counters: { dial: 0, stage: 0, notes: 0, holdPaid: 0, salvaging: 0 }, seals: {} }, "finales"));
  const minors = shuffle(ids.filter((id) => data.programmes[id].size === "Minor"));
  const rest = shuffle([...minors.splice(5), ...ids.filter((id) => data.programmes[id].size === "Major")]);
  const dials = [0, 1, 2, 0, 1];
  const board = minors.map((ref, i) => create(s, { kind: "programme", ref, owner: null, counters: { dial: dials[i], stage: 0, notes: 0, holdPaid: 0, salvaging: 0, creation: s.meta.nextCreation++ }, seals: {} }, "board"));
  rest.slice(0, 13).forEach((ref) => create(s, { kind: "programme", ref, owner: null, counters: { dial: 0, stage: 0, notes: 0, holdPaid: 0, salvaging: 0 }, seals: {} }, "queue"));
  rest.slice(13).forEach((ref) => create(s, { kind: "programme", ref, owner: null, faceUp: false, counters: { dial: 0, stage: 0, notes: 0, holdPaid: 0, salvaging: 0 }, seals: {} }, "boxed"));
  create(s, { kind: "power", ref: "X00", owner: "world", counters: { strain: 0, used: 0, drive: 0 } }, `p:${board[1]}:power`);
  const notes = [];
  board.forEach((pid) => { for (let d = 0; d <= s.pieces[pid].counters.dial; d++) notes.push(...arrive(s, data, pid, d)); });
  create(s, { kind: "holding", ref: "H14", owner: "crew", counters: {} }, "home:holdings");
  for (const f of data.friends) create(s, { kind: "friend", ref: f.id, owner: "crew", counters: { effort: 0, fatigue: 0, stun: 0 } }, "home:friends");
  for (const seat of SEATS) {
    shuffle([...data.decks[seat]]).forEach((ref) => create(s, { kind: "card", ref, owner: seat, faceUp: false, counters: {} }, `deck:${seat}`));
    s.players[seat].supplies = 5;
    draw(s, seat, 5);
  }
  enterPhase(s, data, "Dawn");
  return notes;
}

// Before the Schedule: three fixed openers at I with their arrivals, two friends' worth of rules, no decks, no points.
function setupPreludeBoard(s, data) {
  s.meta.options.prelude = true;
  s.meta.prelude = { night: 1, placed: 0, done: false };
  s.meta.cycle = 0;
  const notes = [];
  for (const ref of data.prelude.openers) {
    const pid = create(s, { kind: "programme", ref, owner: null, counters: { dial: 0, stage: 0, notes: 0, holdPaid: 0, salvaging: 0, creation: s.meta.nextCreation++ }, seals: {} }, "board");
    notes.push(...arrive(s, data, pid, 0));
  }
  for (const f of data.friends) create(s, { kind: "friend", ref: f.id, owner: "crew", counters: { effort: 0, fatigue: 0, stun: 0 } }, "home:friends");
  s.players.world.supplies = 3; s.players.crew.supplies = 0;
  enterPhase(s, data, "Dawn");
  return ["Before the Schedule: read O0 Sign-On aloud", ...notes];
}

// Resolve the printed arrivals for one position of a program. Skips pieces without room.
export function arrive(s, data, progPid, dialIndex, called = null) {
  const p = s.pieces[progPid];
  const prog = data.programmes[p.ref];
  const posLabel = prog.positions[dialIndex]?.pos;
  const out = [];
  for (const a of prog.arrivals[posLabel] || []) {
    const zp = (slot) => `p:${progPid}:${slot}`;
    const full = (slot) => ROOM[slot] != null && zone(s, zp(slot)).length >= ROOM[slot];
    if (a.type === "helper") {
      if (full("support")) { out.push(`skipped ${data.factions[a.faction]} helper (no room)`); continue; }
      create(s, { kind: "helper", ref: a.holding, owner: "world", bound: true, counters: { used: 0 } }, zp("support"));
      out.push(`${data.holdings[a.holding].helper} helper arrived`);
    } else if (a.type === "holding") {
      if (full("holding")) { out.push(`skipped ${a.id} (no room)`); continue; }
      create(s, { kind: "holding", ref: a.id, owner: "world", temp: a.temp, counters: {} }, zp("holding"));
      out.push(`${data.holdings[a.id].name}${a.temp ? " (temporary)" : ""} arrived`);
    } else if (a.type === "specialist") {
      if (full("support")) { out.push(`skipped ${a.id} (no room)`); continue; }
      create(s, { kind: "specialist", ref: a.id, owner: "world", counters: { used: 0 } }, zp("support"));
      out.push(`${data.specialists[a.id].name} arrived`);
    } else if (a.type === "power") {
      if (called?.has(a.id)) { out.push(`skipped ${a.id} (already called earlier this Dawn)`); continue; }
      called?.add(a.id);
      if (full("power")) { out.push(`skipped ${a.id} (fixture slot full)`); continue; }
      const existing = Object.values(s.pieces).find((q) => (q.kind === "power" || (q.kind === "card" && data.deckCards[q.ref]?.type === "Power")) && q.ref === a.id && (q.zone === "standby" || programmeOf(q.zone)));
      if (existing) {
        place(s, existing.pid, zp("power")); existing.faceUp = true;
        const carried = Object.values(s.pieces).filter((q) => q.host === existing.pid && q.pid !== existing.pid && (q.zone === "standby" || programmeOf(q.zone)?.slot === "attach"));
        for (const q of carried) place(s, q.pid, zp("attach"));
        out.push(`${data.powers[a.id].name} summoned${carried.length ? ` with ${carried.length} attachment(s)` : ""}`);
      }
      else { create(s, { kind: "power", ref: a.id, owner: "world", counters: { strain: 0, used: 0, drive: 0 } }, zp("power")); out.push(`${data.powers[a.id].name} created`); }
    }
  }
  return out;
}

export function draw(s, seat, n = 1) {
  const deck = zone(s, `deck:${seat}`);
  let k = 0;
  for (; k < n && deck.length; k++) place(s, deck[0], `hand:${seat}`);
  return k;
}

function reshuffleZone(s, z) {
  // New piece ids so nobody can track a card through a shuffle.
  const arr = zone(s, z);
  const fresh = shuffle([...arr]).map((old) => {
    const p = s.pieces[old]; delete s.pieces[old];
    const pid = pidGen(); s.pieces[pid] = { ...p, pid, faceUp: false, revealed: false }; return pid;
  });
  s.zones[z] = fresh;
}

// ---------- actions ----------
// Returns { summary, pub, extra } or throws Error with a message for the player.
export function apply(s, data, seat, a) {
  // A refused action leaves the table exactly as it was.
  const snap = JSON.stringify(s);
  try { return applyChecked(s, data, seat, a); } catch (e) {
    const old = JSON.parse(snap);
    for (const k of Object.keys(s)) if (!(k in old)) delete s[k];
    Object.assign(s, old);
    throw e;
  }
}
function applyChecked(s, data, seat, a) {
  if (RULE_ACTIONS.has(a.type)) {
    const res = applyRule(s, data, seat, a);
    if (res.pubSummary) { res.pub = res.pubSummary; res.hideFrom = SEATS.filter((k) => k !== seat); }
    return markOverride(res);
  }
  const problems = checkFree(s, data, seat, a);
  if (problems.length && !a.override) throw new RuleError(problems);
  const res = applyFree(s, data, seat, a);
  if (problems.length) res.override = problems;
  return markOverride(res);
}
function markOverride(res) {
  if (!res.override) return res;
  const tag = ` [override: ${res.override.join(" ")}]`;
  res.summary += tag;
  if (res.pub) res.pub += tag;
  res.extra = { ...(res.extra || {}), override: res.override };
  return res;
}
function applyFree(s, data, seat, a) {
  const target = a.pid && s.pieces[a.pid];
  const sawBefore = target ? SEATS.filter((v) => visibleTo(s, target, v)) : null;
  const res = applyInner(s, data, seat, a);
  if (target) {
    const now = s.pieces[a.pid];
    const sawAfter = now ? SEATS.filter((v) => visibleTo(s, now, v)) : [];
    res.hideFrom = SEATS.filter((v) => !sawBefore.includes(v) && !sawAfter.includes(v));
    const host = a.host && s.pieces[a.host];
    if (host) for (const v of SEATS) if (!visibleTo(s, host, v) && !res.hideFrom.includes(v)) res.hideFrom.push(v);
  } else if (res.pid) {
    res.hideFrom = SEATS.filter((v) => !visibleTo(s, s.pieces[res.pid], v));
  } else if (a.type === "draw") {
    res.hideFrom = SEATS.filter((v) => v !== (SEATS.includes(a.seat) ? a.seat : seat));
  }
  if (res.hideFrom && !res.pub) res.pub = res.summary;
  return res;
}

function applyInner(s, data, seat, a) {
  const P = (pid) => { const p = s.pieces[pid]; if (!p) throw new Error("That piece is no longer on the table."); return p; };
  const isPlayer = SEATS.includes(seat);
  if (!isPlayer && !["note", "survey"].includes(a.type)) throw new Error("Spectators can watch and add notes only.");
  const name = (p) => pieceName(data, p);
  const opp = seat === "crew" ? "world" : "crew";
  const pubName = (p, zoneName = p.zone) => (SEATS.every((v) => visibleTo(s, { ...p, zone: zoneName }, v)) ? name(p) : p.kind === "card" ? `a ${p.owner} card` : `a face-down ${p.owner} ${p.kind === "card" ? "card" : "piece"}`);
  switch (a.type) {
    case "setup": {
      const notes = setupGame(s, data, a.options || {});
      return { summary: `set up a new game${a.options?.faceUpStation ? " (face-up station personnel)" : ""}${s.meta.prelude ? ", opening with the prelude" : ""}. ${notes.join("; ")}`, snapshot: true };
    }
    case "move": {
      const p = P(a.pid);
      if (!a.to || typeof a.to !== "string") throw new Error("No destination.");
      const pm = programmeOf(a.to);
      if (pm && !s.pieces[pm.pid]) throw new Error("That program has gone.");
      const from = p.zone;
      const before = pubName(p, from);
      const fromL = zoneLabel(data, s, from), toL = zoneLabel(data, s, a.to);
      if (a.faceUp != null) p.faceUp = !!a.faceUp;
      if (a.to.startsWith("hand:") || a.to.startsWith("deck:")) { p.faceUp = false; }
      if (a.to.startsWith("deck:")) p.revealed = false;
      if (a.to.startsWith("discard:") || a.to.startsWith("table:") || a.to.startsWith("home:") || /:attach$/.test(a.to) || a.to === "resolved" || a.to === "queue" || a.to === "board") { p.faceUp = true; }
      if (a.to.startsWith("hand:") && from.startsWith("discard:")) p.revealed = true; // taken from a public pile
      place(s, p.pid, a.to, a.index);
      if (p.kind === "programme" && a.to === "board" && p.counters.creation == null) p.counters.creation = s.meta.nextCreation++;
      if (p.kind === "card" && /:plans$/.test(a.to) && p.counters.marker == null) p.counters.marker = s.meta.nextMarker++;
      const after = pubName(p);
      const pubPiece = before.startsWith("a ") ? after : before;
      return { summary: `moved ${name(p)} from ${fromL} to ${toL}${p.faceUp ? "" : " face down"}`, pub: `moved ${pubPiece} from ${fromL} to ${toL}${p.faceUp ? "" : " face down"}` };
    }
    case "flip": {
      const p = P(a.pid); p.faceUp = !p.faceUp; if (p.faceUp && !p.rerun) p.revealed = false;
      return { summary: `turned ${name(p)} face ${p.faceUp ? "up" : "down"}`, pub: `turned ${p.faceUp ? name(p) : pubName(p)} face ${p.faceUp ? "up" : "down"}` };
    }
    case "reveal": {
      const p = P(a.pid); p.revealed = p.rerun || !p.revealed;
      return { summary: `${p.revealed ? "revealed" : "hid again"} ${name(p)} (stays face down)`, pub: `${p.revealed ? "revealed" : "hid again"} ${p.revealed ? name(p) : pubName(p)}` };
    }
    case "counter": {
      const p = P(a.pid);
      const key = String(a.key);
      if (!/^[a-zA-Z]{1,16}$/.test(key)) throw new Error("Bad counter.");
      const old = p.counters[key] || 0;
      let v = a.value != null ? +a.value : old + (+a.delta || 0);
      if (!Number.isFinite(v)) throw new Error("Bad value.");
      if (p.kind === "programme" && key === "dial") v = Math.max(0, Math.min(v, data.programmes[p.ref].positions.length - 1));
      if (p.kind === "programme" && key === "stage") v = Math.max(0, Math.min(v, 3));
      if (key !== "marker") v = Math.max(0, v);
      p.counters[key] = v;
      let extra = "";
      if (p.kind === "programme" && key === "dial" && a.arrivals && v > old) {
        const notes = []; for (let d = old + 1; d <= v; d++) notes.push(...arrive(s, data, p.pid, d));
        if (notes.length) extra = ` — arrivals: ${notes.join("; ")}`;
      }
      const label = describeCounter(data, p, key, v);
      return { summary: `set ${name(p)} ${label} (was ${describeCounter(data, p, key, old, true)})${extra}`, pub: `set ${pubName(p)} ${label}${extra}` };
    }
    case "host": {
      const p = P(a.pid);
      const h = a.host ? s.pieces[a.host] : null;
      if (a.host && !h) throw new Error("That figure is no longer on the table.");
      p.host = h ? h.pid : null;
      return { summary: h ? `attached ${name(p)} to ${name(h)}` : `cleared the host of ${name(p)}`, pub: h ? `attached ${pubName(p)} to ${pubName(h)}` : `cleared the host of ${pubName(p)}` };
    }
    case "seal": {
      const p = P(a.pid);
      if (!STAGES.slice(0, 3).includes(a.stage)) throw new Error("Bad stage.");
      const v = a.route === "A" || a.route === "B" ? a.route : null;
      p.seals = { ...(p.seals || {}), [a.stage]: v };
      return { summary: v ? `sealed route ${v} of ${a.stage} at ${name(p)}` : `removed the seal on ${a.stage} at ${name(p)}` };
    }
    case "player": {
      const t = s.players[a.seat];
      if (!t || !(a.key in t)) throw new Error("Bad tracker.");
      const old = t[a.key];
      let v = a.value != null ? +a.value : old + (+a.delta || 0);
      if (!Number.isFinite(v)) throw new Error("Bad value.");
      if (a.key !== "score") v = Math.max(0, v);
      t[a.key] = v;
      return { summary: `set ${a.seat} ${a.key} to ${v} (was ${old})` };
    }
    case "phase": {
      const old = `${s.meta.cycle} ${s.meta.phase}`;
      if (a.cycle != null) s.meta.cycle = Math.max(1, +a.cycle);
      if (a.phase && PHASES.includes(a.phase)) s.meta.phase = a.phase;
      let extra = "";
      if (guided(s) && old !== `${s.meta.cycle} ${s.meta.phase}`) extra = enterPhase(s, data, s.meta.phase);
      else if (old === `${s.meta.cycle} ${s.meta.phase}`) extra = " (already there)";
      else if (a.auto && s.meta.phase === "Dusk") { s.players.world.responses = 3; extra = " (World responses set to 3)"; }
      else if (a.auto && s.meta.phase === "Night") { s.players.crew.cues = 6; extra = " (crew cues set to 6)"; }
      return { summary: `moved to cycle ${s.meta.cycle} ${phaseName(s.meta.phase)} (was ${phaseName(old)})${extra}`, snapshot: s.meta.phase === "Dawn" };
    }
    case "dawnUpkeep": {
      for (const p of Object.values(s.pieces)) {
        if (["power", "specialist", "helper", "card", "holding"].includes(p.kind)) { if (p.counters.used) p.counters.used = 0; if (p.counters.drive) p.counters.drive = 0; if (p.counters.stun) p.counters.stun = 0; }
        if (p.kind === "friend") {
          p.counters.stun = 0;
          // A fatigued friend gains no effort at Dawn. Then all Fatigue clears.
          if (!p.counters.fatigue) p.counters.effort = Math.max(p.counters.effort || 0, 3);
          p.counters.fatigue = 0;
        }
      }
      const drawn = {};
      for (const seat2 of SEATS) {
        const t = s.players[seat2];
        t.supplies = Math.min(12, t.supplies + 3); t.dayActions = 4;
        // Prelude head start O1: one extra Day action on the first Day.
        if (seat2 === "crew" && s.meta.extraDayAction) { t.dayActions = 5; delete s.meta.extraDayAction; } drawn[seat2] = draw(s, seat2, 1);
      }
      s.players.world.steer = 0;
      let next = "";
      if (guided(s) && s.meta.phase === "Dawn") { if (s.dawn) s.dawn.upkeep = true; s.meta.phase = "Day"; next = `. The Day begins${enterPhase(s, data, "Day")}`; }
      return { summary: `ran Dawn upkeep: reset uses, Drives, Steer and Called Away; effort raised (none for fatigued friends); Fatigue cleared; both +3 Supplies (cap 12), 4 Day actions; crew drew ${drawn.crew}, World drew ${drawn.world}${next}`, snapshot: true };
    }
    case "advanceAll": {
      const progs = zone(s, "board").map((pid) => s.pieces[pid]).sort((x, y) => (x.counters.creation || 0) - (y.counters.creation || 0));
      const notes = [], called = new Set();
      for (const p of progs) {
        const last = data.programmes[p.ref].positions.length - 1;
        if (p.counters.dial < last) { p.counters.dial++; const n = arrive(s, data, p.pid, p.counters.dial, called); notes.push(`${name(p)} → ${data.programmes[p.ref].positions[p.counters.dial].pos}${n.length ? " (" + n.join("; ") + ")" : ""}`); }
        else notes.push(`${name(p)} stays at final`);
      }
      return { summary: `advanced every live program: ${notes.join("; ")}` };
    }
    case "arrive": {
      const p = P(a.pid);
      if (p.kind !== "programme" || p.zone !== "board") throw new Error("Only live programs have arrivals.");
      const notes = arrive(s, data, p.pid, p.counters.dial);
      return { summary: `resolved arrivals for ${name(p)} at ${data.programmes[p.ref].positions[p.counters.dial].pos}: ${notes.join("; ") || "none"}` };
    }
    case "draw": {
      const who = SEATS.includes(a.seat) ? a.seat : seat;
      const n = draw(s, who, Math.max(1, Math.min(10, +a.n || 1)));
      const ids = (n ? zone(s, `hand:${who}`).slice(-n) : []).map((pid) => s.pieces[pid].ref);
      return { summary: `${who} drew ${n} card(s): ${ids.join(", ")}`, pub: `${who} drew ${n} card(s)` };
    }
    case "shuffle": {
      if (!a.zone?.startsWith("deck:")) throw new Error("Only decks can be shuffled.");
      reshuffleZone(s, a.zone);
      return { summary: `shuffled ${a.zone}` };
    }
    case "discardToDeck": {
      const who = SEATS.includes(a.seat) ? a.seat : seat;
      const pile = [...zone(s, `discard:${who}`)];
      pile.forEach((pid) => place(s, pid, `deck:${who}`));
      reshuffleZone(s, `deck:${who}`);
      return { summary: `shuffled ${pile.length} discard(s) back into the ${who} deck (not a rule: house fix)` };
    }
    case "spawn": {
      const kinds = { power: data.powers, specialist: data.specialists, holding: data.holdings, helper: data.holdings, marker: null };
      if (!(a.kind in kinds)) throw new Error("Unknown piece type.");
      if (a.kind !== "marker" && !kinds[a.kind][a.ref]) throw new Error("Unknown reference.");
      const to = a.to || "standby";
      const pm = programmeOf(to);
      if (pm && !s.pieces[pm.pid]) throw new Error("That program has gone.");
      const owner = a.kind === "holding" || a.kind === "helper" ? data.holdings[a.ref].owner : a.kind === "marker" ? seat : "world";
      const counters = a.kind === "power" ? { strain: 0, used: 0, drive: 0 } : a.kind === "marker" ? { value: 0 } : { used: 0 };
      const pid = create(s, { kind: a.kind, ref: a.ref || null, owner, temp: !!a.temp, cap: a.cap ? String(a.cap).slice(0, 20) : undefined, label: a.label ? String(a.label).slice(0, 40) : undefined, faceUp: a.faceUp !== false, counters }, to);
      const p = s.pieces[pid];
      return { pid, summary: `added ${name(p)}${p.faceUp ? "" : " face down"} at ${zoneLabel(data, s, to)}`, pub: `added ${pubName(p)} at ${zoneLabel(data, s, to)}` };
    }
    case "remove": {
      const p = P(a.pid);
      const where = zoneLabel(data, s, p.zone);
      const nm = name(p), pn = pubName(p);
      if (p.kind === "card" || p.kind === "programme" || p.kind === "friend") throw new Error("Cards, programs and friends can't be deleted. Move them to a pile instead.");
      destroy(s, p.pid);
      return { summary: `removed ${nm} from ${where}`, pub: `removed ${pn} from ${where}` };
    }
    case "depart": {
      // A program leaves play. Records the outcome, offers the suggested points and clears local pieces.
      const p = P(a.pid);
      if (p.kind !== "programme" || p.zone !== "board") throw new Error("Only live programs can depart.");
      const outcome = ["Secured", "Salvaged", "Concluded", "Bumped", "Other"].includes(a.outcome) ? a.outcome : "Other";
      const prog = data.programmes[p.ref];
      const moved = [];
      for (const slot of PROG_ZONES) for (const pid of [...zone(s, `p:${p.pid}:${slot}`)]) {
        const q = s.pieces[pid];
        if (!q) continue;
        if (slot === "visitors") { place(s, pid, q.kind === "friend" ? "home:friends" : q.kind === "helper" ? "home:helpers" : "home:tools"); continue; }
        if (slot === "plans") {
          const disposition = releasePreparedPlan(s, q);
          moved.push(`${pubName(q)} ${disposition}`);
          continue;
        }
        if (q.kind === "helper" || (q.kind === "holding" && q.temp)) { destroy(s, pid); continue; }
        if (q.kind === "holding") { if (outcome === "Secured") destroy(s, pid); else { place(s, pid, "standby"); moved.push(`${name(q)} to standby`); } continue; }
        if (q.kind === "card" && slot === "attach") { if (outcome === "Secured" || /program(me)? attachment/i.test(data.deckCards[q.ref]?.text || "")) { q.faceUp = true; place(s, pid, `discard:${q.owner}`); } else { place(s, pid, "standby"); } continue; }
        if (q.kind === "power" || q.kind === "specialist" || q.kind === "card") { q.faceUp = true; place(s, pid, "standby"); moved.push(`${name(q)} to standby`); continue; }
        place(s, pid, "standby");
      }
      p.counters.notes = 0; p.seals = {};
      p.outcome = outcome; p.departedCycle = s.meta.cycle;
      place(s, p.pid, "resolved");
      const pts = a.points || {};
      const scored = [];
      for (const k of SEATS) if (+pts[k]) { s.players[k].score += +pts[k]; scored.push(`${k} +${+pts[k]}`); }
      return {
        summary: `${name(p)} departed: ${outcome === "Concluded" ? "Aired" : outcome} at ${prog.positions[p.counters.dial].pos}${p.counters.salvaging ? " (Salvaging)" : ""}${scored.length ? "; scored " + scored.join(", ") : ""}${moved.length ? "; " + moved.join("; ") : ""}`,
        extra: { outcome, program: p.ref, position: prog.positions[p.counters.dial].pos, points: pts },
      };
    }
    case "note": {
      const text = String(a.text || "").slice(0, 1000).trim();
      if (!text) throw new Error("Empty note.");
      return { summary: `note: ${text}`, extra: { text, tag: a.tag || null } };
    }
    case "endGame": {
      const winner = ["crew", "world", "draw"].includes(a.winner) ? a.winner : null;
      const reason = String(a.reason || "").slice(0, 200);
      s.meta.ended = { at: new Date().toISOString(), winner, reason, by: seat, scores: { crew: s.players.crew.score, world: s.players.world.score }, cycle: s.meta.cycle };
      return { summary: `ended the game: ${winner === "draw" ? "draw" : winner ? winner + " wins" : "no result"} ${s.meta.ended.scores.crew}–${s.meta.ended.scores.world} (crew–World) at cycle ${s.meta.cycle}. ${reason}`, extra: s.meta.ended, snapshot: true };
    }
    case "reopen": {
      s.meta.ended = null;
      return { summary: "reopened the game" };
    }
    case "survey": {
      const r = a.answers || {};
      const clip = (v) => String(v ?? "").slice(0, 2000);
      s.surveys[seat] = { at: new Date().toISOString(), fun: clip(r.fun), clarity: clip(r.clarity), length: clip(r.length), confusing: clip(r.confusing), memorable: clip(r.memorable), other: clip(r.other) };
      return { summary: `submitted the post-game survey`, extra: s.surveys[seat] };
    }
    default:
      throw new Error(`Unknown action ${a.type}`);
  }
}

function describeCounter(data, p, key, v, short) {
  if (p.kind === "programme" && key === "dial") return short ? data.programmes[p.ref].positions[v].pos : `dial to ${data.programmes[p.ref].positions[v].pos}`;
  if (p.kind === "programme" && key === "stage") return short ? STAGES[v] : `stage to ${STAGES[v]}`;
  if (key === "fatigue") return short ? (v ? "fatigued" : "none") : `Fatigue ${v ? "on" : "none"}`;
  return short ? `${v}` : `${key} ${v}`;
}

// What a viewer is allowed to see.
export function viewFor(s, viewer, data) {
  const pieces = {};
  const zones = {};
  for (const [z, arr] of Object.entries(s.zones)) {
    if (HIDDEN_ZONES(z)) { zones[z] = { count: arr.length }; continue; }
    zones[z] = arr;
    for (const pid of arr) {
      const p = s.pieces[pid];
      if (!p) continue;
      pieces[pid] = visibleTo(s, p, viewer) ? p : { pid, kind: p.kind === "card" ? "card" : "hidden", hiddenKind: p.kind, owner: p.owner, zone: p.zone, faceUp: false, counters: p.counters, hidden: true };
    }
  }
  const seats = {};
  for (const k of SEATS) seats[k] = s.seats[k] ? { name: s.seats[k].name, connected: !!s.seats[k].connected } : null;
  const rules = guided(s) ? {
    day: s.day || null,
    dawn: s.dawn ? { advanced: s.dawn.advanced, arrived: s.dawn.arrived, upkeep: s.dawn.upkeep, pending: s.dawn.pending.length } : null,
    dusk: s.dusk ? { chosen: Object.keys(s.dusk.discards || {}) } : null,
    night: s.night ? { ...s.night } : null,
    pending: s.pending || { crew: [], world: [] },
    aftermath: s.meta.phase === "Aftermath" && data && !s.aftermathDone ? (inPrelude(s) ? planPrelude(s, data) : planAftermath(s, data)) : null,
    aftermathDone: !!s.aftermathDone,
  } : null;
  return { roomId: s.roomId, gameId: s.gameId, version: s.version, meta: s.meta, players: s.players, seats, pieces, zones, rules, surveyDone: Object.keys(s.surveys || {}) };
}
