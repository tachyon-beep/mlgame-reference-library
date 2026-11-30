// SPDX-License-Identifier: MIT
// Rule checks and guided actions for The One Who Stayed (r12: r10 values and timing, r11 words).
//
// The table still lets players move anything. In "guided" mode (the default for new games) this module:
//  - checks free moves (turn order, room limits, caps, other seat's cards, phase steps) and blocks a move
//    that breaks a rule unless the player overrides it; overrides are marked in the log;
//  - runs the structured steps of a cycle: Dawn, Day actions, Dusk, the Night attempt sequence and Aftermath.
// Card effects written as free text stay manual: players enter what an intervention or Reply does.
import { SEATS, STAGES, ROOM_LIMITS, zone, place, create, destroy, draw, arrive, programmeOf, pieceName, zoneLabel, visibleTo, setupGame } from "./game.mjs";

export class RuleError extends Error {
  constructor(violations) { super(violations.join(" ")); this.violations = violations; }
}

const CAPS = ["Wiring", "Privacy", "Voice", "Hands", "Memory", "Signal"];
const CAP_RE = /\b(Wiring|Privacy|Voice|Hands|Memory|Signal) (\d)\b/g;
const SUPPLY_CAP = 12, EFFORT_CAP = 3, HAND_LIMIT = 7, PLAN_LIMIT = 3, NOTES_CAP = 2;
const HOME_LIMITS = { "home:holdings": 4, "home:helpers": 3 };
const other = (seat) => (seat === "crew" ? "world" : "crew");
const firstSeat = (cycle) => (cycle % 2 === 1 ? "world" : "crew");
const seatName = (k) => (k === "crew" ? "the crew" : "the World");

export const guided = (s) => s.meta.rules === "guided";

// ---------- reading the cards ----------
export function parseCaps(text) {
  const o = {};
  for (const m of String(text || "").matchAll(CAP_RE)) o[m[1]] = Math.max(o[m[1]] || 0, +m[2]);
  return o;
}
export const parseReq = (req) => String(req || "").split(" + ").map((c) => c.trim().match(/^(\w+) (\d)$/)).filter(Boolean).map((m) => ({ cap: m[1], need: +m[2] }));
const cardType = (data, p) => (p?.kind === "card" ? data.deckCards[p.ref]?.type || "" : "");
const isNightPlan = (data, p) => /Night Plan/.test(cardType(data, p));
const isReply = (data, p) => /Reply/.test(cardType(data, p));
// Once Only helpers and power tokens leave play when the attempt that used them closes.
const isFleeting = (data, p) => (p?.kind === "helper" && /Once Only/.test(data.holdings[p.ref]?.helperText || "")) || (p?.kind === "power" && /Once Only/.test(data.powers[p.ref]?.intervention || ""));
// Attachments go to their owner's discard when their host card is discarded.
function discardHosted(s, pid) { for (const q of Object.values(s.pieces)) if (q?.host === pid && q.kind === "card") { q.faceUp = true; q.host = null; place(s, q.pid, `discard:${q.owner}`); } }
const friendInfo = (data, p) => data.friends.find((f) => f.id === p.ref);
// What one source can supply. A source supplies one capability per attempt, so "or" and "," read the same.
export function sourceCaps(data, p) {
  if (!p) return {};
  if (p.kind === "friend") return parseCaps(friendInfo(data, p)?.caps);
  if (p.kind === "helper") { const h = data.holdings[p.ref]; return h?.owner === "crew" ? parseCaps(p.cap || h.helperText) : {}; }
  if (p.kind === "card") {
    const c = data.deckCards[p.ref];
    if (c?.type === "Tool") return parseCaps((c.text.match(/^Tool\.\s*([^.]*)/) || [])[1]);
    if (/Reply/.test(c?.type || "")) return parseCaps((c.text.match(/External ([^.;]*)/) || [])[1]);
  }
  return {};
}
const anchorOf = (data, p) => (p.kind === "specialist" ? data.specialists[p.ref]?.anchor : data.powers[p.ref]?.anchor) || "";
function routeState(data, prog, stage, route) {
  const d = data.programmes[prog.ref], row = d.positions[prog.counters.dial];
  const r = row.stages[stage]?.find((x) => x.route === route);
  if (!r) return { exists: false };
  const seal = prog.seals?.[stage];
  const open = seal ? seal !== route : !(row.tight && r.closedWhenTight);
  return { exists: true, open, req: r.req, row };
}
const live = (s) => zone(s, "board").map((pid) => s.pieces[pid]).filter(Boolean);
const slotOf = (pid, slot) => `p:${pid}:${slot}`;
const preparedCount = (s, seat) => Object.values(s.pieces).filter((p) => p.kind === "card" && p.owner === seat && (/:plans$/.test(p.zone) || p.zone === `unbound:${seat}`)).length;
function roomProblem(s, data, p, to) {
  const pm = programmeOf(to);
  if (pm) {
    const lim = ROOM_LIMITS[pm.slot];
    if (lim == null) return null;
    const used = zone(s, to).filter((x) => x !== p.pid).length;
    if (used >= lim) return `${zoneLabel(data, s, to)} is full (${lim}).`;
    if (pm.slot === "power" && !(p.kind === "power" || cardType(data, p) === "Power" || (p.hidden && p.hiddenKind === "power"))) return "Only a World fixture goes in a fixture slot.";
    if (pm.slot === "holding" && p.kind !== "holding") return "Only a World holding goes in a holding slot.";
    if (pm.slot === "support" && !["specialist", "helper"].includes(p.kind)) return "Support places are for specialists and local helpers.";
    return null;
  }
  const lim = HOME_LIMITS[to];
  if (lim != null && zone(s, to).filter((x) => x !== p.pid).length >= lim) return `${zoneLabel(data, s, to)} is full (${lim}).`;
  return null;
}
function pay(s, seat, price, v, why) {
  if (price < 0) price = 0;
  if (s.players[seat].supplies < price) v.push(`${why} costs ${price} Supplies; ${seatName(seat)} has ${s.players[seat].supplies}.`);
  return price;
}
const spend = (s, seat, price) => { s.players[seat].supplies = Math.max(0, s.players[seat].supplies - price); };
const gain = (s, seat, n) => { s.players[seat].supplies = Math.min(SUPPLY_CAP, s.players[seat].supplies + n); };
// Before the Schedule: the prelude runs before cycle 1 and scores nothing.
export const inPrelude = (s) => !!s.meta?.prelude && !s.meta.prelude.done;
const record = (s, seat, n, why) => { if (inPrelude(s)) return; s.pending ||= { crew: [], world: [] }; s.pending[seat].push({ n, why }); };
const pendingTotal = (s, seat) => (s.pending?.[seat] || []).reduce((t, x) => t + x.n, 0);

// ---------- checks on free moves ----------
const FREE = new Set(["move", "flip", "reveal", "counter", "host", "seal", "player", "spawn", "remove", "depart", "draw", "shuffle", "discardToDeck", "advanceAll", "arrive", "dawnUpkeep", "phase"]);
export function checkFree(s, data, seat, a) {
  if (!guided(s) || !FREE.has(a.type) || !SEATS.includes(seat)) return [];
  const v = [];
  const ph = s.meta.phase;
  const p = a.pid && s.pieces[a.pid];
  if (ph === "Day" && s.day && s.day.turn !== seat && a.type !== "phase") v.push(`It is ${seatName(s.day.turn)}'s turn in the Day.`);
  if (p && p.owner && p.owner !== seat && (/^(hand|unbound|deck):/.test(p.zone) || (p.kind === "card" && !p.faceUp && /:plans$/.test(p.zone)))) v.push(`That is ${seatName(p.owner)}'s card.`);
  if (a.type === "move" && p) {
    const prob = roomProblem(s, data, p, a.to); if (prob) v.push(prob);
    if (/^hand:/.test(a.to) && a.to !== `hand:${p.owner}`) v.push("Cards only go to their owner's hand.");
  }
  if (a.type === "spawn" && a.to) { const prob = roomProblem(s, data, { kind: a.kind, pid: null }, a.to); if (prob) v.push(prob); }
  if (a.type === "player") {
    const t = s.players[a.seat]; const nv = a.value != null ? +a.value : (t?.[a.key] || 0) + (+a.delta || 0);
    if (a.key === "supplies" && nv > SUPPLY_CAP) v.push(`Supplies are capped at ${SUPPLY_CAP}.`);
  }
  if (a.type === "counter" && p?.kind === "programme" && a.key === "notes") { const nv = a.value != null ? +a.value : (p.counters.notes || 0) + (+a.delta || 0); if (nv > NOTES_CAP) v.push(`Notes at a program are capped at ${NOTES_CAP}.`); }
  if (a.type === "draw" && a.seat && a.seat !== seat) v.push("Draw for your own seat.");
  if (a.type === "depart") v.push("In guided play, programs depart at Sign-Off: run it from the Sign-Off panel so rewards are paid.");
  if (a.type === "phase") v.push(...phaseProblems(s, data, a));
  if (a.type === "dawnUpkeep" && inPrelude(s)) v.push("In the prelude, use the prelude Dawn step: there is no income, draw or Day.");
  if (a.type === "dawnUpkeep" && ph !== "Dawn") v.push("Dawn upkeep happens at Dawn.");
  if (a.type === "dawnUpkeep" && ph === "Dawn" && s.dawn?.upkeep) v.push("Dawn upkeep has already run this cycle.");
  if (a.type === "dawnUpkeep" && ph === "Dawn" && s.dawn && !s.dawn.upkeep && !(s.dawn.advanced && s.dawn.arrived)) v.push("Finish the Dawn steps first: advance the survivors, refill, then resolve arrivals.");
  if (a.type === "advanceAll" && ph === "Dawn") v.push("Use the Dawn steps: Advance survivors, then refill, then resolve arrivals.");
  return v;
}
function phaseProblems(s, data, a) {
  const v = [];
  const from = s.meta.phase, to = a.phase || from;
  if (a.cycle != null && a.cycle !== s.meta.cycle && !(from === "Aftermath" && s.aftermathDone)) v.push("The cycle advances at the end of Sign-Off.");
  if (to === from) return v;
  const order = ["Dawn", "Day", "Dusk", "Night", "Aftermath"];
  const PN = (p) => (p === "Aftermath" ? "Sign-Off" : p);
  const i = order.indexOf(from), j = order.indexOf(to);
  if (i >= 0 && j >= 0 && j !== i + 1 && !(from === "Aftermath" && to === "Dawn") && !(from === "Dusk" && to === "Aftermath" && s.night?.declined)) v.push(`The cycle runs Dawn, Day, Dusk, Night, Sign-Off; ${PN(from)} is followed by ${PN(order[i + 1] || "Dawn")}.`);
  if (from === "Dawn" && !s.dawn?.upkeep) v.push("Finish Dawn first: advance, refill, arrivals, then upkeep.");
  if (from === "Day" && (s.day?.passes || 0) < 2) v.push("The Day ends when both seats pass one after the other.");
  if (from === "Dusk") v.push(...duskProblems(s));
  if (from === "Night" && !s.night?.ended && !s.night?.declined) v.push("The Night ends when the crew Secures or Salvages, withdraws, or runs out of cues.");
  if (from === "Aftermath" && !s.aftermathDone) v.push("Run the Sign-Off steps first.");
  return v;
}
function duskProblems(s) {
  const v = [];
  for (const k of SEATS) if (zone(s, `hand:${k}`).length > HAND_LIMIT) v.push(`${seatName(k)} must discard down to ${HAND_LIMIT}.`);
  if (!s.night?.target && !s.night?.declined) v.push("The crew must commit to a job or decline the Night.");
  return v;
}

