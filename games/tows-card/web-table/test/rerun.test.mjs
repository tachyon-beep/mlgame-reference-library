// SPDX-License-Identifier: MIT
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { apply, newState, place, RuleError, setupGame, viewFor } from "../server/game.mjs";
import { departProgramme } from "../server/rules.mjs";

const data = JSON.parse(readFileSync(new URL("../public/data/cards.json", import.meta.url)));
const act = (s, seat, type, args = {}) => apply(s, data, seat, { type, ...args });

function position(otherCount = 0, prepared = false, reclaim = false) {
  const s = newState("w10");
  setupGame(s, data);
  const pieces = Object.values(s.pieces);
  // Put P01 on the opening board at I. Its Approach B requires Signal, A does not.
  const target = s.pieces[s.zones.board[0]];
  const weather = pieces.find(p => p.ref === "P01");
  [weather.ref, target.ref] = [target.ref, weather.ref];
  const leader = pieces.find(p => p.ref === "F-HEATHER").pid;
  const card = pieces.find(p => p.ref === "W10").pid;
  const cancel = pieces.find(p => p.ref === "C09").pid;
  place(s, card, "hand:world");
  place(s, cancel, "hand:crew");
  act(s, "crew", "dawnUpkeep");
  const others = pieces.filter(p => p.owner === "world" && p.ref !== "W10"
    && data.deckCards[p.ref]?.type === "Night Plan").slice(0, otherCount);
  for (const [i, plan] of others.entries()) {
    place(s, plan.pid, i === 0 ? `p:${target.pid}:plans` : "unbound:world");
  }
  if (prepared) {
    act(s, "world", "dayAct", { act: "prepare", pid: target.pid, card });
    if (reclaim) {
      act(s, "crew", "dayAct", { act: "supplies" });
      act(s, "world", "dayAct", { act: "reclaim", card });
    }
    act(s, "crew", "dayPass");
    act(s, "world", "dayPass");
  } else {
    act(s, "world", "dayPass");
    act(s, "crew", "dayPass");
  }
  act(s, "crew", "duskCommit", { pid: target.pid, friends: [leader] });
  act(s, "crew", "toNight");
  return { s, card, leader, cancel, target: target.pid, plans: `p:${target.pid}:plans` };
}

function tryCarrier(f, cancel = false) {
  const { s, leader, card } = f;
  act(s, "crew", "nightChallenge", { route: "B", leader });
  act(s, "world", "nightIntervene", { source: card });
  if (cancel) act(s, "crew", "nightReply", { card: f.cancel, cancel: true });
  else act(s, "crew", "nightNoReply");
  act(s, "crew", "nightAllocate", { contrib: [{ source: leader, cap: "Signal" }] });
  assert.equal(s.night.attempt.result.totals.Signal, cancel ? 1 : 0);
}

for (const otherCount of [0, 1, 2, 3]) {
  test(`W10 from hand resolves at transmission with ${otherCount} other prepared Plans`, () => {
    const f = position(otherCount), { s, card, plans } = f;
    const supplies = s.players.world.supplies;
    const existing = Object.values(s.pieces).filter(p => p.owner === "world" && (p.zone === plans || p.zone === "unbound:world"))
      .map(({ pid, zone }) => ({ pid, zone }));
    tryCarrier(f);
    assert.equal(s.players.world.supplies, supplies - 3);
    assert.equal(s.players.world.responses, 2);
    assert.equal(s.night.transmissions, 1);
    assert.equal(s.night.attempt.step, "check");
    const expected = otherCount === 3 ? "discard:world" : plans;
    const publicCard = viewFor(s, "crew", data).pieces[card];
    assert.equal(publicCard.zone, expected);
    assert.equal(publicCard.ref, "W10");
    assert.equal(publicCard.faceUp, true);
    assert.equal(!!publicCard.rerun, otherCount < 3);
    if (otherCount < 3) assert.equal(publicCard.counters.paid, 3);
    for (const p of existing) assert.equal(s.pieces[p.pid].zone, p.zone);
    act(s, "crew", "nightResolve");
    assert.equal(s.pieces[card].zone, expected);
  });
}

