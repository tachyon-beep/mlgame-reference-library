// SPDX-License-Identifier: MIT
// Two simulated players against a real server: setup, hidden hands, moves, undo, departure, logs.
import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, readdirSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import WebSocket from "ws";

const HERE = dirname(fileURLToPath(import.meta.url));
const PORT = 18000 + Math.floor(Math.random() * 1000);
const DATA_DIR = mkdtempSync(join(tmpdir(), "tows-"));
let proc;
before(async () => {
  proc = spawn(process.execPath, [join(HERE, "..", "server", "server.mjs")], { env: { ...process.env, PORT, DATA_DIR, ADMIN_KEY: "testkey" }, stdio: "pipe" });
  await new Promise((r) => proc.stdout.on("data", (d) => /TOWS table/.test(d) && r()));
});
after(() => proc.kill());

function client(seat, name) {
  const ws = new WebSocket(`ws://localhost:${PORT}/ws`);
  const c = { ws, seat, state: null, feed: [], errors: [], waiters: [] };
  ws.on("message", (b) => {
    const m = JSON.parse(b);
    if (m.type === "joined") c.token = m.token;
    if (m.type === "state") { c.state = m.state; c.feed = m.feed; }
    if (m.type === "error") c.errors.push(m.message);
    c.waiters.splice(0).forEach((f) => f());
  });
  c.open = new Promise((r) => ws.on("open", r)).then(() => ws.send(JSON.stringify({ type: "join", room: "test-room", seat, name })));
  c.next = () => new Promise((r) => c.waiters.push(r));
  c.act = async (action) => { const p = c.next(); ws.send(JSON.stringify({ type: "action", action })); await p; await new Promise((r) => setTimeout(r, 30)); };
  return c;
}