// ---------- phase entry ----------
export function enterPhase(s, data, phase) {
  if (!guided(s)) return "";
  if (phase === "Dawn") { finaleDue(s, "schedule"); s.dawn = { cycle: s.meta.cycle, advanced: s.meta.cycle === 1, pending: [], arrived: s.meta.cycle === 1, upkeep: false }; s.day = null; s.night = null; s.dusk = null; s.aftermathDone = false; return ""; }
  if (phase === "Day") { s.day = { turn: firstSeat(s.meta.cycle), passes: 0 }; return ` (${seatName(s.day.turn)} acts first)`; }
  if (phase === "Dusk") { s.players.world.responses = 3; s.dusk = { discards: {} }; s.night = null; return " (World responses set to 3)"; }
  if (phase === "Night") { s.players.crew.cues = 6; if (s.night) Object.assign(s.night, { handPlanUsed: false, attempt: null, attempts: 0, failedEarlier: false }); return " (crew cues set to 6)"; }
  if (phase === "Aftermath") { s.aftermathDone = false; return ""; }
  return "";
}

// ---------- guided actions ----------
export const RULE_ACTIONS = new Set(["preludeHelper", "preludeDawn", "preludeResidue", "dawnAdvance", "bookFinale", "dawnRefill", "dawnArrivals", "dayAct", "dayPass", "spendNotes", "duskDiscard", "duskCommit", "duskDecline", "toNight",
  "nightChallenge", "nightAnchor", "nightIntervene", "nightNoIntervene", "nightBargain", "nightReply", "nightNoReply", "nightAllocate", "nightResolve", "nightLookIn", "nightWithdraw", "aftermath", "setRules"]);

