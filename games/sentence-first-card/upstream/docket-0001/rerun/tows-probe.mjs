// Run against a TOWS web-table checkout after its normal card-data build.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const root = resolve(process.argv[2]);
const { newState, setupGame, apply, place } = await import(pathToFileURL(resolve(root, "server/game.mjs")));
const data = JSON.parse(readFileSync(resolve(root, "public/data/cards.json"), "utf8"));

function openingWithSignal() {
  for (let deal = 0; deal < 100; deal++) {
    const state = newState("rerun-audit");
    setupGame(state, data);
    for (const pid of state.zones.board) {
      const program = state.pieces[pid];
      const row = data.programmes[program.ref].positions[program.counters.dial];
      const route = row.stages.Approach.find(r => /Signal/.test(r.req) && !(row.tight && r.closedWhenTight));
      if (route) return { state, program, route };
    }
  }
  throw Error("No legal opening Signal Approach found across 100 deals");
}

for (const count of [0, 2, 3]) {
  const { state, program, route } = openingWithSignal();
  const pieces = Object.values(state.pieces);
  const friend = pieces.find(p => p.kind === "friend" && p.zone === "home:friends");
  const w10 = pieces.find(p => p.ref === "W10");
  const unbound = pieces.filter(p => p.kind === "card" && p.owner === "world" && p.ref !== "W10"
    && /Night Plan/.test(data.deckCards[p.ref]?.type)).slice(0, count);
  assert.equal(unbound.length, count);
  place(state, w10.pid, "hand:world");
  for (const p of unbound) place(state, p.pid, "unbound:world");

  const move = (seat, type, args = {}) => apply(state, data, seat, {type, ...args});
  move("crew", "dawnUpkeep");
  move("world", "dayPass");
  move("crew", "dayPass");
  move("crew", "duskCommit", {pid: program.pid, friends: [friend.pid]});
  move("crew", "toNight");
  move("crew", "nightChallenge", {route: route.route, leader: friend.pid});
  const funds = state.players.world.supplies;
  move("world", "nightIntervene", {source: w10.pid, suppress: [{pid: "*", cap: "Signal"}]});
  assert.equal(funds - state.players.world.supplies, data.deckCards.W10.cost + 1);
  move("crew", "nightNoReply");
  move("crew", "nightAllocate", {contrib: []});
  move("crew", "nightResolve");

  assert.ok(unbound.every(p => state.pieces[p.pid].zone === "unbound:world"));
  const actual = state.pieces[w10.pid].zone;
  const expected = count === 3 ? "discard:world" : `p:${program.pid}:plans`;
  console.log(JSON.stringify({otherPrepared: count, expected: expected.startsWith("p:") ? "local plans" : expected,
    actual: actual.startsWith("p:") ? "local plans" : actual, zoneMatches: actual === expected}));
  if (actual !== expected) process.exitCode = 1;
}
