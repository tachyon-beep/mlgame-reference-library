// SPDX-License-Identifier: MIT
// Rule-guided play: checks that block, logged overrides, and one cycle from Dawn to the next Dawn.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { newState, setupGame, apply, RuleError, viewFor, create, place, zone, STAGES as STAGES_ } from "../server/game.mjs";
import { parseCaps, planAftermath } from "../server/rules.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const data = JSON.parse(readFileSync(join(HERE, "..", "public", "data", "cards.json"), "utf8"));
function fresh() { const s = newState("r"); setupGame(s, data); return s; }
const blocked = (fn) => { try { fn(); } catch (e) { if (e instanceof RuleError) return e.violations; throw e; } assert.fail("expected the rules to refuse"); };
const byKind = (s, kind, zone) => Object.values(s.pieces).filter((p) => p.kind === kind && (!zone || p.zone === zone));
const board = (s) => s.zones.board.map((pid) => s.pieces[pid]);

test("guided setup starts at Dawn 1 with the opening board in place", () => {
  const s = fresh();
  assert.equal(s.meta.rules, "guided");
  assert.equal(s.meta.phase, "Dawn");
  assert.ok(s.dawn.advanced && s.dawn.arrived && !s.dawn.upkeep);
  blocked(() => apply(s, data, "world", { type: "dawnAdvance" }));
  blocked(() => apply(s, data, "crew", { type: "phase", phase: "Day" }));
  apply(s, data, "crew", { type: "dawnUpkeep" });
  assert.equal(s.meta.phase, "Day");
  assert.equal(s.day.turn, "world", "the World acts first on odd cycles");
  assert.equal(s.players.world.supplies, 8);
  assert.ok(byKind(s, "friend").every((f) => f.counters.effort === 3));
});