export function applyRule(s, data, seat, a) {
  const v = []; // rule problems: block unless overridden
  // Never name a piece the acting seat can't see: refusals go straight back to the requester.
  const name = (p) => (p && !visibleTo(s, p, seat) ? "a hidden piece" : pieceName(data, p));
  const P = (pid) => { const p = s.pieces[pid]; if (!p) throw new Error("That piece is no longer on the table."); return p; };
  const done = (res) => {
    if (v.length && !a.override) throw new RuleError(v);
    if (v.length) res.override = v;
    return res;
  };
  const need = (cond, msg) => { if (!cond) v.push(msg); return cond; };
  const hard = (cond, msg) => { if (!cond) throw new Error(msg); };
  const ph = s.meta.phase;
  if (!SEATS.includes(seat)) throw new Error("Spectators can watch and add notes only.");
  if (a.type !== "setRules") hard(guided(s), "Rule-guided steps are off at this table. Turn them on in Bookkeeping.");

  switch (a.type) {
    case "setRules": {
      const mode = a.mode === "free" ? "free" : "guided";
      s.meta.rules = mode;
      if (mode === "guided") { if (ph === "Day" && !s.day) s.day = { turn: firstSeat(s.meta.cycle), passes: 0 }; if (ph === "Dawn" && !s.dawn) s.dawn = { cycle: s.meta.cycle, advanced: true, pending: [], arrived: true, upkeep: false }; }
      return { summary: mode === "guided" ? "turned rule checks on" : "turned rule checks off (free table)" };
    }

    // ----- Dawn -----
    case "dawnAdvance": {
      need(ph === "Dawn", "Advance happens at Dawn.");
      hard(s.dawn, "Dawn has not started.");
      need(!s.dawn.advanced, s.meta.cycle === 1 ? "On the first Dawn the opening board stays in place." : "Survivors have already advanced this Dawn.");
      const notes = [];
      for (const p of live(s).sort(byCreation)) {
        const last = data.programmes[p.ref].positions.length - 1;
        if (p.counters.dial < last) { p.counters.dial++; s.dawn.pending.push({ pid: p.pid, dial: p.counters.dial }); notes.push(`${name(p)} → ${data.programmes[p.ref].positions[p.counters.dial].pos}`); }
        else notes.push(`${name(p)} stays at its final panel`);
      }
      s.dawn.advanced = true;
      return done({ summary: `advanced the survivors: ${notes.join("; ") || "none"}` });
    }
    case "bookFinale": {
      const f = s.meta.finale;
      hard(f, "This game has no finales.");
      need(seat === "world", "The World books the finale.");
      need(!!f.due && !f.booked, f.booked ? "A finale is already booked." : "No finale is due yet: the crew has not Secured or Salvaged a program with a Familiar mark, and it is not yet Dawn 5.");
      if (!f.due || f.booked) { done({ summary: "" }); throw new Error("No finale booking is due."); }
      const p = P(a.pid);
      hard(p.kind === "programme" && p.zone === "finales", "Choose one of the finales beside the listings.");
      const out = done({ summary: `booked ${name(p)} as the finale (${f.due.by === "crew" ? `the crew ended ${f.due.program}` : f.due.by === "bump" ? `the World bumped ${f.due.program}` : "the station's own schedule"}); the other finales are put away` });
      out.extra = { finale: { booked: p.ref, by: f.due.by, trigger: f.due.program || null, triggerOutcome: f.due.outcome || null, triggerCycle: f.due.cycle, cycle: s.meta.cycle } };
      Object.assign(f, { booked: p.ref, bookedBy: f.due.by, bookedCycle: s.meta.cycle, trigger: f.due.program || null });
      for (const pid of [...zone(s, "finales")]) if (pid !== p.pid) { s.pieces[pid].faceUp = false; place(s, pid, "boxed"); }
      return out;
    }
    case "dawnRefill": {
      need(seat === "world", "The World chooses the refill.");
      need(ph === "Dawn" && s.dawn?.advanced && !s.dawn?.arrived, "Refill after advancing and before arrivals.");
      const q = zone(s, "queue");
      const p = P(a.pid);
      const fin = finaleWaiting(s);
      if (fin.owed) need(false, "The World books a finale first.");
      if (fin.enters) {
        need(p.zone === "finales", "The booked finale takes the first empty place before anything from the listings.");
        enterBoard(s, p);
        s.meta.finale.entered = s.meta.cycle;
        s.dawn?.pending.push({ pid: p.pid, dial: 0 });
        const out = done({ summary: `brought the finale ${name(p)} onto the board at I${zone(s, "board").length > 5 ? " as a sixth program" : ""}` });
        out.extra = { finale: { entered: p.ref, cycle: s.meta.cycle, bookedBy: s.meta.finale.bookedBy } };
        return out;
      }
      need(q.slice(0, 2).includes(p.pid), "Refill from the first two programs in the listings.");
      need(zone(s, "board").length < 5, "The board already has five programs.");
      enterBoard(s, p);
      s.dawn?.pending.push({ pid: p.pid, dial: 0 });
      return done({ summary: `brought ${name(p)} onto the board at I (refill)` });
    }
    case "dawnArrivals": {
      need(ph === "Dawn" && s.dawn?.advanced, "Advance the survivors first.");
      need(!s.dawn?.arrived, "Arrivals have already been resolved this Dawn.");
      { const fin = finaleWaiting(s); need(!fin.owed, "The World books a finale first."); need(!fin.enters, "Bring in the booked finale first: it takes the first empty place."); }
      need(zone(s, "board").length >= 5 || zone(s, "queue").length === 0, "Refill the board to five first (the World chooses from the first two in the listings).");
      const called = new Set(), notes = [];
      for (const it of [...(s.dawn?.pending || [])].sort((x, y) => (s.pieces[x.pid]?.counters.creation || 0) - (s.pieces[y.pid]?.counters.creation || 0))) {
        const p = s.pieces[it.pid]; if (!p || p.zone !== "board") continue;
        const n = arrive(s, data, p.pid, it.dial, called);
        if (n.length) notes.push(`${name(p)}: ${n.join(", ")}`);
      }
      if (s.dawn) { s.dawn.arrived = true; s.dawn.pending = []; }
      const standby = zone(s, "standby").length;
      return done({ summary: `resolved Dawn arrivals in creation order: ${notes.join("; ") || "none"}${standby ? `. Recovery: the World may now place ${standby} standby piece(s)` : ""}` });
    }

    // ----- Day -----
    case "dayPass": {
      need(ph === "Day" && s.day, "Passing is part of the Day.");
      need(s.day?.turn === seat, `It is ${seatName(s.day?.turn)}'s turn.`);
      const out = done({ summary: "passed" });
      s.day.passes++;
      s.day.turn = other(seat);
      if (s.day.passes >= 2) { s.meta.phase = "Dusk"; out.summary += `. Both seats passed: the Day ends${enterPhase(s, data, "Dusk")}`; }
      return out;
    }
    case "dayAct": return done(dayAction(s, data, seat, a, v, P, name));
    case "spendNotes": {
      // Spend 1 Notes at a program to reveal a hidden figure or prepared Plan there.
      need(seat === "crew", "Only the crew spends Notes.");
      const t = P(a.target), pm = programmeOf(t.zone), prog = pm && P(pm.pid);
      hard(prog, "Pick a piece at a live program.");
      need((prog.counters.notes || 0) >= 1, "No Notes at that program.");
      need(!t.faceUp && !t.revealed, "That piece is not hidden.");
      if (ph === "Day") need(s.day?.turn === "crew" || s.day?.turn === undefined, "Spend Notes before a crew turn.");
      prog.counters.notes = Math.max(0, (prog.counters.notes || 0) - 1);
      t.revealed = true;
      return done({ summary: `spent 1 Notes at ${name(prog)} to reveal ${name(t)}`, revealPid: t.pid });
    }

    // ----- Dusk -----
    case "duskDiscard": {
      need(ph === "Dusk", "Discarding down to seven happens at Dusk.");
      const hand = zone(s, `hand:${seat}`);
      const cards = [...new Set(a.cards || [])];
      hard(cards.every((pid) => hand.includes(pid)), "Discard from your own hand.");
      need(hand.length - cards.length === HAND_LIMIT, `Discard exactly ${hand.length - HAND_LIMIT} to reach ${HAND_LIMIT}.`);
      const res = done({ summary: `chose ${cards.length} card(s) to discard (revealed when both seats have chosen)` });
      s.dusk ||= { discards: {} };
      s.dusk.discards[seat] = cards;
      const waiting = SEATS.filter((k) => zone(s, `hand:${k}`).length > HAND_LIMIT && !s.dusk.discards[k]);
      if (!waiting.length) {
        const shown = [];
        for (const k of SEATS) for (const pid of s.dusk.discards[k] || []) { const c = s.pieces[pid]; if (!c) continue; c.faceUp = true; place(s, pid, `discard:${k}`); shown.push(name(c)); }
        s.dusk.discards = {};
        res.summary += `. Both discarded together: ${shown.join(", ")}`;
        res.public = true;
      } else res.hideAll = true;
      return res;
    }
    case "duskCommit": {
      need(seat === "crew", "The crew commits.");
      need(ph === "Dusk", "The crew commits at Dusk.");
      need(!s.night?.target && !s.night?.declined, "The crew has already chosen tonight.");
      const prog = P(a.pid);
      need(prog.kind === "programme" && prog.zone === "board", "Pick a live program.");
      const friends = [...new Set(a.friends || [])].map(P);
      const kit = [...new Set(a.kit || [])].map(P);
      if (inPrelude(s)) { need(friends.length === 2, "In the prelude the crew commits exactly two friends."); need(kit.length === 0, "The prelude has no carried items."); }
      else need(friends.length >= 1 && friends.length <= 3, "Commit 1 to 3 friends.");
      for (const f of friends) { need(f.kind === "friend" && f.zone === "home:friends", `${name(f)} is not a friend at home.`); need((f.counters.effort || 0) >= 1, `${name(f)} has no available effort.`); }
      need(kit.length <= 2, "Carry at most two items.");
      for (const k of kit) need((k.zone === "home:tools" && cardType(data, k) === "Tool") || (k.zone === "home:helpers" && k.kind === "helper"), `${name(k)} is not a deployed tool or waiting helper.`);
      const out = done({ summary: `committed to ${name(prog)} with ${friends.map(name).join(", ")}${kit.length ? `, carrying ${kit.map(name).join(", ")}` : ""}` });
      for (const q of [...friends, ...kit]) place(s, q.pid, slotOf(prog.pid, "visitors"));
      // Every new job starts again at Approach.
      prog.counters.stage = 0; prog.counters.salvaging = 0;
      s.night = { target: prog.pid, party: friends.map((f) => f.pid), kit: kit.map((k) => k.pid), declined: false, ended: false, attempt: null, attempts: 0, handPlanUsed: false, outcome: null };
      return out;
    }
    case "duskDecline": {
      need(seat === "crew", "The crew declines.");
      need(ph === "Dusk" && !s.night?.target, "Decline at Dusk, before committing.");
      s.night = { declined: true, ended: true };
      return done({ summary: "declined the Night: no job tonight, no overrun and no Fatigue" });
    }
    case "toNight": {
      need(ph === "Dusk", "Night follows Dusk.");
      v.push(...duskProblems(s));
      const out = done({ summary: "" });
      if (s.night?.declined) { s.meta.phase = "Aftermath"; enterPhase(s, data, "Aftermath"); out.summary = "moved to Sign-Off (Night declined)"; }
      else { s.meta.phase = "Night"; out.summary = `began the Night at ${name(s.pieces[s.night.target])}${enterPhase(s, data, "Night")}`; }
      return out;
    }

    // ----- Night -----
    case "nightChallenge": case "nightAnchor": {
      const n = nightReady(s, v, need, seat, "crew");
      if (a.type === "nightAnchor" && inPrelude(s)) v.push("The prelude has no anchors.");
      need(!n?.attempt, "Finish the current attempt first.");
      need(s.players.crew.cues >= 1, "No cues left.");
      const prog = n && s.pieces[n.target];
      hard(prog, "No job tonight.");
      const leader = P(a.leader);
      need(n.party.includes(leader.pid) && leader.zone === slotOf(prog.pid, "visitors"), "The leader must be a committed friend.");
      need((leader.counters.effort || 0) >= 1, `${name(leader)} has no effort to reserve.`);
      need(!leader.counters.stun, `${name(leader)} is Called Away.`);
      let clauses, label, attempt;
      if (a.type === "nightChallenge") {
        const stage = STAGES[prog.counters.stage];
        hard(prog.counters.stage < 3, "All three stages are cleared.");
        const rs = routeState(data, prog, stage, a.route);
        hard(rs.exists, "Pick route A or B.");
        need(rs.open, `Route ${a.route} is closed on ${stage}${rs.row?.tight ? " (tight panel)" : ""}.`);
        clauses = parseReq(rs.req);
        label = `${stage} route ${a.route}`;
        attempt = { kind: "stage", stage, route: a.route };
      } else {
        const fig = P(a.figure);
        need(programmeOf(fig.zone)?.pid === prog.pid, "Work an anchor at tonight's program.");
        need(fig.faceUp || fig.revealed, "The anchor must be face up.");
        need(fig.kind === "specialist" || (fig.kind === "power" || cardType(data, fig) === "Power"), "Anchors are World fixtures and specialists.");
        if (fig.kind !== "specialist") need((fig.counters.strain || 0) < 3, "That fixture is already broken.");
        clauses = parseReq(anchorOf(data, fig));
        label = `the anchor on ${name(fig)}`;
        attempt = { kind: "anchor", figure: fig.pid };
      }
      const out = done({ summary: `declared an attempt on ${label} at ${name(prog)}, led by ${name(leader)} (1 cue spent, 1 effort reserved)` });
      s.players.crew.cues--;
      n.attempts++;
      n.attempt = { ...attempt, leader: leader.pid, clauses, base: clauses.map((c) => ({ ...c })), step: "intervene", suppress: [], blockAssist: [], invoked: [], log: [] };
      return out;
    }
    case "nightIntervene": {
      const n = nightReady(s, v, need, seat, "world");
      const at = n?.attempt;
      hard(at && at.step === "intervene", "No attempt is waiting for a World intervention.");
      const ref = s.pieces[a.source]?.ref;
      const bargain = ref === "W15" || ref === "W32";
      if (bargain) {
        hard(!a.changes?.length && !a.prevent && !a.negate && !a.suppress?.length && !a.blockAssist, "The crew chooses the Plan effect after invocation.");
        if (ref === "W15") hard(advanceTarget(s, data, n.target, a.target), "Name another live program below final.");
      }
      need(s.players.world.responses >= 1, "The World has no responses left.");
      const prog = s.pieces[n.target];
      let price = 0, desc = "";
      if (inPrelude(s) && !(a.source && s.pieces[a.source]?.kind === "helper")) v.push("In the prelude the World intervenes only with an unused local helper.");
      if (a.source) {
        const src = P(a.source);
        if (src.kind === "card" && /Night Plan/.test(cardType(data, src))) {
          const why = worldPlanWindowProblem(data.deckCards[src.ref].text, at, prog, s.players.crew.supplies, s.players.world.supplies);
          if (why) v.push(why);
          if (src.zone === slotOf(prog.pid, "plans")) { price = 0; desc = `invoked prepared ${name(src)}`; }
          else if (src.zone === "hand:world") { need(!n.handPlanUsed, "Only one Plan from hand per Night."); price = data.deckCards[src.ref].cost + 1; desc = `played ${name(src)} from hand (Costly 1)`; n.handPlanUsed = true; }
          else v.push("Invoke a Plan prepared here, or play one from hand.");
          src.faceUp = true; src.revealed = false;
          place(s, src.pid, "table:world"); at.invoked.push(src.pid);
        } else {
          need(programmeOf(src.zone)?.pid === prog.pid, "Intervene with a piece at tonight's program.");
          need(!src.counters.used, `${name(src)} has already been used tonight.`);
          if (src.kind === "power" || cardType(data, src) === "Power") {
            need((src.counters.strain || 0) < 3, "A broken fixture can't intervene.");
            if (a.mode === "overdrive") { need((src.counters.strain || 0) <= 1, "Overdrive is legal at Strain 0 or 1."); price = 1; src.counters.strain = (src.counters.strain || 0) + 1; desc = `overdrove ${name(src)} (+1 Strain)`; }
            else { price = 2; desc = `used ${name(src)} (safe)`; }
          } else if (src.kind === "specialist") { need(at.kind === "stage", "Specialists intervene only on stage Takes."); price = data.specialists[src.ref].pay; desc = `used ${name(src)}`; }
          else if (src.kind === "helper") {
            need(at.kind === "stage", "World helpers only raise stage clauses.");
            price = 1; desc = `used ${name(src)}`;
            if (!a.changes?.length && at.kind === "stage") v.push("A World helper raises an existing stage clause by 1: pick the clause.");
          } else v.push("Pick a fixture, specialist, helper or Night Plan.");
          src.counters.used = 1;
          src.faceUp = true;
        }
      }
      if (a.price != null && +a.price !== price) { desc += ` (price ${+a.price}, printed ${price})`; price = +a.price; }
      pay(s, "world", price, v, "That intervention");
      applyChanges(at, a.changes || [], v);
      const out = done({ summary: `${desc || "intervened"}${a.changes?.length ? `: ${a.changes.map(changeText).join(", ")}` : ""}${a.prevent ? "; Prevent" : ""}${a.negate ? "; Cut Off after allocation" : ""}${a.suppress?.length ? `; talked over ${a.suppress.map((x) => x.pid === "*" ? `every ${x.cap}` : `${name(s.pieces[x.pid])}'s ${x.cap}`).join(", ")}` : ""}${a.note ? ` (${String(a.note).slice(0, 200)})` : ""} — route now ${clauseText(at.clauses)}` });
      spend(s, "world", price);
      s.players.world.responses--;
      if (a.source && isFleeting(data, s.pieces[a.source])) (at.fleeting ||= []).push(a.source);
      at.intervention = { source: a.source || null, desc, prevent: !!a.prevent, negate: !!a.negate, changes: a.changes || [], cancelled: false };
      at.suppress.push(...(a.suppress || []).filter((x) => (x.pid === "*" || s.pieces[x.pid]) && CAPS.includes(x.cap)).map((x) => ({ pid: x.pid, cap: x.cap, by: a.source || null })));
      if (a.blockAssist && CAPS.includes(a.blockAssist)) at.blockAssist.push(a.blockAssist);
      const plan = s.pieces[a.source];
      if (plan?.owner === "world" && isNightPlan(data, plan)) {
        out.summary += floorManagerDrive(s, data, prog, at, plan);
      }
      if (bargain) {
        at.bargain = { ref, named: ref === "W15" ? a.target : null };
        if (at.bargain.named) out.summary += `; named ${name(s.pieces[a.target])}`;
        at.step = "bargain";
      } else at.step = "reply";
      return out;
    }
    case "nightBargain": {
      const n = nightReady(s, v, need, seat, "crew");
      hard(seat === "crew" && n.attempt?.step === "bargain", "Only the crew can choose the pending offer.");
      const choice = bargainOptions(s, data, n).find(option => option.id === a.choice);
      hard(choice, "Choose an available offer on the current panel.");
      n.attempt.bargain.choice = choice;
      refreshOffer(s, data, n);
      n.attempt.step = "reply";
      return done({ summary: `chose ${choice.label} before Reply` });
    }
    case "nightNoIntervene": {
      const n = nightReady(s, v, need, seat, "world");
      hard(n?.attempt?.step === "intervene", "No attempt is waiting for a World intervention.");
      n.attempt.step = "reply";
      return done({ summary: "made no intervention" });
    }
    case "nightReply": {
      const n = nightReady(s, v, need, seat, "crew");
      const at = n?.attempt;
      hard(at && at.step === "reply", "No attempt is waiting for a Reply.");
      if (at.bargain) refreshOffer(s, data, n);
      if (inPrelude(s)) v.push("Nobody has Replies in the prelude.");
      const card = P(a.card);
      hard(card.owner === "crew" && (card.zone === "hand:crew" || card.zone === slotOf(n.target, "plans")), "Play one of the crew's Replies from hand or prepared here.");
      need(isReply(data, card), `${name(card)} is not a Reply.`);
      if (isReply(data, card)) { const why = replyWindowProblem(data.deckCards[card.ref].text, at, n, s.pieces[n.target]); if (why) v.push(why); }
      let price = 0;
      if (card.zone === `hand:crew`) price = data.deckCards[card.ref].cost;
      else need(card.zone === slotOf(n.target, "plans"), "Play a Reply from hand or invoke one prepared here.");
      if (a.price != null) price = +a.price;
      const cancel = a.cancel || card.ref === "C09";
      if (cancel) need(!!at.intervention, "A cancellation Reply needs an intervention.");
      const caps = sourceCaps(data, card);
      if (a.contribution) need(Object.keys(caps).length > 0, "That Reply makes no contribution.");
      pay(s, "crew", price, v, "That Reply");
      if (cancel && at.intervention) {
        at.intervention.cancelled = true;
        at.clauses = at.base.map((c) => ({ ...c })); at.suppress = []; at.blockAssist = [];
      }
      if (a.changes?.length) { applyChanges(at, a.changes, v); at.replyChanges = a.changes; }
      // C16 restores 1 effort to a committed friend who is not leading; C24 removes a committed friend's Fatigue.
      const helped = (card.ref === "C16" || card.ref === "C24") ? P(a.friend) : null;
      if (card.ref === "C16") need(helped && n.party.includes(helped.pid) && helped.pid !== at.leader, "Name a committed friend who is not leading.");
      if (card.ref === "C24") need(helped && n.party.includes(helped.pid) && helped.counters.fatigue, "Name a committed friend with Fatigue.");
      // A contribution Reply must offer a capability on the route, counting pending changes, even if it isn't allocated.
      if (Object.keys(caps).length && !Object.keys(caps).some((c) => at.clauses.some((x) => x.cap === c))) v.push(`${name(card)} offers ${Object.keys(caps).join(" or ")}, which isn't on the route.`);
      const out = done({ summary: `played ${name(card)} as a Reply${cancel ? ", cancelling the intervention" : ""}${a.contribution ? " (contribution: reserves the external slot)" : ""}${a.note ? ` (${String(a.note).slice(0, 200)})` : ""}` });
      spend(s, "crew", price);
      card.faceUp = true; place(s, card.pid, "table:crew"); at.invoked.push(card.pid);
      if (card.ref === "C16") { helped.counters.effort = Math.max(helped.counters.effort || 0, Math.min(EFFORT_CAP, (helped.counters.effort || 0) + 1)); out.summary += `; ${name(helped)} restores 1 effort`; }
      if (card.ref === "C24") { helped.counters.fatigue = 0; out.summary += `; ${name(helped)} is no longer fatigued`; }
      // C17-style Replies reserve the external slot without contributing and fix one capability at allocation.
      const rtext = data.deckCards[card.ref]?.text || "";
      const broadcast = /^Broadcast\./.test(rtext);
      if (broadcast) { n.transmissions = (n.transmissions || 0) + 1; out.summary += "; Broadcast: the crew transmits"; }
      at.reply = { broadcast, card: card.pid, contribution: !!a.contribution, caps, reserve: !!a.contribution || Object.keys(caps).length > 0 || /(Reserve|Uses) the external slot/i.test(rtext), fix: /(fix|name) one required capability/i.test(rtext) };
      out.summary += settleOffer(s, data, n);
      at.step = "allocate";
      return out;
    }
    case "nightNoReply": {
      const n = nightReady(s, v, need, seat, "crew");
      hard(n?.attempt?.step === "reply", "No attempt is waiting for a Reply.");
      if (n.attempt.bargain) refreshOffer(s, data, n);
      const out = done({ summary: "played no Reply" });
      out.summary += settleOffer(s, data, n);
      n.attempt.step = "allocate";
      return out;
    }
    case "nightAllocate": return done(allocate(s, data, seat, a, v, need, hard, P, name));
    case "nightResolve": {
      const n = nightReady(s, v, need, seat, "crew");
      const at = n?.attempt;
      hard(at && at.step === "check", "Allocate first.");
      const prog = s.pieces[n.target];
      const gaps = recheck(s, data, prog, at);
      let summary;
      if (!gaps.length) {
        if (at.kind === "stage") { prog.counters.stage++; summary = `cleared ${at.stage} at ${name(prog)}`; }
        else {
          const fig = s.pieces[at.figure];
          if (fig && fig.kind === "specialist") { summary = `worked the anchor: removed ${name(fig)}`; destroy(s, fig.pid); }
          else if (fig?.counters.strain >= 3) summary = `worked the anchor: ${name(fig)} was already broken`;
          else if (fig) { fig.counters.strain = 3; summary = `worked the anchor: ${name(fig)} breaks in place at Strain 3`; }
        }
      } else if (a.concede) {
        need(at.kind === "stage", "A gap at an anchor always fails: you can't concede it.");
        record(s, "world", gaps.length, `${gaps.length} conceded clause(s) at ${name(prog)}`);
        prog.counters.salvaging = 1; prog.counters.stage++;
        summary = `conceded ${gaps.map((g) => `${g.cap} ${g.need}`).join(", ")} (World records ${gaps.length}) and cleared ${at.stage}; the job is Salvaging`;
      } else { summary = `failed the attempt (${gaps.map((g) => `${g.cap} short by ${g.need - g.have}`).join(", ")})`; n.failedEarlier = true; }
      const out = done({ summary });
      closeAttempt(s, data, n);
      afterCue(s, data, n, out);
      return out;
    }
    case "nightLookIn": {
      const n = nightReady(s, v, need, seat, "crew");
      if (inPrelude(s)) v.push("The prelude has no Look In.");
      need(!n?.attempt, "Finish the current attempt first.");
      need(s.players.crew.cues >= 1, "No cues left.");
      const r = cueReply(s, data, a, v, need, P, name, n, "Look In");
      const out = lookIn(s, data, a, v, need, P, name, n.target, done);
      s.players.crew.cues--;
      if (r) r.apply();
      out.summary += ` (1 cue)${r ? r.text : ""}`;
      afterCue(s, data, n, out);
      return out;
    }
    case "nightWithdraw": {
      const n = nightReady(s, v, need, seat, "crew");
      need(!n?.attempt, "Finish the current attempt first.");
      const f = P(a.friend);
      need(n?.party.includes(f.pid), "Fatigue a party member.");
      const out = done({ summary: `withdrew: ${name(f)} takes Fatigue and the Night ends` });
      f.counters.fatigue = 1;
      endNight(s, data, n, "withdrew");
      return out;
    }

    // ----- Prelude: Before the Schedule -----
    case "preludeHelper": {
      need(inPrelude(s) && s.meta.prelude.night === 1 && ph === "Dawn", "The World places its two prelude helpers before the first prelude Night.");
      need(seat === "world", "The World places the prelude helpers.");
      need(s.meta.prelude.placed < 2, "The World has already placed its two helpers.");
      const prog = P(a.pid);
      need(prog.kind === "programme" && prog.zone === "board" && data.programmes[prog.ref]?.size === "Prelude", "Place it at an opener.");
      const to = slotOf(prog.pid, "support"); const prob = roomProblem(s, data, { kind: "helper" }, to); if (prob) v.push(prob);
      const holding = data.factionHelper[data.programmes[prog.ref].faction];
      const out = done({ summary: `placed a ${data.holdings[holding].helper} helper at ${name(prog)} (${s.meta.prelude.placed + 1} of 2)` });
      create(s, { kind: "helper", ref: holding, owner: "world", bound: true, counters: { used: 0 } }, to);
      s.meta.prelude.placed++;
      return out;
    }
    case "preludeDawn": {
      need(inPrelude(s) && ph === "Dawn", "Prelude Dawn runs at Dawn.");
      const night = s.meta.prelude.night;
      if (night === 1) need(s.meta.prelude.placed >= 2, "The World places two more helpers first.");
      const notes = [];
      if (night === 2) for (const p of live(s)) if (data.programmes[p.ref]?.size === "Prelude" && p.counters.dial < 1) { p.counters.dial = 1; notes.push(`${name(p)} moves to II`); }
      const out = done({ summary: `prelude Night ${night}, Dawn: ${notes.length ? notes.join(", ") + "; " : ""}helper uses reset, each friend's effort raised to 3 (fatigued friends gain none), Fatigue cleared. No Day in the prelude` });
      for (const p of Object.values(s.pieces)) {
        if (p.kind === "helper") p.counters.used = 0;
        if (p.kind === "friend") { if (!p.counters.fatigue) p.counters.effort = Math.max(p.counters.effort || 0, EFFORT_CAP); p.counters.fatigue = 0; p.counters.stun = 0; }
      }
      s.meta.phase = "Dusk"; out.summary += enterPhase(s, data, "Dusk");
      return out;
    }
    case "preludeResidue": {
      need(!!s.meta.residue, "There is no prelude residue to place.");
      need(seat === "world", "The World places the residue helper.");
      const prog = P(a.pid);
      need(prog.kind === "programme" && prog.zone === "board", "Place it at one of the opening programs.");
      const fac = data.programmes[prog.ref]?.faction, holding = fac && data.factionHelper[fac];
      need(!!holding, "That program has no faction helper.");
      const to = slotOf(prog.pid, "support"); const prob = roomProblem(s, data, { kind: "helper" }, to); if (prob) v.push(prob);
      const out = done({ summary: `residue from the prelude: a ${holding ? data.holdings[holding].helper : ""} helper follows the crew in, at ${name(prog)}` });
      if (holding) create(s, { kind: "helper", ref: holding, owner: "world", bound: true, counters: { used: 0 } }, to);
      s.meta.residue = false;
      return out;
    }

    // ----- Aftermath -----
    case "aftermath": {
      need(ph === "Aftermath", "Sign-Off steps run at Sign-Off.");
      need(!s.aftermathDone, "Sign-Off has already run this cycle.");
      if (inPrelude(s)) { const out = done({ summary: "" }); out.summary = runPrelude(s, data); out.snapshot = true; return out; }
      const plan = planAftermath(s, data, a.sacrifice || []);
      if (plan.excess > 0) need(new Set(plan.sacrifice).size === plan.excess && plan.sacrifice.length === plan.excess, `Five programs may remain: the World chooses ${plan.excess} to Bump.`);
      if (plan.excess > 0) need(seat === "world", "The World chooses which programs to Bump.");
      need(!plan.sacrifice.some((pid) => data.programmes[s.pieces[pid]?.ref]?.finale), "A finale can't be bumped.");
      const out = done({ summary: "" });
      out.summary = runAftermath(s, data, plan);
      out.snapshot = true;
      out.extra = { aftermath: plan };
      return out;
    }
  }
  throw new Error(`Unknown rule action ${a.type}`);
}
// ---------- the finale ----------
// A booking falls due the first time the crew Secures or Salvages a program with a Familiar mark,
// or at the Dawn 5 refill if no finale has entered. The World then chooses with "bookFinale".
const FINALE_FIRST_DAWN = 3, FINALE_LAST_DAWN = 5;
function finaleDue(s, by, info = {}) {
  const f = s.meta.finale;
  if (!f || f.due || f.booked || f.entered) return false;
  if (by === "schedule" && s.meta.cycle < FINALE_LAST_DAWN) return false;
  f.due = { by, cycle: s.meta.cycle, ...info };
  return true;
}
// owed: the World must book now. enters: the booked finale must take a place at this Dawn's refill.
export function finaleWaiting(s) {
  const f = s.meta.finale;
  if (!f || f.entered) return { owed: false, enters: false };
  if (!f.booked) return { owed: !!f.due, enters: false };
  const c = s.meta.cycle;
  return { owed: false, enters: c >= FINALE_LAST_DAWN || (c >= FINALE_FIRST_DAWN && zone(s, "board").length < 5) };
}
const byCreation = (x, y) => (x.counters.creation || 0) - (y.counters.creation || 0);
function enterBoard(s, p) {
  place(s, p.pid, "board");
  p.faceUp = true;
  p.counters.dial = 0;
  if (p.counters.creation == null) p.counters.creation = s.meta.nextCreation++;
}
const changeText = (c) => (c.op === "raise" || c.op === "lower" ? `${c.op} ${c.cap} by ${c.by || 1}` : `add ${c.cap} ${c.by || 1}`);
export const clauseText = (cl) => cl.map((c) => `${c.cap} ${c.need}`).join(" + ") || "nothing";
// Interventions and Replies change the route: add a missing clause or raise an existing one. Max 3 clauses at 1–3.
function applyChanges(at, changes, v) {
  for (const c of changes) {
    if (!CAPS.includes(c.cap)) { v.push("Pick a capability."); continue; }
    const by = Math.max(1, Math.min(3, +c.by || 1));
    const ex = at.clauses.find((x) => x.cap === c.cap);
    if (c.op === "lower") {
      if (!ex) { v.push(`“Lower” needs an existing ${c.cap} clause.`); continue; }
      ex.need -= by;
      if (ex.need <= 0) at.clauses.splice(at.clauses.indexOf(ex), 1);
      continue;
    }
    if (c.op === "raise") {
      if (!ex) { v.push(`“Raise” needs an existing ${c.cap} clause.`); continue; }
      if (ex.need >= 3) { v.push(`${c.cap} is already at 3, so raising it changes nothing.`); continue; }
      ex.need = Math.min(3, ex.need + by);
    } else {
      if (ex) { if (ex.need >= 3) v.push(`${c.cap} is already at 3.`); ex.need = Math.min(3, ex.need + by); continue; }
      if (at.clauses.length >= 3) { v.push("A route holds at most three clauses."); continue; }
      at.clauses.push({ cap: c.cap, need: Math.min(3, by) });
    }
  }
}
function advanceTarget(s, data, active, pid) {
  const p = s.pieces[pid];
  return pid !== active && p?.zone === "board" && p.counters.dial < data.programmes[p.ref].positions.length - 1;
}

