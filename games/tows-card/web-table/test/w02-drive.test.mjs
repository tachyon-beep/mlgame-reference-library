// SPDX-License-Identifier: MIT
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { apply, create, newState, viewFor } from "../server/game.mjs";
import { enterPhase } from "../server/rules.mjs";

const data = JSON.parse(readFileSync(new URL("../public/data/cards.json", import.meta.url)));
const act = (s, seat, type, args = {}) => apply(s, data, seat, { type, ...args });

// A directed Day position with the cards needed for two local invocations and a crew Reply.
function position({ away = false, token = false, strain = 0, dial = 0, programRef = "P01", preparedRef = "W08", withAssistant = false } = {}) {
  const s = newState("w02-drive");
  Object.assign(s.meta, { rules: "guided", phase: "Dawn", cycle: 1 });
  enterPhase(s, data, "Dawn");
  const program = (ref, dial) => create(s, { kind: "programme", ref, counters: { dial, stage: 0, notes: 0 }, seals: {} }, "board");
  const target = program(programRef, dial);
  const other = program("P04", 0);
  const leader = create(s, { kind: "friend", ref: "F-HEATHER", owner: "crew", counters: { effort: 3 } }, "home:friends");
  const assistant = withAssistant && create(s, { kind: "friend", ref: "F-SAM", owner: "crew", counters: { effort: 3 } }, "home:friends");
  const card = (ref, owner) => create(s, { kind: "card", ref, owner, faceUp: false }, `hand:${owner}`);
  const manager = token
    ? create(s, { kind: "power", ref: "W02", owner: "world", counters: { drive: 0, strain } }, `p:${away ? other : target}:power`)
    : card("W02", "world");
  const carrier = card("W10", "world"), cancel = card("C09", "crew");
  const prepared = card(preparedRef, "world"), dayPlan = card("W27", "world");
  const nextNight = card("W17", "world");
  s.players.world.supplies = 5;
  act(s, "crew", "dawnUpkeep");
  if (!token) {
    act(s, "world", "dayAct", { act: "deploy", card: manager, pid: away ? other : target, faceUp: false });
    act(s, "crew", "dayPass");
    s.pieces[manager].counters.strain = strain;
  }
  act(s, "world", "dayAct", { act: "dayPlan", card: dayPlan });
  act(s, "crew", "dayPass");
  act(s, "world", "dayAct", { act: "prepare", pid: target, card: prepared });
  assert.equal(s.pieces[manager].counters.drive, 0, "Day Plans and preparing do not invoke");
  startNight(s, target, leader, assistant);
  return { s, target, leader, assistant, manager, carrier, prepared, nextNight, cancel };
}

function startNight(s, target, leader, assistant) {
  act(s, s.day.turn, "dayPass");
  act(s, s.day.turn, "dayPass");
  act(s, "crew", "duskCommit", { pid: target, friends: assistant ? [leader, assistant] : [leader] });
  act(s, "crew", "toNight");
}

function carrierCommand(s, f) {
  return act(s, "world", "nightIntervene", { source: f.carrier, suppress: [{ pid: "*", cap: "Signal" }] });
}

for (const cancelled of [false, true]) {
  test(`W02 fires before Reply and stands when crew ${cancelled ? "cancels W10 with C09" : "passes"}`, () => {
    const f = position(), { s, leader, manager } = f;
    assert.equal(viewFor(s, "crew", data).pieces[manager].hidden, true);
    act(s, "crew", "nightChallenge", { leader, route: "B" });
    const saved = JSON.stringify(s);
    function replay(state) {
      const funds = state.players.world.supplies;
      const event = carrierCommand(state, f);
      assert.equal(state.night.attempt.step, "reply");
      assert.equal(state.players.world.supplies, funds - 3);
      assert.equal(state.players.world.responses, 2);
      const visible = viewFor(state, "crew", data).pieces[manager];
      assert.equal(visible.ref, "W02");
      assert.equal(visible.counters.strain, 1);
      assert.equal(visible.counters.drive, 1);
      assert.equal(visible.counters.used, 0, "the Drive does not spend the fixture intervention");
      assert.match(event.summary, /Floor Manager.*Drive/i);
      if (cancelled) act(state, "crew", "nightReply", { card: f.cancel, cancel: true });
      else act(state, "crew", "nightNoReply");
      assert.equal(state.night.attempt.intervention.cancelled, cancelled);
      act(state, "crew", "nightAllocate", { contrib: [{ source: leader, cap: "Signal" }] });
      assert.equal(state.night.attempt.result.totals.Signal, cancelled ? 1 : 0);
      act(state, "crew", "nightResolve");
      assert.equal(state.pieces[manager].counters.strain, 1);
      assert.equal(state.pieces[manager].counters.drive, 1);
      return state;
    }
    assert.deepEqual(replay(s), replay(JSON.parse(saved)));
  });
}