test("two seats play on one table", async () => {
  const crew = client("crew", "Ana"), world = client("world", "Ben");
  await crew.open; await world.open; await new Promise((r) => setTimeout(r, 100));
  await crew.act({ type: "setup", options: { rules: "free" } });
  const s = crew.state;
  assert.equal(s.zones.board.length, 4, "the standard live count");
  assert.equal(s.zones.queue.length, 13);
  assert.equal(s.zones.boxed.count, 10);
  assert.equal(s.zones.finales.length, 3, "the three finales wait face up beside the listings");
  assert.equal(s.zones["hand:crew"].length, 5);
  assert.equal(s.zones["deck:crew"].count, 35);
  assert.equal(s.players.crew.supplies, 5);
  assert.equal(s.players.crew.signal, undefined);
  // Archivist at the second programme.
  const second = s.zones.board[1];
  assert.equal(s.pieces[s.zones[`p:${second}:power`][0]].ref, "X00");
  // Dials I, II, III, I, II.
  assert.deepEqual(s.zones.board.map((pid) => s.pieces[pid].counters.dial), [0, 1, 2, 0]);
  // Hidden information: the crew sees its own hand and not the World's.
  for (const pid of s.zones["hand:crew"]) assert.ok(s.pieces[pid].ref?.startsWith("C"));
  for (const pid of s.zones["hand:world"]) { assert.equal(s.pieces[pid].ref, undefined); assert.ok(s.pieces[pid].hidden); }
  assert.ok(!Array.isArray(s.zones["deck:world"]));
  // World prepares a Plan face down: crew must not learn it.
  const wcard = world.state.zones["hand:world"][0];
  const target = world.state.zones.board[0];
  await world.act({ type: "move", pid: wcard, to: `p:${target}:plans`, faceUp: false });
  const seen = crew.state.pieces[wcard];
  assert.ok(seen.hidden && seen.ref === undefined, "crew cannot see a face-down World Plan");
  assert.ok(world.state.pieces[wcard].ref, "World sees its own Plan");
  assert.ok(!crew.feed.at(-1).text.includes(world.state.pieces[wcard].ref), "crew's log line hides the card");
  assert.ok(world.feed.at(-1).text.includes(world.state.pieces[wcard].ref), "World's log line names the card");
  // The crew touching a hidden World Plan must not learn its name from its own log line.
  await crew.act({ type: "counter", pid: wcard, key: "used", value: 1 });
  assert.ok(!crew.feed.at(-1).text.includes(world.state.pieces[wcard].ref), "crew's own action on a hidden piece stays redacted");
  assert.ok(world.feed.at(-1).text.includes(world.state.pieces[wcard].ref));
  await crew.act({ type: "undo" });
  assert.ok(!crew.feed.at(-1).text.includes(world.state.pieces[wcard].ref), "undo of that action stays redacted");
  // Reveal keeps it face down but tells the crew.
  await world.act({ type: "reveal", pid: wcard });
  assert.equal(crew.state.pieces[wcard].ref, world.state.pieces[wcard].ref);
  // Hidden specialist spawn.
  await world.act({ type: "spawn", kind: "specialist", ref: "S07", to: `p:${target}:support`, faceUp: false });
  const hid = world.state.zones[`p:${target}:support`].find((pid) => world.state.pieces[pid].ref === "S07");
  assert.ok(hid && crew.state.pieces[hid].hidden);
  // Crew moves a friend to the programme and spends effort.
  const heather = crew.state.zones["home:friends"].find((pid) => crew.state.pieces[pid].ref === "F-HEATHER");
  await crew.act({ type: "counter", pid: heather, key: "effort", value: 2 });
  await crew.act({ type: "move", pid: heather, to: `p:${target}:visitors` });
  assert.equal(world.state.pieces[heather].zone, `p:${target}:visitors`);
  // Undo: only your own last action.
  await world.act({ type: "undo" });
  assert.match(world.errors.at(-1), /other player's/);
  await crew.act({ type: "undo" });
  assert.equal(world.state.pieces[heather].zone, "home:friends");
  // Dial forward brings arrivals; Dawn upkeep gives income and a card.
  await world.act({ type: "phase", phase: "Day", auto: true });
  await world.act({ type: "dawnUpkeep" });
  assert.equal(world.state.players.world.supplies, 8);
  assert.equal(crew.state.zones["hand:crew"].length, 6);
  assert.equal(crew.state.pieces[heather].counters.effort, 3);
  await crew.act({ type: "draw", seat: "crew", n: 1 });
  assert.equal(crew.state.zones["hand:crew"].length, 7);
  // Depart: World concludes the target, points scored, Plan becomes unbound, helpers vanish.
  await world.act({ type: "depart", pid: target, outcome: "Concluded", points: { world: 2 } });
  assert.equal(world.state.players.world.score, 2);
  assert.ok(world.state.zones.resolved.includes(target));
  assert.ok(world.state.zones["unbound:world"].includes(wcard));
  assert.ok(world.state.zones.standby.includes(hid), "specialist to standby");
  // Notes and end game, then log download.
  await crew.act({ type: "note", text: "Is the hold paid before conclusion?", tag: "rules-question" });
  const denied = await fetch(`http://localhost:${PORT}/api/log/test-room?token=${crew.token}`);
  assert.equal(denied.status, 403);
  await crew.act({ type: "endGame", winner: "world", reason: "Stopped early" });
  await crew.act({ type: "survey", answers: { fun: "4", confusing: "Holds" } });
  const res = await fetch(`http://localhost:${PORT}/api/log/test-room?token=${crew.token}`);
  assert.equal(res.status, 200);
  const lines = (await res.text()).trim().split("\n").map((l) => JSON.parse(l));
  assert.ok(lines.some((e) => e.action === "depart" && e.extra.outcome === "Concluded"));
  assert.ok(lines.some((e) => e.action === "note" && e.extra.tag === "rules-question"));
  assert.ok(lines.some((e) => e.action === "endGame" && e.extra.winner === "world"));
  assert.ok(lines.some((e) => e.type === "snapshot"));
  assert.ok(lines.some((e) => e.action === "survey"));
  const admin = await fetch(`http://localhost:${PORT}/admin?key=testkey`);
  assert.match(await admin.text(), /download/);
  // Seat protection: a third person can't take a connected seat.
  const intruder = client("crew", "Eve"); await intruder.open; await new Promise((r) => setTimeout(r, 100));
  assert.match(intruder.errors[0] || "", /already sitting/);
  // A socket can't join a second time (which would keep it subscribed to the first room).
  const spy = client("spectator", "Spy"); await spy.open; await new Promise((r) => setTimeout(r, 100));
  spy.ws.send(JSON.stringify({ type: "join", room: "other-room", seat: "world", name: "Spy" }));
  await new Promise((r) => setTimeout(r, 100));
  assert.match(spy.errors.at(-1) || "", /Already at a table/);
  for (const pid of spy.state.zones["hand:world"]) assert.ok(spy.state.pieces[pid].hidden);
  // An oversized frame closes that socket only.
  const big = new WebSocket(`ws://localhost:${PORT}/ws`);
  await new Promise((r) => big.on("open", r));
  big.on("error", () => {});
  big.send("x".repeat(70 * 1024));
  await new Promise((r) => big.on("close", r));
  spy.ws.close();
  // Malformed paths are rejected without taking the server down.
  assert.equal((await fetch(`http://localhost:${PORT}/%ZZ`)).status, 400);
  assert.equal(await (await fetch(`http://localhost:${PORT}/healthz`)).text(), "ok");
  for (const c of [crew, world, intruder]) c.ws.close();
  assert.ok(readdirSync(join(DATA_DIR, "rooms")).includes("test-room.json"));
});

test("a power called twice in one Dawn advance stays with the first caller", async () => {
  const { newState, setupGame, apply } = await import("../server/game.mjs");
  const data = JSON.parse(readFileSync(join(HERE, "..", "public", "data", "cards.json"), "utf8"));
  const s = newState("unit");
  setupGame(s, data, { rules: "free" });
  // Put P17 and P20 (both call W02 at IV) on the board at III, P17 first in creation order.
  const live = s.zones.board.map((pid) => s.pieces[pid]);
  live[0].ref = "P17"; live[1].ref = "P20";
  for (const p of live) p.counters.dial = 2;
  for (const p of live.slice(0, 2)) s.zones[`p:${p.pid}:power`] = [];
  for (const [pid, q] of Object.entries(s.pieces)) if (q.kind === "power") { delete s.pieces[pid]; }
  apply(s, data, "world", { type: "advanceAll" });
  const w02 = Object.values(s.pieces).filter((q) => q.kind === "power" && q.ref === "W02");
  assert.equal(w02.length, 1);
  assert.equal(w02[0].zone, `p:${live[0].pid}:power`);
});

test("an arrival summons a deployed Power card instead of making a second one", async () => {
  const { newState, setupGame, apply } = await import("../server/game.mjs");
  const data = JSON.parse(readFileSync(join(HERE, "..", "public", "data", "cards.json"), "utf8"));
  const s = newState("unit2");
  setupGame(s, data, { rules: "free" });
  const [a, b] = s.zones.board;
  const card = Object.values(s.pieces).find((q) => q.kind === "card" && q.ref === "W02");
  apply(s, data, "world", { type: "move", pid: card.pid, to: `p:${a}:power` });
  s.pieces[card.pid].counters.strain = 2;
  s.pieces[b].ref = "P17"; s.pieces[b].counters.dial = 2; s.zones[`p:${b}:power`] = [];
  apply(s, data, "world", { type: "counter", pid: b, key: "dial", delta: 1, arrivals: true });
  const w02 = Object.values(s.pieces).filter((q) => q.ref === "W02");
  assert.equal(w02.length, 1);
  assert.equal(w02[0].zone, `p:${b}:power`);
  assert.equal(w02[0].counters.strain, 2);
});

test("drawing from an empty deck names no cards; Dawn clears Called Away on items", async () => {
  const { newState, setupGame, apply } = await import("../server/game.mjs");
  const data = JSON.parse(readFileSync(join(HERE, "..", "public", "data", "cards.json"), "utf8"));
  const s = newState("unit3");
  setupGame(s, data, { rules: "free" });
  s.zones["deck:crew"] = [];
  const r = apply(s, data, "crew", { type: "draw", seat: "crew", n: 1 });
  assert.match(r.summary, /drew 0 card\(s\): $/);
  const tool = s.pieces[s.zones["hand:crew"][0]];
  tool.counters.stun = 1;
  apply(s, data, "crew", { type: "dawnUpkeep" });
  assert.equal(tool.counters.stun, 0);
});

test("a programme attachment is discarded when its programme concludes; a figure attachment goes to standby", async () => {
  const { newState, setupGame, apply } = await import("../server/game.mjs");
  const data = JSON.parse(readFileSync(join(HERE, "..", "public", "data", "cards.json"), "utf8"));
  const s = newState("unit4");
  setupGame(s, data, { rules: "free" });
  const prog = s.zones.board[0];
  const card = (ref) => Object.values(s.pieces).find((q) => q.kind === "card" && q.ref === ref);
  apply(s, data, "world", { type: "move", pid: card("W26").pid, to: `p:${prog}:attach` });
  apply(s, data, "world", { type: "move", pid: card("W25").pid, to: `p:${prog}:attach` });
  apply(s, data, "world", { type: "depart", pid: prog, outcome: "Concluded" });
  assert.equal(card("W26").zone, "discard:world");
  assert.equal(card("W25").zone, "standby");
});

test("a summoned power brings the attachments hosted on it", async () => {
  const { newState, setupGame, apply } = await import("../server/game.mjs");
  const data = JSON.parse(readFileSync(join(HERE, "..", "public", "data", "cards.json"), "utf8"));
  const s = newState("unit5");
  setupGame(s, data, { rules: "free" });
  const [a, b] = s.zones.board;
  const card = (ref) => Object.values(s.pieces).find((q) => q.kind === "card" && q.ref === ref);
  s.zones[`p:${a}:power`] = [];
  apply(s, data, "world", { type: "move", pid: card("W02").pid, to: `p:${a}:power` });
  apply(s, data, "world", { type: "move", pid: card("W06").pid, to: `p:${a}:attach` });
  apply(s, data, "world", { type: "host", pid: card("W06").pid, host: card("W02").pid });
  s.pieces[b].ref = "P17"; s.pieces[b].counters.dial = 2; s.zones[`p:${b}:power`] = [];
  apply(s, data, "world", { type: "counter", pid: b, key: "dial", delta: 1, arrivals: true });
  assert.equal(card("W02").zone, `p:${b}:power`);
  assert.equal(card("W06").zone, `p:${b}:attach`);
});

test("discarded attachments lose their host; hidden hosts stay hidden in the log", async () => {
  const { newState, setupGame, apply } = await import("../server/game.mjs");
  const data = JSON.parse(readFileSync(join(HERE, "..", "public", "data", "cards.json"), "utf8"));
  const s = newState("unit6");
  setupGame(s, data, { rules: "free" });
  const [a, b] = s.zones.board;
  const card = (ref) => Object.values(s.pieces).find((q) => q.kind === "card" && q.ref === ref);
  s.zones[`p:${a}:power`] = [];
  apply(s, data, "world", { type: "move", pid: card("W02").pid, to: `p:${a}:power` });
  apply(s, data, "world", { type: "move", pid: card("W06").pid, to: `p:${a}:attach` });
  apply(s, data, "world", { type: "host", pid: card("W06").pid, host: card("W02").pid });
  apply(s, data, "world", { type: "depart", pid: a, outcome: "Secured" });
  assert.equal(card("W06").zone, "discard:world");
  assert.equal(card("W06").host, null);
  s.pieces[b].ref = "P17"; s.pieces[b].counters.dial = 2; s.zones[`p:${b}:power`] = [];
  apply(s, data, "world", { type: "counter", pid: b, key: "dial", delta: 1, arrivals: true });
  assert.equal(card("W06").zone, "discard:world");
  // Crew attaches a public card to a hidden specialist: the crew's line must not name it.
  const spec = apply(s, data, "world", { type: "spawn", kind: "specialist", ref: "S07", to: `p:${b}:support`, faceUp: false }).pid;
  apply(s, data, "world", { type: "move", pid: card("W25").pid, to: `p:${b}:attach` });
  const r = apply(s, data, "crew", { type: "host", pid: card("W25").pid, host: spec });
  assert.ok(r.hideFrom.includes("crew"));
  assert.ok(!r.pub.includes("S07"));
});

test("removing a figure discards the attachments it hosted", async () => {
  const { newState, setupGame, apply } = await import("../server/game.mjs");
  const data = JSON.parse(readFileSync(join(HERE, "..", "public", "data", "cards.json"), "utf8"));
  const s = newState("unit7");
  setupGame(s, data, { rules: "free" });
  const prog = s.zones.board[0];
  const card = (ref) => Object.values(s.pieces).find((q) => q.kind === "card" && q.ref === ref);
  const spec = apply(s, data, "world", { type: "spawn", kind: "specialist", ref: "S07", to: `p:${prog}:support` }).pid;
  apply(s, data, "world", { type: "move", pid: card("W25").pid, to: `p:${prog}:attach` });
  apply(s, data, "world", { type: "host", pid: card("W25").pid, host: spec });
  apply(s, data, "crew", { type: "remove", pid: spec });
  assert.equal(card("W25").zone, "discard:world");
  assert.equal(card("W25").host, null);
});