export function bargainOptions(s, data, n) {
  const at = n.attempt, { ref, named } = at.bargain;
  const voiceOffer = ref === "W15";
  const base = parseReq(routeState(data, s.pieces[n.target], at.stage, at.route).req);
  const options = [];
  if (!voiceOffer || (advanceTarget(s, data, n.target, named) && base.some(c => c.cap === "Voice"))) {
    for (const { cap, need } of base) {
      if (need < 3 && (!voiceOffer || cap === "Voice")) options.push({ id: "raise:" + cap, cap, label: `Raise ${cap} to ${need + 1}` });
    }
    for (const p of live(s)) {
      if (!advanceTarget(s, data, n.target, p.pid) || (voiceOffer ? p.pid !== named : data.programmes[p.ref].faction !== "F2")) continue;
      const suffix = voiceOffer ? " and lower Voice (minimum 1)" : "";
      options.push({ id: "advance:" + p.pid, target: p.pid, label: `Advance ${pieceName(data, p)}${suffix}` });
    }
  }
  return options.length ? options : [{ id: "none", label: "Continue without an effect" }];
}

// Both sides see the pending modification. At Reply, reread the printed row and
// target before committing the move. Cancellation restores this same base.
function refreshOffer(s, data, n) {
  const at = n.attempt, { named } = at.bargain;
  at.base = parseReq(routeState(data, s.pieces[n.target], at.stage, at.route).req);
  at.clauses = at.base.map(c => ({ ...c }));
  const eligible = !named || (advanceTarget(s, data, n.target, named) && at.base.some(c => c.cap === "Voice"));
  at.bargain.eligible = !!eligible;
  applyOfferChanges(at);
}