test("a prepared invocation fires the token's Drive once, and it is eligible again next cycle", () => {
  const f = position({ token: true }), { s, manager, target, leader } = f;
  for (const plan of [f.prepared, f.carrier]) {
    act(s, "crew", "nightChallenge", { leader, route: "B" });
    if (plan === f.carrier) carrierCommand(s, f);
    else act(s, "world", "nightIntervene", { source: plan, changes: [{ op: "add", cap: "Voice", by: 1 }] });
    assert.equal(s.pieces[manager].counters.strain, 1);
    assert.equal(s.pieces[manager].counters.drive, 1);
    act(s, "crew", "nightNoReply");
    act(s, "crew", "nightAllocate", { contrib: [] });
    act(s, "crew", "nightResolve");
  }
  act(s, "crew", "nightWithdraw", { friend: leader });
  act(s, "world", "aftermath");
  act(s, "world", "dawnAdvance");
  act(s, "world", "dawnArrivals");
  act(s, "crew", "dawnUpkeep");
  assert.equal(s.meta.cycle, 2);
  assert.equal(s.pieces[manager].counters.drive, 0);
  startNight(s, target, leader);
  act(s, "crew", "nightChallenge", { leader, route: "B" });
  act(s, "world", "nightIntervene", { source: f.nextNight, changes: [{ op: "add", cap: "Memory", by: 1 }] });
  assert.equal(s.pieces[manager].counters.strain, 2);
  assert.equal(s.pieces[manager].counters.drive, 1);
});

test("a W10 invoked elsewhere leaves W02 hidden with its Drive available", () => {
  const f = position({ away: true });
  act(f.s, "crew", "nightChallenge", { leader: f.leader, route: "B" });
  const event = carrierCommand(f.s, f);
  assert.equal(viewFor(f.s, "crew", data).pieces[f.manager].hidden, true);
  assert.equal(f.s.pieces[f.manager].counters.strain, 0);
  assert.equal(f.s.pieces[f.manager].counters.drive, 0);
  assert.doesNotMatch(event.summary, /Floor Manager/);
});

for (const dial of [0, 1]) {
  test(`W02 breaks at 3 on panel ${dial ? "II" : "I"}; C09 only cancels the Plan`, () => {
    const f = position({ strain: 2, dial }), { s, leader, target, manager } = f;
    act(s, "crew", "nightChallenge", { leader, route: "A" });
    const voice = () => s.night.attempt.clauses.find(c => c.cap === "Voice").need;
    assert.equal(voice(), dial + 1);
    act(s, "world", "nightIntervene", { source: f.prepared, changes: [{ op: "add", cap: "Voice", by: 1 }] });
    assert.equal(s.pieces[manager].counters.strain, 3);
    assert.equal(s.pieces[target].counters.dial, 0);
    assert.equal(s.pieces[manager].zone, `p:${target}:power`);
    assert.equal(voice(), 2, "the Reply sees panel I plus the one pending W08 addition");
    act(s, "crew", "nightReply", { card: f.cancel, cancel: true });
    assert.equal(voice(), 1, "cancelling returns to the rewound base");
    assert.equal(s.pieces[manager].counters.strain, 3);
    assert.equal(s.pieces[target].counters.dial, 0);
  });
}

test("a broken Floor Manager cannot fire even with a fresh Drive marker", () => {
  const f = position({ token: true, strain: 3, dial: 1 });
  act(f.s, "crew", "nightChallenge", { leader: f.leader, route: "B" });
  const event = carrierCommand(f.s, f);
  assert.equal(f.s.pieces[f.manager].counters.drive, 0);
  assert.equal(f.s.pieces[f.manager].counters.strain, 3);
  assert.equal(f.s.pieces[f.target].counters.dial, 1);
  assert.doesNotMatch(event.summary, /Floor Manager/);
});