test("Day turns alternate, costs are paid, and two passes end the Day", () => {
  const s = fresh();
  apply(s, data, "crew", { type: "dawnUpkeep" });
  const v = blocked(() => apply(s, data, "crew", { type: "dayAct", act: "supplies" }));
  assert.match(v[0], /World's turn/);
  // A free move by the seat not on turn is refused, but can be forced and is logged as an override.
  const friend = byKind(s, "friend", "home:friends")[0];
  blocked(() => apply(s, data, "crew", { type: "counter", pid: friend.pid, key: "effort", delta: 1 }));
  const forced = apply(s, data, "crew", { type: "counter", pid: friend.pid, key: "effort", delta: 1, override: true });
  assert.match(forced.summary, /\[override: .*World's turn/);
  apply(s, data, "world", { type: "dayAct", act: "supplies" });
  assert.equal(s.players.world.supplies, 10);
  assert.equal(s.players.world.dayActions, 3);
  assert.equal(s.day.turn, "crew");
  // Prepare a Night Plan: price paid, face down, marker, and the opponent's log line hides the card.
  const plan = s.zones["hand:crew"].map((pid) => s.pieces[pid]).find((c) => /Night Plan/.test(data.deckCards[c.ref].type));
  if (plan) {
    const prog = board(s)[0];
    const before = s.players.crew.supplies;
    const res = apply(s, data, "crew", { type: "dayAct", act: "prepare", card: plan.pid, pid: prog.pid });
    assert.equal(s.players.crew.supplies, before - data.deckCards[plan.ref].cost);
    assert.equal(plan.zone, `p:${prog.pid}:plans`);
    assert.equal(plan.faceUp, false);
    assert.ok(!res.pub.includes(plan.ref) && res.summary.includes(plan.ref));
  } else apply(s, data, "crew", { type: "dayPass" });
  // Supplies are capped at 12.
  apply(s, data, "world", { type: "dayAct", act: "supplies" });
  assert.equal(s.players.world.supplies, 12);
  apply(s, data, "crew", { type: "dayPass" });
  // The World can't Steer twice in one Day, and needs a programme above I.
  const high = board(s).find((p) => p.counters.dial > 0);
  apply(s, data, "world", { type: "dayAct", act: "steer", pid: high.pid });
  apply(s, data, "crew", { type: "dayPass" });
  blocked(() => apply(s, data, "world", { type: "dayAct", act: "steer", pid: board(s).find((p) => p.counters.dial > 0).pid }));
  apply(s, data, "world", { type: "dayAct", act: "draw" });
  apply(s, data, "crew", { type: "dayPass" });
  assert.equal(s.meta.phase, "Day");
  apply(s, data, "world", { type: "dayPass" });
  assert.equal(s.meta.phase, "Dusk", "two passes in a row end the Day");
  assert.equal(s.players.world.responses, 3);
});

test("room limits and seals follow the directory", () => {
  const s = fresh();
  apply(s, data, "crew", { type: "dawnUpkeep" });
  const withPower = board(s).find((p) => s.zones[`p:${p.pid}:power`]?.length);
  const v = blocked(() => apply(s, data, "world", { type: "spawn", kind: "power", ref: "W01", to: `p:${withPower.pid}:power` }));
  assert.match(v.join(" "), /full/);
  // Seal: the other route must be open now; one seal per stage.
  const prog = board(s)[0];
  apply(s, data, "world", { type: "dayAct", act: "seal", pid: prog.pid, stage: "Securing", route: "A" });
  assert.equal(prog.seals.Securing, "A");
  apply(s, data, "crew", { type: "dayPass" });
  blocked(() => apply(s, data, "world", { type: "dayAct", act: "seal", pid: prog.pid, stage: "Securing", route: "B" }));
});

test("Dusk needs a commitment, and a Night attempt clears, concedes or overruns", () => {
  const s = fresh();
  apply(s, data, "crew", { type: "dawnUpkeep" });
  apply(s, data, "world", { type: "dayPass" }); apply(s, data, "crew", { type: "dayPass" });
  assert.equal(s.meta.phase, "Dusk");
  blocked(() => apply(s, data, "crew", { type: "toNight" }));
  const prog = board(s)[0];
  const friends = byKind(s, "friend", "home:friends");
  blocked(() => apply(s, data, "crew", { type: "duskCommit", pid: prog.pid, friends: friends.slice(0, 4).map((f) => f.pid) }));
  // Pick a friend whose capability fits the current Approach route A, if any; otherwise the first friend.
  const d = data.programmes[prog.ref], row = d.positions[prog.counters.dial];
  const open = row.stages.Approach.find((r) => !(row.tight && r.closedWhenTight));
  const firstClause = open.req.split(" + ")[0].split(" ")[0];
  const leader = friends.find((f) => parseCaps(data.friends.find((x) => x.id === f.ref).caps)[firstClause]) || friends[0];
  apply(s, data, "crew", { type: "duskCommit", pid: prog.pid, friends: [leader.pid] });
  // A refused action restores the table, so look pieces up again by id after one.
  const live = (p) => s.pieces[p.pid];
  assert.equal(live(leader).zone, `p:${prog.pid}:visitors`);
  apply(s, data, "crew", { type: "toNight" });
  assert.equal(s.meta.phase, "Night");
  assert.equal(s.players.crew.cues, 6);
  // Attempt: declare, the World adds a clause, no Reply, allocate, concede.
  apply(s, data, "crew", { type: "nightChallenge", route: open.route, leader: leader.pid });
  assert.equal(s.players.crew.cues, 5);
  assert.throws(() => apply(s, data, "crew", { type: "nightRegroup", friend: leader.pid }), /Unknown action/);
  const extra = ["Wiring", "Privacy", "Voice", "Hands", "Memory", "Signal"].find((c) => !s.night.attempt.clauses.some((x) => x.cap === c));
  apply(s, data, "world", { type: "nightIntervene", changes: [{ op: "add", cap: extra, by: 1 }], note: "test" });
  assert.equal(s.players.world.responses, 2);
  assert.ok(s.night.attempt.clauses.some((x) => x.cap === extra));
  apply(s, data, "crew", { type: "nightNoReply" });
  const cap = Object.keys(parseCaps(data.friends.find((x) => x.id === leader.ref).caps)).find((c) => s.night.attempt.clauses.some((x) => x.cap === c));
  // A friend who is not the leader or assistant can't contribute.
  const res = apply(s, data, "crew", { type: "nightAllocate", contrib: cap ? [{ source: leader.pid, cap }] : [] });
  assert.equal(live(leader).counters.effort, 2, "the leader spends 1 of 3 effort");
  assert.ok(s.night.attempt.result.gaps.length >= 1, res.summary);
  const gaps = s.night.attempt.result.gaps.length;
  apply(s, data, "crew", { type: "nightResolve", concede: true });
  assert.equal(live(prog).counters.stage, 1);
  assert.equal(live(prog).counters.salvaging, 1);
  assert.equal(s.pending.world.reduce((t, x) => t + x.n, 0), gaps);
  // Burn cues down to the last one, then fail an Undertaking attempt: the sixth cue overruns.
  s.players.crew.cues = 1;
  const urow = d.positions[live(prog).counters.dial];
  const uroute = urow.stages.Undertaking.find((r) => !(urow.tight && r.closedWhenTight)).route;
  apply(s, data, "crew", { type: "nightChallenge", route: uroute, leader: leader.pid });
  apply(s, data, "world", { type: "nightNoIntervene" });
  apply(s, data, "crew", { type: "nightNoReply" });
  s.night.attempt.clauses = [{ cap: "Signal", need: 3 }, { cap: "Hands", need: 3 }];
  apply(s, data, "crew", { type: "nightAllocate", contrib: [] });
  apply(s, data, "crew", { type: "nightResolve" });
  assert.equal(s.meta.phase, "Aftermath");
  assert.equal(s.night.endReason, "overrun");
  assert.equal(live(leader).counters.fatigue, 1);
  assert.equal(live(leader).zone, "home:friends");
  const plan = viewFor(s, "crew", data).rules.aftermath;
  assert.equal(plan.recorded.world, gaps + 1);
  // Aftermath awards everything recorded, then the next cycle starts at Dawn.
  const scoreBefore = s.players.world.score;
  apply(s, data, "world", { type: "aftermath" });
  assert.ok(s.players.world.score >= scoreBefore + gaps + 1);
  assert.equal(s.meta.cycle, 2);
  assert.equal(s.meta.phase, "Dawn");
  assert.equal(live(leader).counters.fatigue, 1, "Fatigue stays through Aftermath, until Dawn");
});

test("Dawn 2: advance, refill from the first two queued, then arrivals", () => {
  const s = fresh();
  s.meta.phase = "Aftermath"; s.aftermathDone = false; s.night = { declined: true, ended: true };
  // Put one programme at its final position so it concludes.
  const finPid = board(s)[2].pid;
  const fin = s.pieces[finPid];
  fin.counters.dial = data.programmes[fin.ref].positions.length - 1;
  apply(s, data, "world", { type: "aftermath" });
  assert.equal(fin.zone, "resolved");
  assert.equal(fin.outcome, "Concluded");
  assert.equal(s.meta.phase, "Dawn");
  blocked(() => apply(s, data, "world", { type: "dawnArrivals" }));
  apply(s, data, "world", { type: "dawnAdvance" });
  assert.equal(board(s).length, 3);
  const q = s.zones.queue;
  blocked(() => apply(s, data, "world", { type: "dawnRefill", pid: q[2] }));
  blocked(() => apply(s, data, "crew", { type: "dawnRefill", pid: q[0] }));
  const pick = q[1];
  apply(s, data, "world", { type: "dawnRefill", pid: pick });
  assert.equal(s.pieces[pick].zone, "board");
  assert.equal(s.pieces[pick].counters.dial, 0);
  apply(s, data, "world", { type: "dawnArrivals" });
  assert.ok(s.dawn.arrived);
  // One-turn Fatigue: a fatigued friend gains no effort at Dawn, then all Fatigue clears.
  const fr = Object.values(s.pieces).filter((x) => x.kind === "friend");
  fr[0].counters.fatigue = 1; fr[0].counters.effort = 0;
  fr[1].counters.fatigue = 1; fr[1].counters.effort = 1;
  fr[2].counters.fatigue = 0; fr[2].counters.effort = 0;
  apply(s, data, "crew", { type: "dawnUpkeep" });
  assert.equal(s.day.turn, "crew", "the crew acts first on even cycles");
  assert.equal(fr[0].counters.effort, 0, "a fatigued friend gains no effort at Dawn");
  assert.equal(fr[1].counters.effort, 1, "a fatigued friend keeps the effort they had");
  assert.equal(fr[2].counters.effort, 3, "an unfatigued friend rises to 3");
  assert.ok(fr.every((x) => x.counters.fatigue === 0), "all Fatigue clears at Dawn");
  // Rest is plain effort now: 1 Supply for +1, up to 2.
  apply(s, data, "crew", { type: "dayAct", act: "rest", friend: fr[0].pid });
  assert.equal(fr[0].counters.effort, 1);
});

test("Aftermath pays conclusions and Holds in full, with no cap, and asks the World to Bump past the live count", () => {
  const s = fresh();
  s.meta.phase = "Aftermath"; s.night = { declined: true, ended: true };
  for (const p of board(s)) { const d = data.programmes[p.ref]; p.counters.dial = d.positions.length - 1; }
  const plan = planAftermath(s, data);
  const total = plan.conclusions.reduce((t, c) => t + c.points, 0);
  assert.ok(total > 4, "the due programs are worth more than the old cap of 4");
  assert.equal(plan.paid.reduce((t, x) => t + x.paid, 0), total);
  // Five live programmes (one over the standard four) with none due: the World must Bump one.
  const s2 = fresh();
  s2.meta.phase = "Aftermath"; s2.night = { declined: true, ended: true };
  const extra = s2.zones.queue[0];
  s2.zones.queue.shift(); s2.zones.board.push(extra); s2.pieces[extra].zone = "board"; s2.pieces[extra].counters.creation = 99;
  for (const p of board(s2)) p.counters.dial = 0;
  blocked(() => apply(s2, data, "world", { type: "aftermath" }));
  apply(s2, data, "world", { type: "aftermath", sacrifice: [extra] });
  assert.equal(s2.pieces[extra].outcome, "Bumped");
  assert.equal(board(s2).length, 4);
});

test("a seal adds nothing to a Secure award", () => {
  const s = fresh();
  s.meta.phase = "Aftermath";
  const prog = board(s)[0];
  prog.seals = { Approach: "A", Securing: "B" }; prog.counters.stage = 3;
  s.night = { target: prog.pid, ended: true };
  const plan = planAftermath(s, data);
  assert.equal(plan.secure.outcome, "Secured");
  assert.equal(plan.secure.points, data.programmes[prog.ref].securePoints);
});

test("free tables skip the checks", () => {
  const s = newState("f"); setupGame(s, data, { rules: "free" });
  const f = byKind(s, "friend", "home:friends")[0];
  apply(s, data, "crew", { type: "counter", pid: f.pid, key: "effort", delta: 1 });
  assert.equal(viewFor(s, "crew", data).rules, null);
});

test("allocation limits: one assistant, one external source, boosts and a contribution Reply", () => {
  const s = fresh();
  apply(s, data, "crew", { type: "dawnUpkeep" });
  // Give the crew a deployed tool (C01 Wiring 2) and a contribution Reply (C07 Privacy 2 or Wiring 2) in hand.
  const tool = Object.values(s.pieces).find((p) => p.ref === "C01");
  const reply = Object.values(s.pieces).find((p) => p.ref === "C07");
  s.zones[tool.zone].splice(s.zones[tool.zone].indexOf(tool.pid), 1); tool.zone = "home:tools"; (s.zones["home:tools"] ||= []).push(tool.pid); tool.faceUp = true;
  s.zones[reply.zone].splice(s.zones[reply.zone].indexOf(reply.pid), 1); reply.zone = "hand:crew"; s.zones["hand:crew"].push(reply.pid);
  apply(s, data, "world", { type: "dayPass" }); apply(s, data, "crew", { type: "dayPass" });
  for (const k of ["crew", "world"]) { const h = s.zones[`hand:${k}`]; if (h.length > 7) apply(s, data, k, { type: "duskDiscard", cards: h.filter((pid) => pid !== reply.pid).slice(0, h.length - 7) }); }
  const prog = board(s)[0];
  const [a, b] = byKind(s, "friend", "home:friends");
  apply(s, data, "crew", { type: "duskCommit", pid: prog.pid, friends: [a.pid, b.pid], kit: [tool.pid] });
  apply(s, data, "crew", { type: "toNight" });
  const d = data.programmes[prog.ref], row = d.positions[prog.counters.dial];
  const route = row.stages.Approach.find((r) => !(row.tight && r.closedWhenTight)).route;
  apply(s, data, "crew", { type: "nightChallenge", route, leader: a.pid });
  apply(s, data, "world", { type: "nightIntervene", changes: [{ op: "add", cap: "Wiring", by: 1 }] });
  // The contribution Reply uses the external slot, so the carried tool can't also contribute.
  apply(s, data, "crew", { type: "nightReply", card: reply.pid, contribution: true });
  assert.equal(s.pieces[reply.pid].zone, "table:crew");
  const v = blocked(() => apply(s, data, "crew", { type: "nightAllocate", contrib: [{ source: reply.pid, cap: "Wiring" }, { source: tool.pid, cap: "Wiring" }] }));
  assert.match(v.join(" "), /external/);
  // A boost on a friend who contributes nothing is refused; a non-party friend can't assist.
  const c = byKind(s, "friend", "home:friends")[0];
  blocked(() => apply(s, data, "crew", { type: "nightAllocate", contrib: [{ source: reply.pid, cap: "Wiring" }], assistant: c.pid }));
  const effortB = s.pieces[b.pid].counters.effort;
  const bCap = Object.keys(parseCaps(data.friends.find((x) => x.id === b.ref).caps)).find((k) => s.night.attempt.clauses.some((x) => x.cap === k));
  const contrib = [{ source: reply.pid, cap: "Wiring" }];
  if (bCap) contrib.push({ source: b.pid, cap: bCap });
  apply(s, data, "crew", { type: "nightAllocate", contrib, assistant: bCap ? b.pid : null, boost: bCap ? { kind: "fatigue", friend: b.pid } : undefined });
  assert.equal(s.pieces[a.pid].counters.effort, 2, "the leader pays 1 of 3 effort");
  if (bCap) { assert.equal(s.pieces[b.pid].counters.effort, effortB - 1); assert.equal(s.pieces[b.pid].counters.fatigue, 1, "pushing gives new Fatigue"); }
  assert.ok(s.night.attempt.result.totals.Wiring >= 2);
  apply(s, data, "crew", { type: "nightResolve", concede: false });
  assert.equal(s.pieces[reply.pid].zone, "discard:crew", "invoked Plans are discarded when the attempt closes");
});

test("review fixes: Dawn steps before upkeep, token replacement, Reply changes, eligible Bumps", () => {
  // Dawn 2 upkeep is refused until the survivors advance and arrivals resolve.
  const s = fresh();
  s.meta.phase = "Aftermath"; s.night = { declined: true, ended: true };
  apply(s, data, "world", { type: "aftermath" });
  assert.equal(s.meta.phase, "Dawn");
  assert.match(blocked(() => apply(s, data, "crew", { type: "dawnUpkeep" }))[0], /Dawn steps/);

  // A W01 token is replaced by the W01 card at ordinary cost, keeping its state and attachments.
  const t = fresh();
  apply(t, data, "crew", { type: "dawnUpkeep" });
  const prog = board(t).find((p) => zone(t, `p:${p.pid}:power`).length === 0);
  const token = create(t, { kind: "power", ref: "W01", owner: "world", faceUp: true, counters: { strain: 2, used: 1, drive: 0 } }, `p:${prog.pid}:power`);
  const tokenPid = typeof token === "string" ? token : token.pid;
  const card = Object.values(t.pieces).find((p) => p.kind === "card" && p.ref === "W01");
  place(t, card.pid, "hand:world");
  const before = t.players.world.supplies;
  apply(t, data, "world", { type: "dayAct", act: "deploy", card: card.pid, pid: prog.pid });
  assert.equal(t.pieces[tokenPid], undefined);
  assert.equal(t.pieces[card.pid].zone, `p:${prog.pid}:power`);
  assert.equal(t.pieces[card.pid].counters.strain, 2);
  assert.equal(t.players.world.supplies, before - data.deckCards.W01.cost);

  // Bumping a programme that is already concluding does not satisfy the Bump.
  const b = fresh();
  b.meta.phase = "Aftermath"; b.night = { declined: true, ended: true };
  for (let i = 0; i < 2; i++) { const x = b.zones.queue.shift(); b.zones.board.push(x); b.pieces[x].zone = "board"; b.pieces[x].counters.creation = 99 + i; }
  for (const p of board(b)) p.counters.dial = 0;
  const fin = board(b)[0]; fin.counters.dial = data.programmes[fin.ref].positions.length - 1;
  blocked(() => apply(b, data, "world", { type: "aftermath", sacrifice: [fin.pid] }));
  const other = board(b)[5].pid;
  apply(b, data, "world", { type: "aftermath", sacrifice: [other] });
  assert.equal(b.pieces[other].outcome, "Bumped");
});

test("review fixes 2: new jobs start at Approach, Challenge Replies restore effort or clear Fatigue, attachments leave with a demobilised power", () => {
  const s = fresh();
  apply(s, data, "crew", { type: "dawnUpkeep" });
  // Demobilising a Power card discards what it hosts.
  const prog = board(s).find((p) => zone(s, `p:${p.pid}:power`).length === 0);
  const w01 = Object.values(s.pieces).find((p) => p.kind === "card" && p.ref === "W01");
  const w06 = Object.values(s.pieces).find((p) => p.kind === "card" && p.ref === "W06");
  place(s, w01.pid, `p:${prog.pid}:power`); w01.faceUp = true; w01.counters = { strain: 0, used: 0, drive: 0 };
  place(s, w06.pid, `p:${prog.pid}:attach`); w06.faceUp = true; w06.host = w01.pid;
  apply(s, data, "world", { type: "dayAct", act: "demobilise", piece: w01.pid });
  assert.equal(s.pieces[w06.pid].zone, "discard:world");
  apply(s, data, "crew", { type: "dayPass" }); apply(s, data, "world", { type: "dayPass" });
  assert.equal(s.meta.phase, "Dusk");
  // A programme with old progress starts again at Approach.
  prog.counters.stage = 1; prog.counters.salvaging = 1;
  const f = byKind(s, "friend", "home:friends");
  apply(s, data, "crew", { type: "duskCommit", pid: prog.pid, friends: [f[0].pid, f[1].pid] });
  assert.equal(s.pieces[prog.pid].counters.stage, 0);
  assert.equal(s.pieces[prog.pid].counters.salvaging, 0);
  apply(s, data, "crew", { type: "toNight" });
  // Regroup is gone: no Night action restores effort.
  assert.throws(() => apply(s, data, "crew", { type: "nightRegroup", friend: f[0].pid }), /Unknown action/);
  const c24 = Object.values(s.pieces).find((p) => p.kind === "card" && p.ref === "C24");
  const c16 = Object.values(s.pieces).find((p) => p.kind === "card" && p.ref === "C16");
  place(s, c24.pid, "hand:crew"); place(s, c16.pid, "hand:crew");
  const challenge = () => {
    const row = data.programmes[prog.ref].positions[s.pieces[prog.pid].counters.dial];
    const route = row.stages.Approach.find((r) => !(row.tight && r.closedWhenTight)).route;
    apply(s, data, "crew", { type: "nightChallenge", route, leader: f[0].pid });
    apply(s, data, "world", { type: "nightNoIntervene" });
  };
  // Tea Before the Bus removes a committed friend's Fatigue on a Challenge.
  challenge();
  const tired = s.pieces[f[1].pid]; tired.counters.fatigue = 1;
  blocked(() => apply(s, data, "crew", { type: "nightReply", card: c24.pid, friend: f[0].pid }));
  const before = s.players.crew.supplies;
  apply(s, data, "crew", { type: "nightReply", card: c24.pid, friend: f[1].pid });
  assert.equal(s.pieces[f[1].pid].counters.fatigue, 0);
  assert.equal(s.players.crew.supplies, before - data.deckCards.C24.cost);
  apply(s, data, "crew", { type: "nightAllocate", contrib: [] });
  s.night.attempt.result.gaps = s.night.attempt.result.gaps.length ? s.night.attempt.result.gaps : [{ cap: "Signal", need: 1, have: 0 }];
  apply(s, data, "crew", { type: "nightResolve" });
  // I'll Take the Phone restores 1 effort, up to 3, to a committed friend who is not leading.
  challenge();
  s.pieces[f[1].pid].counters.effort = 0;
  blocked(() => apply(s, data, "crew", { type: "nightReply", card: c16.pid, friend: f[0].pid }));
  apply(s, data, "crew", { type: "nightReply", card: c16.pid, friend: f[1].pid });
  assert.equal(s.pieces[f[1].pid].counters.effort, 1);
});

test("review fixes 3: power Reroute costs 2, and One More Clean Take fixes a clause and holds the external slot", () => {
  const s = fresh();
  apply(s, data, "crew", { type: "dawnUpkeep" });
  const x00 = Object.values(s.pieces).find((p) => p.ref === "X00");
  const dest = board(s).find((p) => zone(s, `p:${p.pid}:power`).length === 0);
  const before = s.players.world.supplies;
  apply(s, data, "world", { type: "dayAct", act: "reroute", piece: x00.pid, pid: dest.pid });
  assert.equal(s.players.world.supplies, before - 2);
  apply(s, data, "crew", { type: "dayPass" }); apply(s, data, "world", { type: "dayPass" });
  const prog = board(s)[0];
  const f = byKind(s, "friend", "home:friends")[0];
  const tool = Object.values(s.pieces).find((p) => p.kind === "card" && data.deckCards[p.ref].type === "Tool");
  place(s, tool.pid, "home:tools"); tool.faceUp = true;
  apply(s, data, "crew", { type: "duskCommit", pid: prog.pid, friends: [f.pid], kit: [tool.pid] });
  apply(s, data, "crew", { type: "toNight" });
  const route = data.programmes[prog.ref].positions[prog.counters.dial].stages.Approach[0].route;
  apply(s, data, "crew", { type: "nightChallenge", route, leader: f.pid });
  apply(s, data, "world", { type: "nightNoIntervene" });
  const c17 = Object.values(s.pieces).find((p) => p.kind === "card" && p.ref === "C17");
  place(s, c17.pid, "hand:crew"); s.players.crew.supplies = 10;
  apply(s, data, "crew", { type: "nightReply", card: c17.pid });
  const toolCap = Object.keys(parseCaps((data.deckCards[tool.ref].text.match(/^Tool\.\s*([^.]*)/) || [])[1]))[0];
  blocked(() => apply(s, data, "crew", { type: "nightAllocate", contrib: [{ source: tool.pid, cap: toolCap }] }));
  // Fix every clause but one by hand: with a single-clause route, fixing it clears the stage with nothing allocated.
  const at = s.night.attempt; at.clauses = [at.clauses[0]];
  apply(s, data, "crew", { type: "nightAllocate", contrib: [], fix: at.clauses[0].cap });
  assert.equal(s.night.attempt.result.gaps.length, 0);
});

test("review fixes 4: hidden token replacement stays secret, face-up variant, Cut Off stops transmission", () => {
  const t = fresh();
  apply(t, data, "crew", { type: "dawnUpkeep" });
  const prog = board(t).find((p) => zone(t, `p:${p.pid}:power`).length === 0);
  create(t, { kind: "power", ref: "W01", owner: "world", faceUp: false, counters: { strain: 0, used: 0, drive: 0 } }, `p:${prog.pid}:power`);
  const card = Object.values(t.pieces).find((p) => p.kind === "card" && p.ref === "W01");
  place(t, card.pid, "hand:world");
  const res = apply(t, data, "world", { type: "dayAct", act: "deploy", card: card.pid, pid: prog.pid });
  assert.doesNotMatch(res.pub || "", new RegExp(data.deckCards.W01.name));
  assert.deepEqual(res.hideFrom, ["crew"]);

  const v = newState("v"); setupGame(v, data, { faceUpStation: true });
  apply(v, data, "crew", { type: "dawnUpkeep" });
  const at = board(v).find((p) => zone(v, `p:${p.pid}:holding`).some((pid) => v.pieces[pid]?.owner === "world"));
  if (at) assert.match(blocked(() => apply(v, data, "world", { type: "dayAct", act: "recruit", pid: at.pid, ref: Object.keys(data.specialists)[0], faceDown: true })).join(" "), /face-up station/);
});

test("review fixes 5: new game clears pending awards; Broadcast transmits on invocation and reserves the slot; anchors refuse specialist interventions; changed panels are reread", () => {
  const s = fresh();
  s.pending = { crew: [], world: [{ n: 1, why: "old overrun" }] };
  setupGame(s, data);
  assert.equal(s.pending, undefined);

  const t = fresh();
  apply(t, data, "crew", { type: "dawnUpkeep" });
  apply(t, data, "world", { type: "dayPass" }); apply(t, data, "crew", { type: "dayPass" });
  const prog = board(t)[0];
  const f = byKind(t, "friend", "home:friends")[0];
  const tool = Object.values(t.pieces).find((p) => p.kind === "card" && data.deckCards[p.ref].type === "Tool");
  place(t, tool.pid, "home:tools"); tool.faceUp = true;
  apply(t, data, "crew", { type: "duskCommit", pid: prog.pid, friends: [f.pid], kit: [tool.pid] });
  apply(t, data, "crew", { type: "toNight" });
  const route = data.programmes[prog.ref].positions[prog.counters.dial].stages.Approach[0].route;
  apply(t, data, "crew", { type: "nightChallenge", route, leader: f.pid });
  apply(t, data, "world", t.night.attempt.clauses.some((x) => x.cap === "Signal") ? { type: "nightNoIntervene" } : { type: "nightIntervene", changes: [{ op: "add", cap: "Signal", by: 1 }] });
  const c08 = Object.values(t.pieces).find((p) => p.kind === "card" && p.ref === "C08");
  place(t, c08.pid, "hand:crew"); t.players.crew.supplies = 10;
  apply(t, data, "crew", { type: "nightReply", card: c08.pid });
  assert.equal(t.night.transmissions, 1);
  assert.match(blocked(() => apply(t, data, "crew", { type: "nightAllocate", contrib: [{ source: tool.pid, cap: Object.keys(parseCaps((data.deckCards[tool.ref].text.match(/^Tool\.\s*([^.]*)/) || [])[1]))[0] }] })).join(" "), /external slot/);
  // Allocate nothing, then the panel changes to an easier route: the frozen allocation is rechecked.
  apply(t, data, "crew", { type: "nightAllocate", contrib: [] });
  const at = t.night.attempt;
  assert.ok(at.result.gaps.length > 0);
  // Pretend the attempt was declared on an older panel that needed only Hands 3.
  at.base = [{ cap: "Hands", need: 3 }]; at.clauses = [{ cap: "Hands", need: 3 }]; at.result.gaps = [{ cap: "Hands", need: 3, have: 0 }];
  const real = data.programmes[prog.ref].positions[t.pieces[prog.pid].counters.dial].stages.Approach.find((r) => r.route === route).req;
  const res = apply(t, data, "crew", { type: "nightResolve" });
  for (const c of real.split(" + ")) assert.match(res.summary, new RegExp(c.split(" ")[0]));
});

test("review fixes 6: Reply windows are checked, and reselecting Night keeps the cues", async () => {
  const { replyWindowProblem } = await import("../server/rules.mjs");
  const text = (id) => data.deckCards[id].text;
  const n = { failedEarlier: false }, prog = { counters: { stage: 0 } };
  assert.match(replyWindowProblem(text("C17"), { kind: "anchor" }, n, prog), /stage/);
  assert.equal(replyWindowProblem(text("C17"), { kind: "stage", stage: "Approach" }, n, prog), null);
  assert.match(replyWindowProblem(text("C10"), { kind: "stage", stage: "Approach" }, n, prog), /Securing/);
  assert.match(replyWindowProblem(text("C14"), { kind: "stage", stage: "Approach" }, n, prog), /earlier/);
  assert.match(replyWindowProblem(text("C09"), { kind: "stage", stage: "Approach" }, n, prog), /intervention/);

  const s = fresh();
  apply(s, data, "crew", { type: "dawnUpkeep" });
  apply(s, data, "world", { type: "dayPass" }); apply(s, data, "crew", { type: "dayPass" });
  const f = byKind(s, "friend", "home:friends")[0];
  apply(s, data, "crew", { type: "duskCommit", pid: board(s)[0].pid, friends: [f.pid] });
  apply(s, data, "crew", { type: "toNight" });
  s.players.crew.cues = 5;
  assert.equal(s.players.crew.cues, 5);
  apply(s, data, "crew", { type: "phase", phase: "Night", auto: true });
  assert.equal(s.players.crew.cues, 5);
});

test("review fixes 7: interventions can lower a clause; contribution Replies must match the route", () => {
  const s = fresh();
  apply(s, data, "crew", { type: "dawnUpkeep" });
  apply(s, data, "world", { type: "dayPass" }); apply(s, data, "crew", { type: "dayPass" });
  const prog = board(s)[0];
  const f = byKind(s, "friend", "home:friends")[0];
  apply(s, data, "crew", { type: "duskCommit", pid: prog.pid, friends: [f.pid] });
  apply(s, data, "crew", { type: "toNight" });
  const route = data.programmes[prog.ref].positions[prog.counters.dial].stages.Approach[0].route;
  apply(s, data, "crew", { type: "nightChallenge", route, leader: f.pid });
  const first = { ...s.night.attempt.clauses[0] };
  const off = ["Wiring", "Privacy", "Voice", "Hands", "Memory", "Signal"].find((c) => !s.night.attempt.clauses.some((x) => x.cap === c) && c !== "Signal");
  apply(s, data, "world", { type: "nightIntervene", changes: [{ op: "add", cap: off, by: 1 }, { op: "lower", cap: first.cap, by: 1 }] });
  const after = s.night.attempt.clauses.find((x) => x.cap === first.cap);
  assert.ok(!after || after.need === first.need - 1);
  // C08 offers only Signal: refused unless Signal is on the route.
  const c08 = Object.values(s.pieces).find((p) => p.kind === "card" && p.ref === "C08");
  place(s, c08.pid, "hand:crew"); s.players.crew.supplies = 10;
  if (!s.night.attempt.clauses.some((x) => x.cap === "Signal")) assert.match(blocked(() => apply(s, data, "crew", { type: "nightReply", card: c08.pid })).join(" "), /isn't on the route/);
});

test("review fixes 8: refusals never name hidden World cards; a broken power's suppression is lifted at the check", () => {
  const s = fresh();
  apply(s, data, "crew", { type: "dawnUpkeep" });
  apply(s, data, "world", { type: "dayPass" }); apply(s, data, "crew", { type: "dayPass" });
  const prog = board(s)[0];
  const f = byKind(s, "friend", "home:friends")[0];
  apply(s, data, "crew", { type: "duskCommit", pid: prog.pid, friends: [f.pid] });
  apply(s, data, "crew", { type: "toNight" });
  const route = data.programmes[prog.ref].positions[prog.counters.dial].stages.Approach[0].route;
  apply(s, data, "crew", { type: "nightChallenge", route, leader: f.pid });
  const fcap = Object.keys(parseCaps(data.friends.find((x) => x.id === f.ref).caps))[0];
  const has = s.night.attempt.clauses.some((x) => x.cap === fcap);
  const x00 = Object.values(s.pieces).find((p) => p.ref === "X00");
  place(s, x00.pid, `p:${prog.pid}:power`); x00.faceUp = true; x00.counters.strain = 0;
  apply(s, data, "world", { type: "nightIntervene", source: x00.pid, changes: has ? [] : [{ op: "add", cap: fcap, by: 1 }], suppress: [{ pid: f.pid, cap: fcap }] });
  const w = Object.values(s.pieces).find((p) => p.kind === "card" && p.zone === "hand:world");
  let msg = "";
  try { apply(s, data, "crew", { type: "nightReply", card: w.pid }); } catch (e) { msg = String(e.violations || e.message); }
  assert.ok(msg && !msg.includes(data.deckCards[w.ref].name), msg);
  apply(s, data, "crew", { type: "nightNoReply" });
  apply(s, data, "crew", { type: "nightAllocate", contrib: [{ source: f.pid, cap: fcap }] });
  assert.equal(s.night.attempt.result.totals[fcap], 0);
  s.pieces[x00.pid].counters.strain = 3; // X00 breaks before the check
  const clause = s.night.attempt.clauses.find((x) => x.cap === fcap);
  const val = parseCaps(data.friends.find((x) => x.id === f.ref).caps)[fcap];
  const res = apply(s, data, "crew", { type: "nightResolve", concede: true });
  if (val >= clause.need) assert.doesNotMatch(res.summary, new RegExp(`(conceded|short).*${fcap}`), res.summary);
  else assert.ok(true);
});

test("review fixes 9: World Plan windows, guided departures go through Aftermath, a broken power's added clause is removed", async () => {
  const { worldPlanWindowProblem } = await import("../server/rules.mjs");
  const text = (id) => data.deckCards[id].text;
  const anchor = { kind: "anchor", clauses: [{ cap: "Signal", need: 1 }] };
  assert.match(worldPlanWindowProblem(text("W11"), anchor, null, 5, 5), /stage/);
  assert.match(worldPlanWindowProblem(text("W11"), { kind: "stage", stage: "Approach", clauses: [{ cap: "Hands", need: 1 }] }, null, 5, 5), /Voice/);
  assert.equal(worldPlanWindowProblem(text("W11"), { kind: "stage", stage: "Approach", clauses: [{ cap: "Voice", need: 1 }] }, null, 5, 5), null);
  assert.equal(worldPlanWindowProblem(text("W30"), anchor, null, 5, 5), null);
  assert.match(worldPlanWindowProblem(text("W12"), anchor, null, 5, 5), /Wiring/);

  const s = fresh();
  const prog = board(s)[0];
  blocked(() => apply(s, data, "crew", { type: "depart", pid: prog.pid, outcome: "Secured", crew: 1, world: 0 }));

  apply(s, data, "crew", { type: "dawnUpkeep" });
  apply(s, data, "world", { type: "dayPass" }); apply(s, data, "crew", { type: "dayPass" });
  const f = byKind(s, "friend", "home:friends")[0];
  apply(s, data, "crew", { type: "duskCommit", pid: prog.pid, friends: [f.pid] });
  apply(s, data, "crew", { type: "toNight" });
  const route = data.programmes[prog.ref].positions[prog.counters.dial].stages.Approach[0].route;
  apply(s, data, "crew", { type: "nightChallenge", route, leader: f.pid });
  const x00 = Object.values(s.pieces).find((p) => p.ref === "X00");
  place(s, x00.pid, `p:${prog.pid}:power`); x00.faceUp = true; x00.counters.strain = 0;
  const off = ["Wiring", "Privacy", "Voice", "Hands", "Memory", "Signal"].find((c) => !s.night.attempt.clauses.some((x) => x.cap === c));
  apply(s, data, "world", { type: "nightIntervene", source: x00.pid, changes: [{ op: "add", cap: off, by: 1 }] });
  apply(s, data, "crew", { type: "nightNoReply" });
  apply(s, data, "crew", { type: "nightAllocate", contrib: [] });
  s.pieces[x00.pid].counters.strain = 3;
  const res = apply(s, data, "crew", { type: "nightResolve" });
  assert.doesNotMatch(res.summary, new RegExp(`${off} short`), res.summary);
});

test("prelude: Before the Schedule sets up three openers, plays Night-only rules without points, then deals the match with a Head start", () => {
  const s = newState("p"); setupGame(s, data, { prelude: true });
  assert.ok(s.meta.prelude && s.meta.prelude.night === 1);
  const openers = board(s);
  assert.deepEqual(openers.map((p) => p.ref), ["O1", "O2", "O3"]);
  assert.equal(byKind(s, "helper").length, 3, "each opener's arriving helper");
  assert.equal(Object.values(s.pieces).filter((p) => p.kind === "card").length, 0, "no decks yet");
  assert.equal(s.players.world.supplies, 3); assert.equal(s.players.crew.supplies, 0); assert.equal(s.players.crew.signal, undefined);
  blocked(() => apply(s, data, "crew", { type: "preludeDawn" }));
  apply(s, data, "world", { type: "preludeHelper", pid: openers[0].pid });
  apply(s, data, "world", { type: "preludeHelper", pid: openers[0].pid });
  blocked(() => apply(s, data, "world", { type: "preludeHelper", pid: openers[1].pid }));
  apply(s, data, "crew", { type: "preludeDawn" });
  assert.equal(s.meta.phase, "Dusk");
  assert.ok(byKind(s, "friend").every((f) => f.counters.effort === 3));
  const target = openers[2]; // O3, with only its arriving helper
  const fr = byKind(s, "friend", "home:friends");
  blocked(() => apply(s, data, "crew", { type: "duskCommit", pid: target.pid, friends: [fr[0].pid] }));
  apply(s, data, "crew", { type: "duskCommit", pid: target.pid, friends: [fr[0].pid, fr[1].pid] });
  apply(s, data, "crew", { type: "toNight" });
  // Concede every stage: Salvaging, no points recorded, the prelude ends at this Aftermath.
  for (let i = 0; i < 3; i++) {
    const p = s.pieces[target.pid];
    const route = data.programmes.O3.positions[0].stages[STAGES_[p.counters.stage]][0].route;
    apply(s, data, "crew", { type: "nightChallenge", route, leader: fr[i % 2].pid });
    apply(s, data, "world", { type: "nightNoIntervene" });
    apply(s, data, "crew", { type: "nightNoReply" });
    apply(s, data, "crew", { type: "nightAllocate", contrib: [] , override: true });
    apply(s, data, "crew", { type: "nightResolve", concede: true });
    if (s.meta.phase === "Aftermath") break;
    s.pieces[fr[0].pid].counters.effort = 2; s.pieces[fr[1].pid].counters.effort = 2;
  }
  assert.equal(s.meta.phase, "Aftermath");
  assert.equal((s.pending?.world || []).length, 0, "the prelude records nothing");
  const plan = viewFor(s, "crew", data).rules.aftermath;
  assert.ok(plan.prelude && plan.ends && plan.finished.outcome === "Salvaged" && plan.residue);
  const res = apply(s, data, "crew", { type: "aftermath" });
  assert.match(res.summary, /prelude ends/);
  assert.equal(s.meta.prelude, undefined);
  assert.equal(s.meta.cycle, 1);
  assert.equal(board(s).length, 4);
  assert.ok(s.meta.residue);
  const prog = board(s).find((p) => zone(s, `p:${p.pid}:support`).length < 4);
  apply(s, data, "world", { type: "preludeResidue", pid: prog.pid });
  assert.ok(!s.meta.residue);
});

test("prelude: a Secured opener gives its Head start; a quiet first Night moves openers to II", () => {
  const s = newState("q"); setupGame(s, data, { prelude: true });
  const ops = board(s);
  apply(s, data, "world", { type: "preludeHelper", pid: ops[0].pid });
  apply(s, data, "world", { type: "preludeHelper", pid: ops[1].pid });
  apply(s, data, "crew", { type: "preludeDawn" });
  apply(s, data, "crew", { type: "duskDecline" });
  apply(s, data, "crew", { type: "toNight" });
  apply(s, data, "crew", { type: "aftermath" });
  assert.equal(s.meta.prelude.night, 2);
  // One-turn Fatigue in the prelude: a fatigued friend gains no effort at Dawn 2, then Fatigue clears.
  const tiredOne = byKind(s, "friend", "home:friends")[5];
  tiredOne.counters.fatigue = 1; tiredOne.counters.effort = 0;
  apply(s, data, "crew", { type: "preludeDawn" });
  assert.ok(board(s).every((p) => p.counters.dial === 1));
  assert.equal(tiredOne.counters.effort, 0);
  assert.equal(tiredOne.counters.fatigue, 0);
  // Mark O1 as cleared and run Aftermath through a committed Night.
  const f = byKind(s, "friend", "home:friends");
  apply(s, data, "crew", { type: "duskCommit", pid: ops[0].pid, friends: [f[0].pid, f[1].pid] });
  apply(s, data, "crew", { type: "toNight" });
  s.pieces[ops[0].pid].counters.stage = 3; s.meta.phase = "Aftermath";
  const plan = viewFor(s, "crew", data).rules.aftermath;
  assert.equal(plan.finished.outcome, "Secured");
  assert.equal(plan.headStart.ref, "O1");
  apply(s, data, "crew", { type: "aftermath" });
  assert.equal(s.meta.extraDayAction, true);
  apply(s, data, "crew", { type: "dawnUpkeep" });
  assert.equal(s.players.crew.dayActions, 5, "O1's head start: one extra Day action on the first Day");
  assert.equal(s.meta.cycle, 1);
});

// ---------- the finale (RC2) ----------
const isFinale = (p) => !!data.programmes[p.ref].finale;
const marked = (p) => !!data.programmes[p.ref].familiar && !isFinale(p);
// Puts a chosen program on the board in place of the first one, as the Night's finished target.
function withTarget(s, pick, salvaging = 0) {
  const all = Object.values(s.pieces).filter((p) => p.kind === "programme" && !isFinale(p));
  const t = all.find(pick);
  if (t.zone !== "board") {
    const out = board(s).find((p) => !marked(p)) || board(s)[0];
    for (const z of [t.zone, "board"]) s.zones[z] = s.zones[z].filter((pid) => pid !== t.pid && pid !== out.pid);
    s.zones.board.push(t.pid); s.zones[t.zone === "board" ? "queue" : t.zone].push(out.pid);
    [t.zone, out.zone] = ["board", t.zone]; t.faceUp = true; t.counters.creation = 50;
  }
  for (const p of board(s)) p.counters.dial = 0;
  t.counters.stage = 3; t.counters.salvaging = salvaging;
  s.meta.phase = "Aftermath"; s.aftermathDone = false; s.night = { target: t.pid, ended: true };
  return t;
}

test("setup keeps three finales beside the listings and out of the shuffle", () => {
  const s = fresh();
  assert.equal(s.zones.finales.length, 3);
  assert.equal(s.zones.queue.length, 13);
  assert.equal(s.zones.boxed.length, 10);
  assert.ok([...s.zones.board, ...s.zones.queue, ...s.zones.boxed].every((pid) => !isFinale(s.pieces[pid])));
  assert.equal(Object.values(data.programmes).filter((d) => d.familiar && !d.finale && d.final).length, 8, "eight marked programs in the shuffle");
});

test("ending a Familiar-marked program makes the World book a finale; it waits for Dawn 3", () => {
  for (const salvaging of [0, 1]) {
    const s = fresh();
    const t = withTarget(s, marked, salvaging);
    apply(s, data, "world", { type: "aftermath" });
    assert.equal(t.outcome, salvaging ? "Salvaged" : "Secured");
    assert.equal(s.meta.finale.due.by, "crew");
    assert.equal(s.meta.cycle, 2);
    apply(s, data, "world", { type: "dawnAdvance" });
    assert.match(blocked(() => apply(s, data, "world", { type: "dawnRefill", pid: s.zones.queue[0] })).join(" "), /books a finale first/);
    blocked(() => apply(s, data, "crew", { type: "bookFinale", pid: s.zones.finales[0] }));
    const pick = s.zones.finales[1];
    const res = apply(s, data, "world", { type: "bookFinale", pid: pick });
    assert.equal(res.extra.finale.by, "crew");
    assert.deepEqual(s.zones.finales, [pick]);
    assert.equal(s.zones.boxed.length, 12);
    blocked(() => apply(s, data, "world", { type: "bookFinale", pid: pick }));
    // Dawn 2 is before the first finale Dawn: the listings refill as usual.
    apply(s, data, "world", { type: "dawnRefill", pid: s.zones.queue[0] });
    apply(s, data, "world", { type: "dawnArrivals" });
    assert.equal(s.meta.finale.entered, null);
    // Dawn 3 with an empty place: the finale goes first.
    const gone = board(s)[0]; s.zones.board.shift(); gone.zone = "resolved"; s.zones.resolved.push(gone.pid);
    s.meta.cycle = 3; s.dawn = { cycle: 3, advanced: true, pending: [], arrived: false, upkeep: false };
    assert.match(blocked(() => apply(s, data, "world", { type: "dawnRefill", pid: s.zones.queue[0] })).join(" "), /finale takes the first empty place/);
    assert.match(blocked(() => apply(s, data, "world", { type: "dawnArrivals" })).join(" "), /finale first/);
    apply(s, data, "world", { type: "dawnRefill", pid: pick });
    assert.equal(s.pieces[pick].zone, "board");
    assert.equal(s.meta.finale.entered, 3);
    apply(s, data, "world", { type: "dawnArrivals" });
  }
});

test("an unmarked program books nothing, and a finale never books another", () => {
  const s = fresh();
  withTarget(s, (p) => !marked(p));
  apply(s, data, "world", { type: "aftermath" });
  assert.equal(s.meta.finale.due, null);
  blocked(() => apply(s, data, "world", { type: "bookFinale", pid: s.zones.finales[0] }));
});

test("Dawn 5 brings a finale in on a full board, and it can't be bumped", () => {
  const s = fresh();
  s.meta.phase = "Aftermath"; s.aftermathDone = false; s.night = { declined: true, ended: true };
  for (const p of board(s)) p.counters.dial = 0;
  s.meta.cycle = 4;
  apply(s, data, "world", { type: "aftermath" });
  assert.equal(s.meta.cycle, 5);
  assert.equal(s.meta.finale.due.by, "schedule");
  apply(s, data, "world", { type: "dawnAdvance" });
  blocked(() => apply(s, data, "world", { type: "dawnArrivals" }));
  const pick = s.zones.finales[0];
  apply(s, data, "world", { type: "bookFinale", pid: pick });
  apply(s, data, "world", { type: "dawnRefill", pid: pick });
  assert.equal(s.zones.board.length, 5);
  apply(s, data, "world", { type: "dawnArrivals" });
  s.meta.phase = "Aftermath"; s.aftermathDone = false; s.night = { declined: true, ended: true };
  for (const p of board(s)) p.counters.dial = 0;
  assert.match(blocked(() => apply(s, data, "world", { type: "aftermath", sacrifice: [pick] })).join(" "), /can't be bumped/);
  s.meta.phase = "Day"; s.turn = "world";
  assert.match(blocked(() => apply(s, data, "world", { type: "dayAct", act: "seal", pid: pick, stage: "Approach", route: "B" })).join(" "), /can't be sealed/);
  for (const stage of ["Approach", "Undertaking", "Securing"]) for (const pos of data.programmes[s.pieces[pick].ref].positions) assert.equal(pos.stages[stage].length, 1);
  s.meta.phase = "Aftermath";
  apply(s, data, "world", { type: "aftermath", sacrifice: [s.zones.board[0]] });
  assert.equal(s.pieces[pick].zone, "board");
});

test("table option: the World bumping a marked program books a finale", () => {
  for (const on of [false, true]) {
    const s = newState("r"); setupGame(s, data, { bumpBooksFinale: on });
    const t = withTarget(s, marked); t.counters.stage = 0; s.night = { declined: true, ended: true };
    const extra = s.zones.queue.find((pid) => !marked(s.pieces[pid]));
    s.zones.queue = s.zones.queue.filter((pid) => pid !== extra); s.zones.board.push(extra); s.pieces[extra].zone = "board"; s.pieces[extra].counters.creation = 99;
    for (const p of board(s)) p.counters.dial = 0;
    apply(s, data, "world", { type: "aftermath", sacrifice: [t.pid] });
    assert.equal(!!s.meta.finale.due, on);
  }
});

test("RC1 card data: desks, Familiar and the Years later reading", () => {
  assert.equal(data.programmes.P10.desk, "The Host");
  assert.equal(data.programmes.P10.familiar, "II");
  assert.equal(data.programmes.P01.familiar, null);
  const y = data.yearsLater;
  for (let i = 1; i <= 30; i++) assert.ok(y.lines[`P${String(i).padStart(2, "0")}`], `line for P${i}`);
  assert.deepEqual(Object.keys(y.codas).sort(), ["P03", "P05", "P15"]);
  assert.ok(y.worldWin.glimpses.length >= 1 && y.crewWin.handover.length >= 1);
  assert.ok(!y.crewWin.handover.some((t) => /CC BY/.test(t)), "credit line is not part of the Handover");
  assert.ok(y.prompts.after && y.prompts.crew && y.prompts.world && y.prompts.draw);
});

test("an attempt-wide suppression (\"*\", as W10 talks over every Signal) also catches contributions named later", () => {
  const s = fresh();
  apply(s, data, "crew", { type: "dawnUpkeep" });
  apply(s, data, "world", { type: "dayPass" }); apply(s, data, "crew", { type: "dayPass" });
  const prog = board(s)[0];
  const f = byKind(s, "friend", "home:friends")[0];
  apply(s, data, "crew", { type: "duskCommit", pid: prog.pid, friends: [f.pid] });
  apply(s, data, "crew", { type: "toNight" });
  const route = data.programmes[prog.ref].positions[prog.counters.dial].stages.Approach[0].route;
  apply(s, data, "crew", { type: "nightChallenge", route, leader: f.pid });
  const fcap = Object.keys(parseCaps(data.friends.find((x) => x.id === f.ref).caps))[0];
  const has = s.night.attempt.clauses.some((x) => x.cap === fcap);
  apply(s, data, "world", { type: "nightIntervene", changes: has ? [] : [{ op: "add", cap: fcap, by: 1 }], suppress: [{ pid: "*", cap: fcap }] });
  assert.deepEqual(s.night.attempt.suppress.map((x) => [x.pid, x.cap]), [["*", fcap]]);
  apply(s, data, "crew", { type: "nightNoReply" });
  apply(s, data, "crew", { type: "nightAllocate", contrib: [{ source: f.pid, cap: fcap }] });
  assert.equal(s.night.attempt.result.totals[fcap], 0);
});

test("difficulty: the live count is four by default, three easier and five harder", () => {
  for (const [opt, n, dials] of [[undefined, 4, [0, 1, 2, 0]], [3, 3, [0, 1, 2]], [5, 5, [0, 1, 2, 0, 1]], [9, 4, [0, 1, 2, 0]]]) {
    const s = newState("d"); setupGame(s, data, opt === undefined ? {} : { liveCount: opt });
    assert.equal(s.meta.options.liveCount, n);
    assert.equal(board(s).length, n);
    assert.deepEqual(board(s).map((p) => p.counters.dial), dials, "I, II, III, I, II cut to the live count");
    assert.equal(s.zones.queue.length, 13);
    // One program over the count must be bumped at Sign-Off; at the count nothing is.
    s.meta.phase = "Aftermath"; s.night = { declined: true, ended: true };
    for (const p of board(s)) p.counters.dial = 0;
    assert.equal(planAftermath(s, data).excess, 0);
    const extra = s.zones.queue.shift(); s.zones.board.push(extra); s.pieces[extra].zone = "board"; s.pieces[extra].counters.creation = 99;
    assert.equal(planAftermath(s, data).excess, 1);
  }
  // A room saved before the choice existed has no liveCount: it played five.
  const old = newState("do"); setupGame(old, data); delete old.meta.options.liveCount;
  old.meta.phase = "Aftermath"; old.night = { declined: true, ended: true };
  for (const p of board(old)) p.counters.dial = 0;
  { const x = old.zones.queue.shift(); old.zones.board.push(x); old.pieces[x].zone = "board"; old.pieces[x].counters.creation = 99; }
  assert.equal(planAftermath(old, data).excess, 0, "five programs are within a legacy room's count");
  // The prelude keeps the chosen live count when it deals the match.
  const p = newState("dp"); setupGame(p, data, { prelude: true, liveCount: 3 });
  assert.equal(p.meta.options.liveCount, 3);
});