test("prepared W10 keeps its marker, survives a resume and resolves free twice", () => {
  const f = position(2, true);
  const marker = f.s.pieces[f.card].counters.marker;
  const supplies = f.s.players.world.supplies;
  tryCarrier(f);
  f.s = JSON.parse(JSON.stringify(f.s));
  assert.equal(f.s.pieces[f.card].counters.marker, marker);
  assert.equal(f.s.pieces[f.card].counters.paid, 2);
  act(f.s, "crew", "nightResolve");
  tryCarrier(f);
  assert.equal(f.s.players.world.supplies, supplies);
  assert.equal(f.s.players.world.responses, 1);
  assert.equal(f.s.pieces[f.card].zone, "discard:world");
  assert.ok(!f.s.pieces[f.card].rerun);
});

test("C09 cancels W10 before it can return and the paid costs stand", () => {
  const f = position();
  const supplies = f.s.players.world.supplies;
  tryCarrier(f, true);
  assert.equal(f.s.pieces[f.card].zone, "table:world");
  act(f.s, "crew", "nightResolve");
  assert.equal(f.s.pieces[f.card].zone, "discard:world");
  assert.equal(f.s.players.world.supplies, supplies - 3);
  assert.equal(f.s.players.world.responses, 2);
});

test("only a returned W10 resists Reclaim and discards on departure", () => {
  const f = position();
  tryCarrier(f);
  act(f.s, "crew", "nightResolve");
  f.s.meta.phase = "Day"; // Isolate the next Day action with the World on turn.
  f.s.day.turn = "world";
  for (const action of [{ type: "dayAct", act: "reclaim", card: f.card },
    { type: "move", pid: f.card, to: "hand:world" }]) {
    assert.throws(() => apply(f.s, data, "world", action), e => e instanceof RuleError && /cannot be Reclaimed/.test(e.message));
  }
  const unused = Object.values(f.s.pieces).find(p => p.pid !== f.card && p.ref === "W10");
  place(f.s, unused.pid, f.plans);
  departProgramme(f.s, data, f.s.pieces[f.target], "Aired");
  assert.equal(f.s.pieces[f.card].zone, "discard:world");
  assert.equal(unused.zone, "unbound:world");
});

test("W10 cannot intervene on a route without Signal", () => {
  const f = position();
  act(f.s, "crew", "nightChallenge", { route: "A", leader: f.leader });
  assert.throws(() => act(f.s, "world", "nightIntervene", { source: f.card }), RuleError);
  assert.equal(f.s.pieces[f.card].zone, "hand:world");
});

test("resuming an older check with W10 still invoked resolves it exactly once", () => {
  const f = position();
  tryCarrier(f);
  // The previous referee saved the allocation but kept W10 on the table until close.
  const saved = JSON.parse(JSON.stringify(f.s));
  const card = saved.pieces[f.card];
  delete card.rerun;
  delete card.counters.marker;
  delete card.counters.paid;
  delete saved.night.attempt.intervention.handPrice;
  saved.night.attempt.invoked.push(card.pid);
  place(saved, card.pid, "table:world");
  act(saved, "crew", "nightResolve");
  assert.equal(card.zone, f.plans);
  assert.equal(card.rerun, true);
  assert.equal(card.counters.paid, 3);
  tryCarrier({ ...f, s: saved });
  assert.equal(card.zone, "discard:world");
});