test("W02's retreat drops a named W34 Signal addition when the program loses Familiar", () => {
  const f = position({ strain: 2, dial: 2, programRef: "P02", preparedRef: "W34" });
  act(f.s, "crew", "nightChallenge", { leader: f.leader, route: "A" });
  act(f.s, "world", "nightIntervene", { source: f.prepared, changes: [{ op: "add", cap: "Signal", by: 1 }] });
  assert.equal(f.s.pieces[f.target].counters.dial, 1);
  assert.deepEqual(f.s.night.attempt.clauses, f.s.night.attempt.base);
  assert.equal(f.s.night.attempt.step, "reply");
});

test("a refused W10 invocation and a World pass leave the local Drive available", () => {
  const f = position();
  act(f.s, "crew", "nightChallenge", { leader: f.leader, route: "A" }); // No Signal.
  const before = structuredClone(f.s);
  assert.throws(() => carrierCommand(f.s, f), /needs Signal/);
  assert.deepEqual(f.s, before);
  act(f.s, "world", "nightNoIntervene");
  assert.equal(f.s.pieces[f.manager].counters.drive, 0);
  assert.equal(f.s.pieces[f.manager].faceUp, false);
});

test("a W02 anchor broken by its Drive still finishes the paid check without breaking twice", () => {
  const f = position({ strain: 2, dial: 1, token: true, preparedRef: "W30", withAssistant: true });
  const { s, leader, assistant, manager, target } = f;
  act(s, "crew", "nightAnchor", { leader, figure: manager });
  act(s, "world", "nightIntervene", { source: f.prepared, changes: [{ op: "raise", cap: "Voice", by: 1 }] });
  assert.equal(s.pieces[target].counters.dial, 0);
  assert.equal(s.pieces[manager].counters.strain, 3);
  act(s, "crew", "nightReply", { card: f.cancel, cancel: true });
  act(s, "crew", "nightAllocate", { assistant, contrib: [{ source: leader, cap: "Wiring" }, { source: assistant, cap: "Voice" }] });
  assert.deepEqual(s.night.attempt.result.gaps, []);
  const event = act(s, "crew", "nightResolve");
  assert.match(event.summary, /already broken/);
  assert.equal(s.pieces[target].counters.stage, 0);
  assert.equal(s.pieces[leader].counters.effort, 2);
  assert.equal(s.pieces[assistant].counters.effort, 2);
});

const options = s => viewFor(s, "crew", data).rules.night.bargainOptions.map(o => o.id);

test("W32 pays and breaks W02 before crew chooses a raise on P12's new row", () => {
  const { s, leader, prepared, manager, target, cancel } = position({ strain: 2, dial: 2, programRef: "P12", preparedRef: "W32" });
  const other = s.zones.board.find(id => id !== target);
  s.pieces[other].counters.dial = data.programmes.P04.positions.length - 1;
  act(s, "crew", "nightChallenge", { leader, route: "A" });
  act(s, "world", "nightIntervene", { source: prepared });
  assert.equal(s.night.attempt.step, "bargain");
  assert.equal(s.pieces[manager].counters.strain, 3);
  assert.equal(s.players.world.responses, 2);
  assert.deepEqual(options(s), ["raise:Wiring", "raise:Voice"]);
  assert.throws(() => act(s, "crew", "nightNoReply"), /Reply/);
  assert.throws(() => act(s, "world", "nightBargain", { choice: "raise:Voice" }));
  assert.throws(() => act(s, "crew", "nightBargain", { choice: "raise:Memory" }));
  const resume = JSON.parse(JSON.stringify(s));
  for (const state of [s, resume]) {
    act(state, "crew", "nightBargain", { choice: "raise:Voice" });
    assert.equal(state.night.attempt.step, "reply");
    assert.equal(state.night.attempt.clauses.find(c => c.cap === "Voice").need, 2);
    act(state, "crew", "nightReply", { card: cancel, cancel: true });
    assert.equal(state.night.attempt.clauses.find(c => c.cap === "Voice").need, 1);
    act(state, "crew", "nightAllocate", { contrib: [] });
    act(state, "crew", "nightResolve");
  }
  assert.deepEqual(s, resume);
});

