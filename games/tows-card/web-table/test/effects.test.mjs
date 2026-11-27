// SPDX-License-Identifier: MIT
// The card-effect reader that pre-fills the intervention and Reply dialogs (public/effects.js).
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const HERE = dirname(fileURLToPath(import.meta.url));
const sandbox = { module: { exports: {} } };
vm.runInNewContext(readFileSync(join(HERE, "..", "public", "effects.js"), "utf8"), sandbox);
const E = sandbox.module.exports;
const data = JSON.parse(readFileSync(join(HERE, "..", "public", "data", "cards.json"), "utf8"));

const at = (stage, clauses) => ({ kind: "stage", stage, clauses: Object.entries(clauses).map(([cap, need]) => ({ cap, need })) });
const party = [
  { pid: "f1", name: "Heather", caps: { Wiring: 2, Signal: 1 }, leader: true },
  { pid: "f2", name: "Sam", caps: { Voice: 2, Privacy: 1 }, leader: false },
];
const kit = [{ pid: "k1", name: "Patch Kit", caps: { Wiring: 2 } }];
const plain = (o) => JSON.parse(JSON.stringify(o));

test("fixtures and specialists: add, raise, windows, conditions", () => {
  assert.deepEqual(plain(E.intervention({ kind: "power", text: data.powers.X00.intervention, at: at("Approach", { Voice: 2 }) }).changes), [{ op: "add", cap: "Privacy", by: 1 }]);
  assert.deepEqual(plain(E.intervention({ kind: "power", text: data.powers.W05.intervention, at: at("Approach", { Voice: 2 }) }).changes), [{ op: "raise", cap: "Voice", by: 1 }]);
  assert.equal(E.intervention({ kind: "power", text: data.powers.W05.intervention, at: at("Approach", { Hands: 2 }) }).changes.length, 0);
  assert.equal(E.intervention({ kind: "specialist", text: data.specialists.S01.effect, at: at("Undertaking", { Voice: 2 }) }).changes.length, 0, "S01 works only on Approach or Securing");
  assert.deepEqual(plain(E.intervention({ kind: "specialist", text: data.specialists.S01.effect, at: at("Securing", { Hands: 2 }) }).changes), [{ op: "add", cap: "Voice", by: 1 }]);
  assert.deepEqual(plain(E.intervention({ kind: "specialist", text: data.specialists.S05.effect, at: at("Approach", { Voice: 2 }) }).changes), [{ op: "raise", cap: "Voice", by: 1 }]);
  const w02 = E.intervention({ kind: "power", text: data.powers.W02.intervention, at: at("Approach", { Privacy: 1 }), party });
  assert.deepEqual(plain(w02.suppress), [{ pid: "f2", cap: "Privacy" }]);
  assert.equal(E.intervention({ kind: "power", text: data.powers.W02.intervention, at: at("Approach", { Voice: 1 }), party }).suppress.length, 0);
});

test("Insistent, helpers and Plans", () => {
  assert.deepEqual(plain(E.intervention({ kind: "power", text: data.powers.X04.intervention, insistent: 2, at: at("Approach", { Voice: 1 }) }).changes), [{ op: "add", cap: "Hands", by: 2 }]);
  assert.deepEqual(plain(E.intervention({ kind: "helper", at: at("Approach", { Voice: 2, Wiring: 1 }) }).changes), [{ op: "raise", cap: "Wiring", by: 1 }]);
  assert.deepEqual(plain(E.intervention({ kind: "helper", restrict: ["Voice", "Memory"], insistent: 2, at: at("Approach", { Voice: 2, Wiring: 1 }) }).changes), [{ op: "raise", cap: "Voice", by: 2 }]);
  const card = (id) => data.deckCards[id].text;
  assert.deepEqual(plain(E.intervention({ kind: "plan", text: card("W08"), at: at("Approach", { Hands: 1 }) }).changes), [{ op: "add", cap: "Voice", by: 1 }]);
  assert.deepEqual(plain(E.intervention({ kind: "plan", text: card("W13"), fromPrep: true, at: at("Approach", { Voice: 1 }) }).changes), [{ op: "add", cap: "Hands", by: 2 }]);
  assert.equal(E.intervention({ kind: "plan", text: card("W11"), at: at("Approach", { Voice: 1 }) }).prevent, true);
  assert.equal(E.intervention({ kind: "plan", text: card("W12"), at: at("Approach", { Wiring: 1 }) }).negate, true);
  assert.deepEqual(plain(E.intervention({ kind: "plan", text: card("W18"), at: at("Approach", { Signal: 2 }) }).changes), [{ op: "raise", cap: "Signal", by: 1 }]);
  assert.equal(E.intervention({ kind: "plan", text: card("W10"), at: at("Approach", { Signal: 2 }), party, kit }).suppress.length, 1);
  assert.deepEqual(plain(E.intervention({ kind: "plan", text: card("W20"), at: at("Approach", { Voice: 2 }), party }).suppress), [{ pid: "f2", cap: "Voice" }]);
  assert.ok(E.intervention({ kind: "plan", text: card("W09"), at: at("Approach", { Voice: 2 }), party }).manual.length, "Call Away stays manual");
});

test("Replies: contribution, cancellation and named friend", () => {
  const card = (id) => data.deckCards[id].text;
  assert.equal(E.reply({ text: card("C07") }).contribution, true);
  assert.equal(E.reply({ text: card("C09") }).cancel, true);
  assert.equal(E.reply({ text: card("C16"), party }).friend, "f2");
});

test("every World intervention source is read or flagged, never silently ignored", () => {
  const texts = [
    ...Object.values(data.powers).map((p) => ["power", p.intervention]),
    ...Object.values(data.specialists).map((p) => ["specialist", p.effect]),
    ...Object.entries(data.deckCards).filter(([id, c]) => id.startsWith("W") && /Night Plan/.test(c.type)).map(([, c]) => ["plan", c.text]),
  ];
  let auto = 0;
  for (const [kind, text] of texts) {
    const e = E.intervention({ kind, text, at: at("Approach", { Voice: 1, Privacy: 1, Hands: 2, Wiring: 1, Signal: 1, Memory: 1 }), party, kit });
    const did = e.changes.length || e.prevent || e.negate || e.suppress.length || e.blockAssist;
    assert.ok(did || e.manual.length || e.notes.length, `${kind}: ${text}`);
    if (did) auto++;
  }
  assert.ok(auto >= 30, `automated ${auto} of ${texts.length}`);
});