test("W29 moves a returned W10 face down, known and still ineligible for Reclaim", () => {
  const f = position();
  const { s, card } = f;
  tryCarrier(f);
  act(s, "crew", "nightResolve");
  const { marker, paid } = s.pieces[card].counters;
  act(s, "crew", "nightWithdraw", { friend: f.leader });
  act(s, "world", "aftermath");
  act(s, "world", "dawnAdvance");
  while (s.zones.board.length < 5) act(s, "world", "dawnRefill", { pid: s.zones.queue[0] });
  act(s, "world", "dawnArrivals");
  act(s, "crew", "dawnUpkeep");
  const van = Object.values(s.pieces).find(p => p.ref === "W29");
  place(s, van.pid, "hand:world");
  act(s, "crew", "dayPass");
  act(s, "world", "dayAct", { act: "dayPlan", card: van.pid });
  act(s, "crew", "dayPass");
  act(s, "world", "reveal", { pid: card });
  const destination = s.zones.board.find(pid => pid !== f.target);
  for (const to of ["unbound:world", `p:${destination}:plans`]) {
    act(s, "world", "move", { pid: card, to, faceUp: false });
    for (const viewer of ["crew", "world", "spectator"]) {
      const visible = viewFor(s, viewer, data).pieces[card];
      assert.equal(visible.rerun, true);
      assert.equal(visible.ref, "W10");
      assert.equal(visible.faceUp, false);
      assert.equal(visible.revealed, true);
      assert.equal(visible.counters.marker, marker);
      assert.equal(visible.counters.paid, paid);
    }
    assert.throws(() => act(s, "world", "dayAct", { act: "reclaim", card }), /cannot be Reclaimed/);
    assert.throws(() => act(s, "world", "move", { pid: card, to: "hand:world" }), /cannot be Reclaimed/);
  }
  departProgramme(s, data, s.pieces[f.target], "Bumped");
  assert.equal(s.pieces[card].zone, `p:${destination}:plans`);
  departProgramme(s, data, s.pieces[destination], "Bumped");
  assert.equal(s.pieces[card].zone, "discard:world");
  assert.equal(s.pieces[card].faceUp, true);
});

test("free-table Depart discards a sideways W10 and unbinds an unused prepaid copy", () => {
  const f = position();
  const { s, card, plans } = f;
  tryCarrier(f);
  act(s, "crew", "nightResolve");
  act(s, "world", "setRules", { mode: "free" });
  const unused = Object.values(s.pieces).find(p => p.pid !== card && p.ref === "W10");
  place(s, unused.pid, plans);
  unused.faceUp = false;
  unused.counters = { marker: s.meta.nextMarker++, paid: 2 };
  const original = { ...unused.counters };
  const { summary } = act(s, "world", "depart", { pid: f.target, outcome: "Bumped" });
  assert.equal(s.pieces[card].zone, "discard:world");
  assert.equal(s.pieces[card].faceUp, true);
  assert.ok(!s.pieces[card].rerun);
  assert.equal(unused.zone, "unbound:world");
  assert.deepEqual(unused.counters, original);
  assert.equal(viewFor(s, "crew", data).pieces[unused.pid].hidden, true);
  assert.match(summary, /Dead Carrier \(W10\) discarded/);
  assert.match(summary, /a world card unbound/);
});

for (const [origin, price, expected] of [
  ["reclaimed", undefined, 3], ["reclaimed", 1, 1], ["reclaimed", 0, 0], ["prepared", undefined, 2],
]) {
  test(`RC2 resume preserves payment for ${origin} W10 at ${price ?? "printed price"}`, () => {
    const f = position(0, true, origin === "reclaimed");
    const { s, card, leader } = f;
    const oldMarker = s.pieces[card].counters.marker;
    const nextMarker = s.meta.nextMarker;
    const supplies = s.players.world.supplies;
    act(s, "crew", "nightChallenge", { route: "B", leader });
    act(s, "world", "nightIntervene", { source: card, price });
    act(s, "crew", "nightNoReply");
    const saved = JSON.parse(JSON.stringify(s));
    // RC2 stored the intervention description, including any adjusted price.
    delete saved.night.attempt.intervention.handPrice;
    act(saved, "crew", "nightAllocate", { contrib: [{ source: leader, cap: "Signal" }] });
    act(saved, "crew", "nightResolve");
    const returned = saved.pieces[card];
    assert.equal(returned.zone, f.plans);
    assert.equal(returned.rerun, true);
    assert.equal(returned.counters.paid, expected);
    assert.equal(returned.counters.marker, origin === "prepared" ? oldMarker : nextMarker);
    assert.equal(saved.meta.nextMarker, origin === "prepared" ? nextMarker : nextMarker + 1);
    assert.equal(saved.players.world.supplies, origin === "prepared" ? supplies : supplies - expected);
  });
}