for (const ref of ["W15", "W32"]) {
  test(`${ref} advances exactly once after Reply; C09 cancels the advance`, () => {
    const { s, leader, prepared, manager, target, cancel } = position({ strain: 2, dial: 1, preparedRef: ref });
    const other = s.zones.board.find(id => id !== target);
    act(s, "crew", "nightChallenge", { leader, route: "A" });
    if (ref === "W15") assert.throws(() => act(s, "world", "nightIntervene", { source: prepared, target }));
    act(s, "world", "nightIntervene", { source: prepared, target: other });
    assert.equal(s.night.attempt.step, "bargain");
    assert.ok(options(s).includes("advance:" + other));
    act(s, "crew", "nightBargain", { choice: "advance:" + other });
    assert.equal(s.night.attempt.clauses.find(c => c.cap === "Voice").need, 1);
    assert.equal(s.pieces[other].counters.dial, 0);
    const saved = JSON.stringify(s);
    for (const cancelled of [true, false]) {
      const state = JSON.parse(saved);
      if (cancelled) act(state, "crew", "nightReply", { card: cancel, cancel: true });
      else act(state, "crew", "nightNoReply");
      assert.equal(state.pieces[other].counters.dial, cancelled ? 0 : 1);
      act(state, "crew", "nightAllocate", { contrib: [] });
      assert.equal(state.night.attempt.result.gaps.find(g => g.cap === "Voice").need, 1);
      act(state, "crew", "nightResolve");
      assert.equal(state.pieces[other].counters.dial, cancelled ? 0 : 1);
      assert.equal(state.pieces[manager].counters.strain, 3);
    }
  });
}

for (const strain of [1, 2]) {
  test(`C11 follows W34's pending addition after W02 reaches Strain ${strain + 1}`, () => {
    const { s, leader, prepared, cancel } = position({ strain, dial: 2, programRef: "P02", preparedRef: "W34" });
    const reply = create(s, { kind: "card", ref: "C11", owner: "crew" }, "hand:crew");
    act(s, "crew", "nightChallenge", { leader, route: "A" });
    act(s, "world", "nightNoIntervene"); act(s, "crew", "nightNoReply");
    act(s, "crew", "nightAllocate", { contrib: [] }); act(s, "crew", "nightResolve", { concede: true });
    act(s, "crew", "nightChallenge", { leader, route: "A" });
    act(s, "world", "nightIntervene", { source: prepared, changes: [{ op: "add", cap: "Signal", by: 1 }] });
    assert.equal(viewFor(s, "crew", data).rules.night.pendingIncrease, strain === 1);
    if (strain === 2) {
      assert.throws(() => act(s, "crew", "nightReply", { card: reply, contribution: true }), /pending/);
      act(s, "crew", "nightReply", { card: cancel, cancel: true });
    } else {
      act(s, "crew", "nightReply", { card: reply, contribution: true });
    }
  });
}

test("W15 rereads Voice and its named destination at resolution, and respects the floor on a later reread", () => {
  const { s, target, leader, prepared } = position({ dial: 1, preparedRef: "W15" });
  const other = s.zones.board.find(id => id !== target);
  act(s, "crew", "nightChallenge", { leader, route: "A" });
  act(s, "world", "nightIntervene", { source: prepared, target: other });
  act(s, "crew", "nightBargain", { choice: "advance:" + other });
  assert.equal(s.night.attempt.base.find(c => c.cap === "Voice").need, 2);
  assert.equal(s.night.attempt.clauses.find(c => c.cap === "Voice").need, 1);

  const expired = structuredClone(s);
  const final = data.programmes.P04.positions.length - 1;
  expired.pieces[other].counters.dial = final;
  act(expired, "crew", "nightNoReply");
  assert.equal(expired.pieces[other].counters.dial, final);
  assert.deepEqual(expired.night.attempt.clauses, expired.night.attempt.base);

  act(s, "crew", "nightNoReply");
  act(s, "crew", "nightAllocate", { contrib: [] });
  s.pieces[target].counters.dial = 0; // Model a panel reread between payment and the check.
  const event = act(s, "crew", "nightResolve", { concede: true });
  assert.equal(s.pieces[other].counters.dial, 1);
  assert.match(event.summary, /Voice 1.*World records 2/);
});

test("W15 loses both effects when the selected route loses Voice before resolution", () => {
  const { s, target, leader, prepared } = position({ programRef: "P12", dial: 1, preparedRef: "W15" });
  const other = s.zones.board.find(id => id !== target);
  act(s, "crew", "nightChallenge", { leader, route: "A" });
  act(s, "world", "nightIntervene", { source: prepared, target: other });
  act(s, "crew", "nightBargain", { choice: "advance:" + other });
  s.pieces[target].counters.dial = 2;
  act(s, "crew", "nightNoReply");
  assert.deepEqual(s.night.attempt.clauses, [{ cap: "Memory", need: 2 }, { cap: "Signal", need: 1 }]);
  assert.equal(s.pieces[other].counters.dial, 0);
});