function applyOfferChanges(at) {
  const { choice, named, eligible } = at.bargain;
  const voice = at.base.find(c => c.cap === "Voice");
  const changes = [];
  if (eligible && choice.cap && at.base.some(c => c.cap === choice.cap && c.need < 3)) changes.push({ op: "raise", cap: choice.cap, by: 1 });
  if (eligible && named && choice.target && voice?.need > 1) changes.push({ op: "lower", cap: "Voice", by: 1 });
  at.intervention.changes = changes;
  applyChanges(at, changes, []);
}

function settleOffer(s, data, n) {
  const at = n.attempt, offer = at.bargain;
  if (!offer || at.intervention.cancelled) return "";
  const pid = offer.choice.target;
  if (!offer.eligible || !advanceTarget(s, data, n.target, pid)) return "";
  const dest = s.pieces[pid];
  dest.counters.dial++;
  const notes = arrive(s, data, pid, dest.counters.dial);
  return `; advanced ${pieceName(data, dest)} to ${data.programmes[dest.ref].positions[dest.counters.dial].pos}${notes.length ? " (" + notes.join("; ") + ")" : ""}`;
}

export function pendingIncrease(at) {
  return !!at.intervention && !at.intervention.cancelled && (at.intervention.changes || []).some(({ cap, op }) =>
    op !== "lower" && (at.clauses.find(c => c.cap === cap)?.need || 0) > (at.base.find(c => c.cap === cap)?.need || 0));
}

// The paid invocation is the event. A later Reply can cancel the Plan's effect.
function floorManagerDrive(s, data, prog, at, plan) {
  const fixtures = s.zones[slotOf(prog.pid, "power")] || [];
  const manager = fixtures.map(pid => s.pieces[pid]).find(p => p.ref === "W02");
  if (!manager || manager.counters.drive || manager.counters.strain >= 3) return "";

  manager.faceUp = true;
  manager.counters.drive = 1;
  const strain = (manager.counters.strain || 0) + 1;
  manager.counters.strain = strain;
  const fired = `; The Floor Manager's Drive fires (Strain ${strain})`;
  if (strain < 3) return fired;
  if (!prog.counters.dial) return fired + "; breaks in place at panel I";

  prog.counters.dial--;
  const program = data.programmes[prog.ref];
  const row = program.positions[prog.counters.dial];
  const retreat = fired + `; breaks and the program retreats to ${row.pos}`;
  if (at.kind !== "stage") return retreat;

  // Keep the declared route. Crew chooses its Reply and allocation on the new panel.
  at.base = parseReq(routeState(data, prog, at.stage, at.route).req);
  at.clauses = at.base.map(c => ({ ...c }));
  const changes = at.intervention.changes;
  const text = data.deckCards[plan.ref].text;
  const windowProblem = worldPlanWindowProblem(text, at, prog, s.players.crew.supplies, s.players.world.supplies);
  const choseFamiliarSignal = plan.ref === "W34" && changes.some(c => c.cap === "Signal");
  const familiar = program.familiar && program.positions.slice(0, prog.counters.dial + 1).some(p => p.pos === program.familiar);
  if (!windowProblem && (!choseFamiliarSignal || familiar)) applyChanges(at, changes, []);
  return retreat + ` — route now ${clauseText(at.clauses)}`;
}

function nightReady(s, v, need, seat, who) {
  need(s.meta.phase === "Night", "That happens at Night.");
  need(seat === who, `That is ${seatName(who)}'s step.`);
  const n = s.night;
  if (!n?.target) throw new Error("No job tonight.");
  if (n.ended) throw new Error("The Night is over.");
  return n;
}
function allocate(s, data, seat, a, v, need, hard, P, name) {
  const n = nightReady(s, v, need, seat, "crew");
  const at = n?.attempt;
  hard(at && at.step === "allocate", "No attempt is waiting for allocation.");
  const prog = s.pieces[n.target];
  if (at.intervention?.prevent && !at.intervention.cancelled) {
    const res = { summary: "the attempt was Prevented: the leader's effort is released and the cue stays spent" };
    if (at.kind === "stage") n.failedEarlier = true;
    closeAttempt(s, data, n);
    afterCue(s, data, n, res);
    return res;
  }
  const leader = s.pieces[at.leader];
  const contribs = (a.contrib || []).map((c) => ({ ...c, p: s.pieces[c.source] })).filter((c) => c.p);
  const assistant = a.assistant ? P(a.assistant) : null;
  if (assistant) {
    need(assistant.pid !== leader.pid && n.party.includes(assistant.pid), "The assistant must be another committed friend.");
    need((assistant.counters.effort || 0) >= 1, `${name(assistant)} has no effort.`);
    need(!assistant.counters.stun, `${name(assistant)} is Called Away.`);
    const ac = contribs.find((c) => c.source === assistant.pid);
    need(ac, "An assistant must make a positive matching contribution.");
    if (ac && at.blockAssist.includes(ac.cap)) v.push(`The assistant is blocked from supplying ${ac.cap}.`);
  }
  const externals = contribs.filter((c) => c.p.kind !== "friend");
  if (at.reply?.reserve) need(!externals.some((c) => c.source !== at.reply.card), `${name(s.pieces[at.reply.card])} reserves the external slot.`);
  let fixed = null;
  if (a.fix) { need(at.reply?.fix, "Only a Reply that fixes a capability can do that."); need(CAPS.includes(a.fix), "Pick the fixed capability."); fixed = a.fix; }
  need(new Set(externals.map((c) => c.source)).size <= 1, "Use at most one external source: a carried tool, a carried helper or a contribution Reply.");
  const seen = new Set();
  for (const c of contribs) {
    need(!seen.has(c.source), `${name(c.p)} supplies one capability per attempt.`); seen.add(c.source);
    if (c.p.kind === "friend") {
      need(c.source === leader.pid || c.source === assistant?.pid, `${name(c.p)} is neither the leader nor the assistant.`);
      if (c.p.counters.stun) v.push(`${name(c.p)} is Called Away.`);
    } else if (c.p.kind === "card" && isReply(data, c.p)) need(at.reply?.card === c.source && at.reply.contribution, "Only this attempt's contribution Reply can contribute.");
    else {
      need(n.kit.includes(c.source) && c.p.zone === slotOf(prog.pid, "visitors"), `${name(c.p)} is not carried tonight.`);
      need(!c.p.counters.used, `${name(c.p)} was already used tonight.`);
      if (c.p.counters.stun) v.push(`${name(c.p)} is Called Away.`);
    }
    const caps = sourceCaps(data, c.p);
    need(caps[c.cap] > 0, `${name(c.p)} has no ${c.cap}.`);
    need(at.clauses.some((x) => x.cap === c.cap), `${c.cap} is not on the route.`);
  }
  // Boost: a fresh contributing friend takes Fatigue for +1.
  let boost = null;
  if (a.boost?.kind) {
    const b = contribs.find((c) => c.source === a.boost.friend && c.p.kind === "friend");
    need(b, "Boost a contributing friend.");
    if (b && a.boost.kind === "fatigue") need(!b.p.counters.fatigue, `${name(b.p)} is already fatigued, so can't push.`);
    need(a.boost.kind === "fatigue", "The only boost is a push.");
    boost = b ? { ...a.boost, cap: b.cap } : null;
  }
  // Totals per clause. Suppressed contributions count zero.
  const tot = {};
  const lines = [];
  let transmitted = false;
  const alloc = [];
  for (const c of contribs) {
    let val = sourceCaps(data, c.p)[c.cap] || 0;
    if (boost && boost.friend === c.source) val += 1;
    alloc.push({ source: c.source, cap: c.cap, val });
    if (talkedOver(at, c.source, c.cap)) { lines.push(`${name(c.p)} ${c.cap} ${val} (talked over)`); val = 0; }
    else lines.push(`${name(c.p)} ${c.cap} ${val}`);
    if (c.cap === "Signal" && !(at.reply?.broadcast && c.source === at.reply.card)) transmitted = true;
    tot[c.cap] = (tot[c.cap] || 0) + val;
  }
  const gaps = at.clauses.filter((x) => x.cap !== fixed && (tot[x.cap] || 0) < x.need).map((x) => ({ ...x, have: tot[x.cap] || 0 }));
  if (fixed) lines.push(`${fixed} fixed by ${name(s.pieces[at.reply.card])}`);
  const negated = at.intervention?.negate && !at.intervention.cancelled;
  const res = { summary: `allocated ${lines.join(", ") || "nothing"}${boost ? " (boost: pushed, Fatigue)" : ""} against ${clauseText(at.clauses)}: ${negated ? "Cut Off after allocation" : gaps.length ? `gaps ${gaps.map((g) => `${g.cap} ${g.have}/${g.need}`).join(", ")}` : "every clause met"}${transmitted && !negated ? "; the crew transmits" : ""}` };
  if (v.length && !a.override) return res; // caller throws
  // Pay: leader 1 effort, assistant 1 effort, mark the external source used, boosts.
  leader.counters.effort = Math.max(0, (leader.counters.effort || 0) - 1);
  if (assistant) assistant.counters.effort = Math.max(0, (assistant.counters.effort || 0) - 1);
  for (const c of externals) if (c.p.kind !== "card" || !isReply(data, c.p)) c.p.counters.used = 1;
  if (boost?.kind === "fatigue") s.pieces[boost.friend].counters.fatigue = 1;
  if (transmitted && !negated) n.transmissions = (n.transmissions || 0) + 1;
  // H20: the first time any Last Passenger is counted in an allocation this game, record 1 World point.
  if (contribs.some((c) => c.p.kind === "helper" && c.p.ref === "H20") && !s.meta.h20Point) { s.meta.h20Point = true; record(s, "world", 1, "H20 Last Passenger counted"); res.summary += "; Last Passenger counted: World records 1 point (once per game)"; }
  for (const c of contribs) if (isFleeting(data, c.p)) (at.fleeting ||= []).push(c.source);
  if (negated) { if (at.kind === "stage") n.failedEarlier = true; closeAttempt(s, data, n); afterCue(s, data, n, res); return res; }
  at.result = { totals: tot, gaps, fixed, alloc };
  at.step = "check";
  return res;
}
function lookIn(s, data, a, v, need, P, name, progPid, done) {
  const f = P(a.friend);
  need(f.kind === "friend", "Pick a friend.");
  need((f.counters.effort || 0) >= 1, `${name(f)} has no effort.`);
  need(!f.counters.stun, `${name(f)} is Called Away.`);
  const prog = P(progPid || a.pid);
  need(prog.kind === "programme" && prog.zone === "board", "Look In at a live program.");
  let what;
  if (a.mode === "reveal") {
    const t = P(a.target);
    need(programmeOf(t.zone)?.pid === prog.pid, "Reveal a piece at that program.");
    need(!t.faceUp && !t.revealed, "That piece is already known.");
    what = `revealing ${pieceName(data, t)}`; // public once revealed
    const out = done({ summary: `looked in at ${name(prog)} with ${name(f)}, ${what}`, revealPid: t.pid });
    t.revealed = true; f.counters.effort--;
    return out;
  }
  need((prog.counters.notes || 0) < NOTES_CAP, `Notes are capped at ${NOTES_CAP} there.`);
  const out = done({ summary: `looked in at ${name(prog)} with ${name(f)}: +1 Notes` });
  prog.counters.notes = Math.min(NOTES_CAP, (prog.counters.notes || 0) + 1); f.counters.effort--;
  return out;
}
// A Reply played to Look In: checked and priced before the cue resolves; its text is carried out by the players.
function cueReply(s, data, a, v, need, P, name, n, on) {
  if (!a.reply) return null;
  const card = P(a.reply);
  need(isReply(data, card) && new RegExp(`^Reply to ${on}`).test(data.deckCards[card.ref]?.text || ""), `${name(card)} is not a Reply to ${on}.`);
  need(card.zone === "hand:crew" || card.zone === slotOf(n.target, "plans"), "Play a Reply from hand or invoke one prepared here.");
  const price = a.replyPrice != null ? +a.replyPrice : card.zone === "hand:crew" ? data.deckCards[card.ref].cost : 0;
  pay(s, "crew", price, v, "That Reply");
  return {
    card,
    text: `, with the Reply ${name(card)}${a.replyNote ? ` (${String(a.replyNote).slice(0, 200)})` : ""}`,
    apply: () => { spend(s, "crew", price); card.faceUp = true; place(s, card.pid, `discard:crew`); },
  };
}
// Changed panels: reread the declared route on the current panel, keep the frozen allocation and the surviving modifiers.
// A suppression names one source's capability, or "*" for every contribution of that capability (W10),
// including one from a Reply played after the intervention.
const talkedOver = (at, pid, cap) => at.suppress.some((x) => (x.pid === pid || x.pid === "*") && x.cap === cap);

