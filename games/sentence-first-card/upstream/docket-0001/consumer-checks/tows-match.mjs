// A directed whole-game test of the external table's own rules. Run in a fresh Node process.
import assert from "node:assert/strict";
import crypto from "node:crypto";
import { readFileSync } from "node:fs";
import "./fixed-environment.mjs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const root = resolve(process.argv[2]);
const { newState, apply, viewFor, STAGES } = await import(pathToFileURL(resolve(root, "server/game.mjs")));
const { finaleWaiting } = await import(pathToFileURL(resolve(root, "server/rules.mjs")));
const data = JSON.parse(readFileSync(resolve(root, "public/data/cards.json"), "utf8"));
const s = newState("consumer-review");
const trace = crypto.createHash("sha256");
const actionCounts = {};
const settlements = [];
let commands = 0;
function move(seat, type, args = {}) {
  const action = {type, ...args};
  const result = apply(s, data, seat, action);
  assert.ok(!result.override && !action.override);
  trace.update(JSON.stringify([seat, action, result, s, ...["crew", "world", null].map(v => viewFor(s, v, data))]) + "\n");
  assert.ok(++commands <= 1000);
  actionCounts[type] = (actionCounts[type] || 0) + 1;
}
const pieces = (zone) => (s.zones[zone] || []).map(id => s.pieces[id]);
function playJob(prelude) {
  for (const seat of ["world", "crew"]) {
    const hand = pieces("hand:" + seat);
    if (hand.length > 7) move(seat, "duskDiscard", {cards: hand.slice(0, hand.length - 7).map(p => p.pid)});
  }
  const board = pieces("board");
  const target = prelude ? board[2] : board[0];
  const friends = pieces("home:friends").filter(f => f.counters.effort > 0 && !f.counters.stun).slice(0, 2);
  move("crew", "duskCommit", {pid: target.pid, friends: friends.map(f => f.pid)});
  move("crew", "toNight");
  while (s.meta.phase === "Night") {
    const stage = STAGES[target.counters.stage];
    const row = data.programmes[target.ref].positions[target.counters.dial];
    const route = row.stages[stage].find(r => !(r.closedWhenTight && row.tight));
    assert.ok(route);
    const leader = friends.find(f => f.counters.effort > 0);
    move("crew", "nightChallenge", {route: route.route, leader: leader.pid});
    move("world", "nightNoIntervene");
    move("crew", "nightNoReply");
    move("crew", "nightAllocate", {contrib: []});
    move("crew", "nightResolve", {concede: true});
  }
  assert.equal(s.meta.phase, "Aftermath");
}
move("crew", "setup", {options: {rules: "guided", prelude: true}});
assert.deepEqual(pieces("board").map(p => p.ref), ["O1","O2","O3"]);
assert.ok(!Object.values(s.pieces).some(p => p.kind === "card"));
for (let i = 0; i < 2; i++) move("world", "preludeHelper", {pid: s.zones.board[0]});
move("crew", "preludeDawn");
playJob(true);
move("world", "aftermath");
assert.ok(s.meta.residue && s.meta.preludeResult.finished.outcome === "Salvaged");
assert.deepEqual([s.players.crew.score,s.players.world.score], [0,0]);
move("world", "preludeResidue", {pid: s.zones.board[0]});
while (!s.meta.ended) {
  const cycle = s.meta.cycle;
  if (!s.dawn.advanced) move("world", "dawnAdvance");
  if (!s.dawn.arrived) {
    if (finaleWaiting(s).owed) move("world", "bookFinale", {pid: s.zones.finales[0]});
    if (finaleWaiting(s).enters) move("world", "dawnRefill", {pid: pieces("finales").find(p => p.ref === s.meta.finale.booked).pid});
    while (s.zones.board.length < 5 && s.zones.queue.length) move("world", "dawnRefill", {pid: s.zones.queue[0]});
    move("world", "dawnArrivals");
  }
  move("crew", "dawnUpkeep");
  for (let i = 0; i < 2; i++) move(s.day.turn, "dayPass");
  playJob(false);
  const plan = viewFor(s, "world", data).rules.aftermath;
  assert.equal(plan.excess, 0);
  move("world", "aftermath");
  settlements.push({cycle, crew:s.players.crew.score, world:s.players.world.score});
}
assert.equal(s.meta.ended.by, "table");
assert.ok(s.meta.ended.scores.world >= 10);
console.log(JSON.stringify({seed:7107, commands, actionCounts, settlements, ending:s.meta.ended.reason,
  winner:s.meta.ended.winner, traceSha256:trace.digest("hex")}, null, 2));