// A power that breaks cancels its pending obstruction, including suppression: recompute the frozen allocation without it.
function recheck(s, data, prog, at) {
  const broken = (pid) => { const q = pid && s.pieces[pid]; return !q || ((q.kind === "power" || cardType(data, q) === "Power") && (q.counters.strain || 0) >= 3); };
  const before = at.suppress.length;
  at.suppress = at.suppress.filter((x) => !x.by || !broken(x.by));
  let suppressionChanged = at.suppress.length !== before;
  // ...and its requirement changes: rebuild from the base route plus surviving Reply changes.
  const iv = at.intervention;
  if (iv && !iv.cancelled && iv.source && broken(iv.source) && iv.changes?.length) {
    iv.cancelled = true;
    at.clauses = at.base.map((c) => ({ ...c }));
    if (at.replyChanges?.length) applyChanges(at, at.replyChanges, []);
    suppressionChanged = true;
  }
  let panelChanged = false;
  if (at.kind === "stage" && prog) {
    const rs = routeState(data, prog, at.stage, at.route);
    if (rs.exists) {
      const now = parseReq(rs.req);
      panelChanged = !(now.length === at.base.length && now.every((c) => at.base.some((b) => b.cap === c.cap && b.need === c.need)));
      if (panelChanged && at.bargain) {
        at.base = now;
        at.clauses = now.map(c => ({ ...c }));
        if (!iv.cancelled) applyOfferChanges(at);
        if (at.replyChanges?.length) applyChanges(at, at.replyChanges, []);
      } else if (panelChanged) {
        const mod = (cap) => (at.clauses.find((x) => x.cap === cap)?.need || 0) - (at.base.find((x) => x.cap === cap)?.need || 0);
        const clauses = now.map((c) => ({ cap: c.cap, need: Math.min(3, c.need + mod(c.cap)) })).filter((c) => c.need > 0);
        for (const c of at.clauses) if (!at.base.some((b) => b.cap === c.cap) && !clauses.some((x) => x.cap === c.cap)) clauses.push({ ...c });
        at.base = now; at.clauses = clauses;
      }
    }
  }
  if (!panelChanged && !suppressionChanged) return at.result.gaps;
  let tot = at.result.totals || {};
  if (suppressionChanged && at.result.alloc) {
    tot = {};
    for (const c of at.result.alloc) tot[c.cap] = (tot[c.cap] || 0) + (talkedOver(at, c.source, c.cap) ? 0 : c.val);
    at.result.totals = tot;
  }
  at.result.gaps = at.clauses.filter((x) => x.cap !== at.result.fixed && (tot[x.cap] || 0) < x.need).map((x) => ({ ...x, have: tot[x.cap] || 0 }));
  return at.result.gaps;
}
// The printed window of a World Night Plan used as an intervention.
export function worldPlanWindowProblem(text, at, prog, crewSupplies, worldSupplies) {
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
// The printed timing window of a Reply played on an attempt. Returns a reason when it doesn't fit.
export function replyWindowProblem(text, at, n, prog) {
  const t = String(text || "");
  const stageName = at.kind === "stage" ? at.stage : null;
  const securing = (prog?.counters.stage ?? 0) === 2;
  if (/^Reply to Look In/.test(t)) return "That Reply is played with Look In, not on an attempt.";
  if (/^Reply to a Take/.test(t) && at.kind !== "stage") return "That Reply answers a Take, not an anchor.";
  if (/^Reply to an intervention/.test(t) && !at.intervention) return "That Reply answers an intervention, and there is none.";
  if (/During Securing only/.test(t) && !securing) return "That Reply is for Securing only.";
  if (/Reply on Undertaking or Securing to a pending intervention adding or raising/.test(t)) {
    if (!["Undertaking", "Securing"].includes(stageName)) return "That Reply is for Undertaking or Securing stages.";
    if (!pendingIncrease(at)) return "That Reply needs a pending intervention that adds or raises a requirement.";
  }
  if (/Reply on Approach or an anchor/.test(t) && !(at.kind === "anchor" || stageName === "Approach")) return "That Reply is for Approach or an anchor.";
  if (/Reply on a stage/.test(t) && at.kind !== "stage") return "That Reply is for a stage, not an anchor.";
  if (/after an earlier stage attempt this Night ended without clearing/.test(t) && !n.failedEarlier) return "That Reply needs an earlier stage attempt tonight that ended without clearing.";
  return null;
}
function closeAttempt(s, data, n) {
  for (const pid of n.attempt?.invoked || []) { const c = s.pieces[pid]; if (c) { c.faceUp = true; place(s, pid, `discard:${c.owner}`); } }
  // Once Only pieces are consumed by a paid intervention or committed contribution, even if cancelled or suppressed.
  for (const pid of n.attempt?.fleeting || []) if (s.pieces[pid]) { destroy(s, pid); n.kit = (n.kit || []).filter((k) => k !== pid); }
  n.attempt = null;
}
function afterCue(s, data, n, res) {
  const prog = s.pieces[n.target];
  if (!prog) return;
  if (prog.counters.stage >= 3) {
    n.outcome = prog.counters.salvaging ? "Salvaged" : "Secured";
    res.summary += `. Securing is cleared: the job is ${n.outcome}`;
    endNight(s, data, n, n.outcome);
  } else if (s.players.crew.cues <= 0) {
    record(s, "world", 1, `overrun at ${pieceName(data, prog)}`);
    for (const pid of n.party) { const f = s.pieces[pid]; if (f) f.counters.fatigue = 1; }
    for (const pid of n.kit) { const k = s.pieces[pid]; if (k?.kind === "helper") destroy(s, pid); }
    res.summary += ". The sixth cue ends with stages left: overrun (World records 1, the party is fatigued, carried helpers are removed)";
    endNight(s, data, n, "overrun");
  }
}
function endNight(s, data, n, why) {
  n.ended = true; n.endReason = why; n.attempt = null;
  const prog = s.pieces[n.target];
  if (prog) for (const pid of [...zone(s, slotOf(prog.pid, "visitors"))]) {
    const q = s.pieces[pid];
    if (!q || why === "Secured" || why === "Salvaged") continue; // they go home when the program departs at Aftermath
    place(s, pid, q.kind === "friend" ? "home:friends" : q.kind === "helper" ? "home:helpers" : "home:tools");
  }
  s.meta.phase = "Aftermath";
  enterPhase(s, data, "Aftermath");
}

// ---------- Day actions ----------
function dayAction(s, data, seat, a, v, P, name) {
  const need = (c, m) => { if (!c) v.push(m); return c; };
  need(s.meta.phase === "Day" && s.day, "Day actions happen in the Day.");
  need(s.day?.turn === seat, `It is ${seatName(s.day?.turn)}'s turn.`);
  need(s.players[seat].dayActions >= 1, "No Day actions left: you must pass.");
  const me = s.players[seat];
  const price = (printed) => (a.price != null && Number.isFinite(+a.price) ? Math.max(0, +a.price) : printed);
  const priceNote = (printed, used) => (used !== printed ? ` (price ${used}, printed ${printed})` : "");
  let out;
  const crewOnly = () => need(seat === "crew", "That is a crew action.");
  const worldOnly = () => need(seat === "world", "That is a World action.");
  const finish = (summary, cost = 0) => { out = { summary }; out.cost = cost; };
  switch (a.act) {
    case "supplies": finish(`took 2 Supplies`); out.apply = () => gain(s, seat, 2); break;
    case "draw": finish("drew a card"); out.apply = () => { const k = draw(s, seat, 1); if (!k) out.summary += " (the deck is empty: nothing)"; }; out.privateDraw = true; break;
    case "prepare": {
      const c = P(a.card), prog = P(a.pid);
      need(c.owner === seat && c.zone === `hand:${seat}`, "Prepare a Plan from your hand.");
      need(isNightPlan(data, c), `${name(c)} is not a Night Plan.`);
      need(prog.kind === "programme" && prog.zone === "board", "Prepare at a live program.");
      need(preparedCount(s, seat) < PLAN_LIMIT, `At most ${PLAN_LIMIT} prepared Plans each, unbound ones included.`);
      const printed = data.deckCards[c.ref].cost, cost = pay(s, seat, price(printed), v, "Preparing it");
      finish(`prepared a Plan face down at ${name(prog)}${priceNote(printed, cost)}`, cost);
      out.full = `prepared ${name(c)} face down at ${name(prog)}${priceNote(printed, cost)}`;
      out.apply = () => { c.faceUp = false; place(s, c.pid, slotOf(prog.pid, "plans")); c.counters.marker = s.meta.nextMarker++; c.counters.paid = cost; c.counters.prepCycle = s.meta.cycle; };
      out.hideCard = c.pid;
      break;
    }
    case "reclaim": {
      const c = P(a.card);
      need(c.owner === seat && (/:plans$/.test(c.zone) || c.zone === `unbound:${seat}`), "Reclaim one of your prepared Plans.");
      finish(`reclaimed a prepared Plan to hand`);
      out.full = `reclaimed ${name(c)} to hand`;
      out.apply = () => { const known = c.revealed; place(s, c.pid, `hand:${seat}`); c.faceUp = false; c.revealed = known; c.counters.paid = 0; };
      out.hideCard = c.pid;
      break;
    }
    case "dayPlan": {
      const c = P(a.card);
      need(c.owner === seat && c.zone === `hand:${seat}`, "Play a Day Plan from your hand.");
      need(cardType(data, c) === "Day Plan", `${name(c)} is not a Day Plan.`);
      const printed = data.deckCards[c.ref].cost, cost = pay(s, seat, price(printed), v, "That Day Plan");
      finish(`played ${name(c)}${priceNote(printed, cost)}. Carry out its text, then it is discarded`, cost);
      out.apply = () => { c.faceUp = true; place(s, c.pid, `discard:${seat}`); };
      break;
    }
    case "deploy": {
      const c = P(a.card);
      need(c.owner === seat && c.zone === `hand:${seat}`, "Deploy from your hand.");
      const t = cardType(data, c);
      let to, token = null;
      if (t === "Tool") { need(seat === "crew", "Tools are crew cards."); to = "home:tools"; }
      else if (t === "Power") {
        const prog = P(a.pid); need(prog.kind === "programme" && prog.zone === "board", "Deploy a fixture at a live program.");
        to = slotOf(prog.pid, "power");
        // A power token in this slot can be replaced by its own deck card (r10 Deploy): face, state and attachments carry over.
        token = zone(s, to).map((pid) => s.pieces[pid]).find((q) => q && q.kind === "power" && q.ref === c.ref) || null;
        if (!token) { const prob = roomProblem(s, data, c, to); if (prob) v.push(prob); }
        const dup = Object.values(s.pieces).find((q) => q.pid !== c.pid && q.pid !== token?.pid && q.ref === c.ref && (q.zone === "standby" || programmeOf(q.zone)?.slot === "power"));
        if (dup) v.push(`${name(c)} is Unique: it is already at ${zoneLabel(data, s, dup.zone)}.`);
      } else if (t === "Attachment") {
        const text = data.deckCards[c.ref].text;
        if (/program(me)? attachment/i.test(text)) { const prog = P(a.pid); need(prog.kind === "programme" && prog.zone === "board", "Attach to a live program."); to = slotOf(prog.pid, "attach"); }
        else { const host = P(a.host); const pm = programmeOf(host.zone); need(pm && (host.faceUp || host.revealed) && host.kind !== "helper", "Attach to a face-up figure at a live program."); to = pm ? slotOf(pm.pid, "attach") : null; }
      } else v.push(`${name(c)} is not deployable.`);
      const printed = data.deckCards[c.ref].cost, cost = pay(s, seat, price(printed), v, "Deploying it");
      const faceUpStation = !!s.meta.options?.faceUpStation;
      if (t === "Power" && !token && a.faceUp === false && faceUpStation) v.push("This game uses face-up station personnel: fixtures enter face up.");
      const hiddenPower = t === "Power" && (token ? !(token.faceUp || token.revealed) : a.faceUp === false);
      finish(`deployed ${hiddenPower ? "a face-down fixture" : name(c)}${to ? ` to ${zoneLabel(data, s, to)}` : ""}${token ? ", replacing its token" : ""}${priceNote(printed, cost)}`, cost);
      if (hiddenPower) { out.full = `deployed ${name(c)} face down${to ? ` to ${zoneLabel(data, s, to)}` : ""}${token ? ", replacing its token" : ""}${priceNote(printed, cost)}`; out.secret = true; }
      out.apply = () => {
        if (!to) return;
        if (token) {
          c.faceUp = token.faceUp; c.revealed = token.revealed; c.counters = { ...token.counters };
          for (const q of Object.values(s.pieces)) if (q?.host === token.pid) q.host = c.pid;
          destroy(s, token.pid); place(s, c.pid, to); return;
        } c.faceUp = t !== "Power" || a.faceUp !== false; place(s, c.pid, to); if (t === "Attachment" && a.host) c.host = a.host; if (t === "Power") Object.assign(c.counters, { strain: c.counters.strain || 0, used: 0, drive: 0 }); };
      break;
    }
    case "hire": {
      const h = P(a.holding), info = data.holdings[h.ref];
      need(h.kind === "holding" && info.owner === seat, "Ask at one of your holdings.");
      let to;
      if (seat === "crew") { need(h.zone === "home:holdings", "The crew Asks at holdings at home."); to = "home:helpers"; }
      else { const pm = programmeOf(h.zone); need(pm, "A World holding Asks at its program."); to = pm ? slotOf(pm.pid, "support") : null; }
      if (to) { const prob = roomProblem(s, data, { kind: "helper" }, to); if (prob) v.push(prob); }
      if (h.ref === "H18") need(CAPS.includes(a.cap), "Mark the Club Volunteer's one capability.");
      const printed = info.hire, cost = pay(s, seat, price(printed), v, "Asking");
      finish(`asked for ${info.helper} from ${name(h)}${h.ref === "H18" && a.cap ? ` (${a.cap} 1)` : ""}${priceNote(printed, cost)}`, cost);
      out.apply = () => { if (to) create(s, { kind: "helper", ref: h.ref, owner: seat, bound: seat === "world", cap: h.ref === "H18" ? `${a.cap} 1` : undefined, counters: { used: 0 } }, to); };
      break;
    }
    case "lookIn": {
      crewOnly();
      const res = lookIn(s, data, a, v, need, P, name, null, (r) => r);
      finish(res.summary); out.revealPid = res.revealPid; out.apply = () => {};
      break;
    }
    case "rest": {
      crewOnly();
      const f = P(a.friend); need(f.kind === "friend", "Rest a friend.");
      const cost = pay(s, seat, price(1), v, "Resting");
      finish(`rested ${name(f)}: +1 effort up to ${EFFORT_CAP}`, cost);
      out.apply = () => { f.counters.effort = Math.max(f.counters.effort || 0, Math.min(EFFORT_CAP, (f.counters.effort || 0) + 1)); };
      break;
    }
    case "callOff": {
      crewOnly();
      const f = P(a.friend), t = P(a.target);
      need(f.kind === "friend" && (f.counters.effort || 0) >= 1, "Pay 1 effort from a friend.");
      const isAttach = t.kind === "card" && cardType(data, t) === "Attachment";
      need(t.owner === "world" && (t.kind === "specialist" || t.kind === "helper" || isAttach), "Clear Out removes a World specialist, helper or attachment.");
      const cost = pay(s, seat, price(3), v, "Calling Off");
      finish(`called off ${name(t)} from ${zoneLabel(data, s, t.zone)} (${name(f)} spent 1 effort)`, cost);
      out.apply = () => { f.counters.effort--; if (t.kind === "card") { discardHosted(s, t.pid); t.faceUp = true; place(s, t.pid, "discard:world"); } else destroy(s, t.pid); };
      break;
    }
    case "steer": {
      worldOnly();
      const prog = P(a.pid);
      need(!s.players.world.steer, "Steer once per Day.");
      need(prog.zone === "board" && prog.counters.dial > 0, "Steer a live program above I.");
      const cost = pay(s, seat, price(1), v, "Steering");
      finish(`steered ${name(prog)} back to ${data.programmes[prog.ref].positions[Math.max(0, prog.counters.dial - 1)].pos}`, cost);
      out.apply = () => { prog.counters.dial = Math.max(0, prog.counters.dial - 1); s.players.world.steer = 1; };
      break;
    }
    case "introduce": {
      worldOnly();
      const prog = P(a.pid);
      need(zone(s, "queue").slice(0, 2).includes(prog.pid), "Introduce one of the next two programs in the listings.");
      const cost = pay(s, seat, price(1), v, "Introducing");
      finish(`introduced ${name(prog)} at I`, cost);
      out.apply = () => { enterBoard(s, prog); const n = arrive(s, data, prog.pid, 0); if (n.length) out.summary += ` (${n.join("; ")})`; };
      break;
    }
    case "reroute": {
      worldOnly();
      const p = P(a.piece);
      need(p.owner === "world" && (p.kind === "specialist" || p.kind === "power" || cardType(data, p) === "Power"), "Reroute a World fixture or specialist.");
      need(p.zone === "standby" || programmeOf(p.zone), "Reroute from a live zone or standby.");
      const prog = P(a.pid);
      need(prog.zone === "board", "Reroute to a live program.");
      const to = slotOf(prog.pid, p.kind === "specialist" ? "support" : "power");
      need(p.zone !== to, "Pick a different program.");
      const prob = roomProblem(s, data, p, to); if (prob) v.push(prob);
      const printed = p.kind === "specialist" ? data.specialists[p.ref]?.move ?? 1 : 2; // directory: power Reroute costs 2
      const cost = pay(s, seat, price(printed), v, "Rerouting");
      finish(`rerouted ${visibleTo(s, p, "crew") ? name(p) : "a face-down piece"} to ${name(prog)}${priceNote(printed, cost)}`, cost);
      out.apply = () => { const att = Object.values(s.pieces).filter((q) => q.host === p.pid); place(s, p.pid, to); for (const q of att) place(s, q.pid, slotOf(prog.pid, "attach")); };
      break;
    }
    case "contain": case "demobilise": {
      worldOnly();
      const p = P(a.piece);
      need(p.kind === "power" || cardType(data, p) === "Power", "Pick one of your fixtures.");
      if (a.act === "demobilise") need((p.counters.strain || 0) === 0, "Stand Down a fixture at zero Strain.");
      else need((p.counters.strain || 0) > 0, "Contain a fixture with Strain.");
      const cost = pay(s, seat, price(1), v, a.act === "contain" ? "Containing" : "Standing Down");
      finish(a.act === "contain" ? `contained ${name(p)} (Strain ${p.counters.strain} → ${Math.max(0, (p.counters.strain || 0) - 2)})` : `stood down ${name(p)}`, cost);
      out.apply = () => { if (a.act === "contain") p.counters.strain = Math.max(0, (p.counters.strain || 0) - 2); else if (p.kind === "card") { discardHosted(s, p.pid); p.faceUp = true; place(s, p.pid, "discard:world"); } else destroy(s, p.pid); };
      break;
    }
    case "recruit": {
      worldOnly();
      const prog = P(a.pid), spec = data.specialists[a.ref];
      need(spec, "Pick a specialist.");
      need(prog.zone === "board", "Call In at a live program.");
      need(zone(s, slotOf(prog.pid, "holding")).some((pid) => s.pieces[pid]?.owner === "world"), "Call In only where the World has a holding.");
      const prob = roomProblem(s, data, { kind: "specialist" }, slotOf(prog.pid, "support")); if (prob) v.push(prob);
      if (a.faceDown && s.meta.options?.faceUpStation) v.push("This game uses face-up station personnel: specialists enter face up.");
      const cost = pay(s, seat, price(2), v, "Calling In");
      finish(`recruited ${a.faceDown ? "a face-down specialist" : spec?.name} at ${name(prog)}`, cost);
      out.full = `recruited ${spec?.name} (${a.ref})${a.faceDown ? " face down" : ""} at ${name(prog)}`;
      out.apply = () => { create(s, { kind: "specialist", ref: a.ref, owner: "world", faceUp: !a.faceDown, counters: { used: 0 } }, slotOf(prog.pid, "support")); };
      out.secret = !!a.faceDown;
      break;
    }
    case "seal": {
      worldOnly();
      const prog = P(a.pid);
      need(prog.zone === "board", "Seal at a live program.");
      need(!data.programmes[prog.ref]?.finale, "A finale has one route for each stage and can't be sealed.");
      need(["Approach", "Undertaking", "Securing"].includes(a.stage), "Pick a stage.");
      need(!prog.seals?.[a.stage], "That stage already has a seal.");
      const otherRoute = a.route === "A" ? "B" : "A";
      const rs = routeState(data, prog, a.stage, otherRoute);
      need(rs.exists && rs.open, `Route ${otherRoute} must be open now to seal ${a.route}.`);
      finish(`sealed route ${a.route} of ${a.stage} at ${name(prog)} (adds 1 to a Secure award)`);
      out.apply = () => { prog.seals = { ...(prog.seals || {}), [a.stage]: a.route }; };
      break;
    }
    default: throw new Error("Unknown Day action.");
  }
  if (v.length && !a.override) return out; // blocked: the caller throws before anything changes
  spend(s, seat, out.cost || 0);
  out.apply?.();
  me.dayActions--;
  s.day.passes = 0;
  s.day.turn = other(seat);
  out.summary = `Day action: ${out.summary}`;
  if (out.full) { out.pubSummary = out.summary; out.summary = `Day action: ${out.full}`; }
  return out;
}

// ---------- Aftermath ----------
// Works out every award without changing anything, so the table can show it before it runs.
// What the prelude Aftermath will do: end the prelude (Secured, Salvaged or second Night) or go on to Night 2.
export function planPrelude(s, data) {
  const n = s.night || {};
  const night = s.meta.prelude.night;
  const target = n.target && s.pieces[n.target];
  const finished = target && target.counters.stage >= 3 ? { pid: target.pid, ref: target.ref, name: data.programmes[target.ref].name, outcome: target.counters.salvaging ? "Salvaged" : "Secured" } : null;
  const ends = !!finished || night >= 2;
  const plan = { prelude: true, night, finished, ends, lines: [], headStart: null, residue: false };
  if (!ends) { plan.lines.push(`No opener finished tonight. Prelude Night 2 follows: each opener moves to II.`); return plan; }
  const openers = live(s).filter((p) => data.programmes[p.ref]?.size === "Prelude");
  const info = (ref) => data.programmes[ref].prelude;
  if (finished) plan.lines.push({ title: `${finished.name}: ${finished.outcome}`, text: finished.outcome === "Secured" ? info(finished.ref).secured : info(finished.ref).salvaged });
  if (finished?.outcome === "Secured") {
    for (const p of openers) if (p.pid !== finished.pid) plan.lines.push({ title: `${data.programmes[p.ref].name}: Left behind`, text: info(p.ref).leftBehind });
    plan.headStart = { ref: finished.ref, text: info(finished.ref).headStart };
  } else {
    for (const p of openers) if (p.pid !== finished?.pid) plan.lines.push({ title: `${data.programmes[p.ref].name}: Airs`, text: info(p.ref).conclusion });
    plan.residue = true;
  }
  plan.lines.push({ title: "Closing", text: `${data.prelude.closing} ${finished?.outcome === "Secured" ? data.prelude.closingSecured : data.prelude.closingNone}` });
  return plan;
}
function runPrelude(s, data) {
  const plan = planPrelude(s, data);
  if (!plan.ends) {
    s.meta.prelude.night = 2;
    s.meta.phase = "Dawn"; enterPhase(s, data, "Dawn");
    return "prelude Sign-Off: no opener finished, so prelude Night 2 follows";
  }
  const text = plan.lines.map((l) => (typeof l === "string" ? l : `${l.title}. ${l.text}`)).join(" ");
  const opts = { ...(s.meta.options || {}) }; delete opts.prelude;
  setupGame(s, data, { ...opts, rules: "guided" });
  const head = plan.headStart?.ref;
  if (head === "O1") s.meta.extraDayAction = true;
  if (head === "O2") draw(s, "crew", 1);
  if (head === "O3") s.players.crew.supplies = 7;
  if (plan.residue) s.meta.residue = true;
  s.meta.preludeResult = { finished: plan.finished, headStart: plan.headStart, residue: plan.residue };
  return `the prelude ends. ${text} The match is set up${plan.headStart ? `; Head start: ${plan.headStart.text}` : ""}${plan.residue ? "; residue: the World places one opening program's faction helper at that program" : ""}`;
}
export function planAftermath(s, data, sacrifice = []) {
  const n = s.night || {};
  const target = n.target && s.pieces[n.target];
  const plan = { secure: null, conclusions: [], holds: [], paid: [], recorded: { crew: pendingTotal(s, "crew"), world: pendingTotal(s, "world") }, excess: 0, sacrifice: [], award: { crew: 0, world: 0 }, notes: [] };
  const targetDone = target && target.zone === "board" && target.counters.stage >= 3;
  if (targetDone) {
    const d = data.programmes[target.ref];
    const seals = Object.values(target.seals || {}).filter(Boolean).length;
    plan.secure = target.counters.salvaging ? { pid: target.pid, outcome: "Salvaged", points: 0, name: d.name } : { pid: target.pid, outcome: "Secured", points: d.securePoints + seals, seals, reward: d.reward, name: d.name };
  }
  const liveProgs = live(s).sort(byCreation);
  for (const p of liveProgs) {
    const d = data.programmes[p.ref];
    if (targetDone && p.pid === target.pid) continue;
    if (d.positions[p.counters.dial]?.final) plan.conclusions.push({ pid: p.pid, name: d.name, points: Math.max(0, d.worldPoints - (p.counters.holdPaid ? 1 : 0)), reward: d.reward });
  }
  const departing = new Set([plan.secure?.pid, ...plan.conclusions.map((c) => c.pid)].filter(Boolean));
  for (const p of liveProgs) {
    if (departing.has(p.pid)) continue;
    const d = data.programmes[p.ref];
    const holdIdx = d.hold ? d.positions.findIndex((r) => r.pos === d.hold) : -1;
    if (holdIdx >= 0 && p.counters.dial >= holdIdx && !p.counters.holdPaid) plan.holds.push({ pid: p.pid, name: d.name, points: 1 });
  }
  let cap = 4;
  for (const c of [...plan.conclusions.map((x) => ({ ...x, kind: "conclusion" })), ...plan.holds.map((x) => ({ ...x, kind: "hold" }))]) {
    const pay = Math.min(cap, c.points); cap -= pay;
    plan.paid.push({ ...c, paid: pay });
  }
  const remaining = liveProgs.length - departing.size;
  plan.excess = Math.max(0, remaining - 5);
  plan.sacrifice = sacrifice.filter((pid) => s.pieces[pid]?.zone === "board" && !departing.has(pid));
  plan.award.crew = plan.recorded.crew + (plan.secure?.points || 0);
  plan.award.world = plan.recorded.world + plan.paid.reduce((t, x) => t + x.paid, 0);
  return plan;
}
function runAftermath(s, data, plan) {
  const parts = [];
  s.players.world.responses = 0;
  const depart = (pid, outcome) => {
    const p = s.pieces[pid]; if (!p) return;
    departProgramme(s, data, p, outcome);
  };
  if (plan.secure) {
    const ended = data.programmes[s.pieces[plan.secure.pid]?.ref];
    if (ended?.familiar && !ended.finale && finaleDue(s, "crew", { program: ended.name, outcome: plan.secure.outcome })) parts.push(`${ended.name} carried a Familiar mark: the World books a finale`);
    depart(plan.secure.pid, plan.secure.outcome);
    parts.push(`${plan.secure.name} ${plan.secure.outcome}${plan.secure.outcome === "Secured" ? ` for ${plan.secure.points}${plan.secure.seals ? ` (incl. ${plan.secure.seals} for seals)` : ""}` : ""}`);
    const m = plan.secure.outcome === "Secured" && /Crew gains (H\d\d)/.exec(plan.secure.reward || "");
    if (m) {
      if (zone(s, "home:holdings").length < 4) { create(s, { kind: "holding", ref: m[1], owner: "crew", counters: {} }, "home:holdings"); parts.push(`the crew gains ${data.holdings[m[1]].name}`); }
      else parts.push(`the crew has four holdings: discard one to take ${data.holdings[m[1]].name} (${m[1]}) by hand, or lose it`);
    }
  }
  for (const c of plan.conclusions) depart(c.pid, "Concluded");
  for (const c of plan.conclusions) {
    const m = /World gains (H\d\d)/.exec(c.reward || "");
    if (m) {
      const spot = live(s).sort(byCreation).find((p) => zone(s, slotOf(p.pid, "holding")).length === 0);
      create(s, { kind: "holding", ref: m[1], owner: "world", counters: {} }, spot ? slotOf(spot.pid, "holding") : "standby");
      parts.push(`the World gains ${data.holdings[m[1]].name} ${spot ? `at ${pieceName(data, spot)}` : "in standby"} (it may choose another empty holding slot)`);
    }
  }
  for (const x of plan.paid) {
    if (x.kind === "hold" && x.paid > 0) { const p = s.pieces[x.pid]; if (p) p.counters.holdPaid = 1; }
  }
  if (plan.conclusions.length) parts.push(`aired: ${plan.conclusions.map((c) => c.name).join(", ")}`);
  const paidC = plan.paid.filter((x) => x.kind === "conclusion"), paidH = plan.paid.filter((x) => x.kind === "hold" && x.paid);
  if (plan.paid.length) parts.push(`paid ${plan.paid.reduce((t, x) => t + x.paid, 0)} to the World (cap 4): ${[...paidC.map((x) => `${x.name} ${x.paid}`), ...paidH.map((x) => `${x.name} Ratings ${x.paid}`)].join(", ")}`);
  for (const pid of plan.sacrifice) {
    const d = data.programmes[s.pieces[pid]?.ref];
    if (s.meta.options?.bumpBooksFinale && d?.familiar && !d.finale && finaleDue(s, "bump", { program: d.name, outcome: "Bumped" })) parts.push(`${d.name} carried a Familiar mark: the World books a finale (table option)`);
    depart(pid, "Bumped");
  }
  if (plan.sacrifice.length) parts.push(`Bumped: ${plan.sacrifice.map((pid) => pieceName(data, s.pieces[pid])).join(", ")}`);
  s.players.crew.score += plan.award.crew;
  s.players.world.score += plan.award.world;
  s.pending = { crew: [], world: [] };
  parts.push(`awarded crew +${plan.award.crew}, World +${plan.award.world} → ${s.players.crew.score}–${s.players.world.score}`);
  s.aftermathDone = true;
  const { crew, world } = s.players;
  if (crew.score >= 10 || world.score >= 10 || s.meta.cycle >= 10) {
    const winner = crew.score > world.score ? "crew" : world.score > crew.score ? "world" : "draw";
    s.meta.ended = { at: new Date().toISOString(), winner, reason: crew.score >= 10 || world.score >= 10 ? "Reached 10 points" : "End of cycle 10", by: "table", scores: { crew: crew.score, world: world.score }, cycle: s.meta.cycle, finale: s.meta.finale || null };
    parts.push(`game over: ${winner === "draw" ? "a draw" : seatName(winner) + " wins"}`);
    return `ran Sign-Off: ${parts.join("; ")}`;
  }
  s.meta.cycle++;
  s.meta.phase = "Dawn";
  enterPhase(s, data, "Dawn");
  parts.push(`cycle ${s.meta.cycle} begins at Dawn`);
  return `ran Sign-Off: ${parts.join("; ")}`;
}
// Shared with the free "depart" action.
export function departProgramme(s, data, p, outcome) {
  for (const slot of ["power", "holding", "support", "attach", "plans", "visitors"]) for (const pid of [...zone(s, slotOf(p.pid, slot))]) {
    const q = s.pieces[pid];
    if (!q) continue;
    if (slot === "visitors") { place(s, pid, q.kind === "friend" ? "home:friends" : q.kind === "helper" ? "home:helpers" : "home:tools"); continue; }
    if (slot === "plans") { place(s, pid, `unbound:${q.owner}`); continue; }
    if (q.kind === "helper" || (q.kind === "holding" && q.temp)) { destroy(s, pid); continue; }
    if (q.kind === "holding") { if (outcome === "Secured") destroy(s, pid); else place(s, pid, "standby"); continue; }
    if (q.kind === "card" && slot === "attach") { if (outcome === "Secured" || /program(me)? attachment/i.test(data.deckCards[q.ref]?.text || "")) { q.faceUp = true; place(s, pid, `discard:${q.owner}`); } else place(s, pid, "standby"); continue; }
    if (q.kind === "power" || q.kind === "specialist" || q.kind === "card") { q.faceUp = true; place(s, pid, "standby"); continue; }
    place(s, pid, "standby");
  }
  p.counters.notes = 0; p.seals = {};
  p.outcome = outcome; p.departedCycle = s.meta.cycle;
  place(s, p.pid, "resolved");
}
