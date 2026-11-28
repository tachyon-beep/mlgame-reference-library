// SPDX-License-Identifier: MIT
// Reads a World intervention or crew Reply from its printed text and proposes the form entries for it.
// The table pre-fills the intervention and Reply dialogs with this; the player checks it and presses Do it,
// and server/rules.mjs still decides what is legal. Anything the reader can't model is left for the player
// and named in `manual`.
(function (root) {
  const CAPS = ["Wiring", "Privacy", "Voice", "Hands", "Memory", "Signal"];
  const STAGES = ["Approach", "Undertaking", "Securing"];

  // ctx: { kind: "power"|"specialist"|"helper"|"plan", text, insistent (0 or N), restrict (caps a helper may raise),
  //        at: { kind: "stage"|"anchor", stage, clauses: [{cap, need}] }, familiar, fromPrep,
  //        party: [{ pid, name, caps: {Cap: n}, leader }], kit: [{ pid, name, caps }] }
  function intervention(ctx) {
    const out = { changes: [], prevent: false, negate: false, suppress: [], blockAssist: null, notes: [], manual: [] };
    const at = ctx.at || { clauses: [] };
    const has = (cap) => at.clauses.find((c) => c.cap === cap);
    const bump = (n) => (ctx.insistent && n === 1 ? ctx.insistent : n);
    const friendWith = (cap, nonleader) => (ctx.party || []).find((f) => (f.caps?.[cap] || 0) > 0 && (!nonleader || !f.leader));
    // An eligible assistant: a committed nonleader with effort left who isn't Called Away.
    const assistantWith = (cap) => (ctx.party || []).find((f) => (f.caps?.[cap] || 0) > 0 && !f.leader && (f.effort ?? 1) > 0 && !f.calledAway);

    if (ctx.kind === "helper") {
      // A World helper raises one existing stage clause by 1 (Insistent N makes it N); some may raise only listed capabilities.
      const pick = at.clauses.filter((c) => c.need < 3 && (!ctx.restrict?.length || ctx.restrict.includes(c.cap))).sort((a, b) => a.need - b.need)[0];
      if (at.kind !== "stage") out.manual.push("World helpers only raise stage clauses.");
      else if (pick) { out.changes.push({ op: "raise", cap: pick.cap, by: bump(1) }); out.notes.push(`raise ${pick.cap} (the lowest clause it can raise; pick another if you prefer)`); }
      else out.manual.push("No clause here that this helper can raise.");
      return out;
    }

    let t = String(ctx.text || "")
      .replace(/^Broadcast\.\s*/, "").replace(/^Familiar\.\s*/, "")
      .replace(/\s*Once Only\.?/g, "").replace(/\s*Home:[^.]*\./g, "").replace(/\s*Own intervention Cheap \d\.?/g, "")
      .replace(/\s*Insistent \d makes (?:this|the increase) [^.]*\./g, "").trim();

    // A printed stage window ("Approach:", "Approach or Securing:"). Plans' windows are checked by the server.
    const win = t.match(/^((?:Approach|Undertaking|Securing)(?: or (?:Approach|Undertaking|Securing))*):\s*/);
    if (win) {
      t = t.slice(win[0].length);
      const ok = at.kind === "stage" && win[1].split(" or ").includes(at.stage);
      if (!ok) { out.manual.push(`Its effect applies only on ${win[1]}.`); return out; }
    }
    // A sentence window: "Stage..." works only on a stage attempt, "Anchor attempt..." only on an anchor.
    // The server checks Plans' windows, but not fixtures', so the reader checks the kind for every source.
    const sw = t.match(/^(Stage|Anchor attempt)\b/);
    if (sw && (sw[1] === "Stage") !== (at.kind === "stage")) { out.manual.push(`Its effect applies only on ${sw[1] === "Stage" ? "a stage" : "an anchor"} attempt.`); return out; }
    // A plan's window sentence ("Stage.", "Any attempt requiring Signal.") carries no effect.
    t = t.replace(/^(?:Stage|Approach|Undertaking|Securing|Any attempt|Anchor attempt)(?: [^.]*)?\.\s*/, (m) => (/Prevent|Cut Off|Add|Raise|Talk over|talk over/.test(m) ? m : ""));

    let m, understood = false;
    const cond = t.match(/^If (\w+) is required,\s*/);
    if (cond) { t = t.slice(cond[0].length); if (!has(cond[1])) { out.notes.push(`does nothing here: ${cond[1]} isn't required`); return out; } }

    if ((m = t.match(/\bAdd (\w+) (\d)(?:, or \1 (\d) if invoked from preparation)?/i)) && CAPS.includes(m[1])) {
      out.changes.push({ op: "add", cap: m[1], by: bump(+(ctx.fromPrep && m[3] ? m[3] : m[2])) });
      understood = true;
      if (/At a Familiar program/.test(t)) out.notes.push(ctx.familiar ? "this program is Familiar: the card offers another choice, change it if you take it" : "not Familiar here, so the plain effect applies");
    }
    if ((m = t.match(/\bRaise existing (\w+)(?: or (\w+))? by (\d)/i))) {
      const cap = [m[1], m[2]].filter(Boolean).find((c) => has(c) && has(c).need < 3);
      if (cap) out.changes.push({ op: "raise", cap, by: bump(+m[3]) });
      else out.notes.push(`nothing to raise: no ${[m[1], m[2]].filter(Boolean).join(" or ")} clause below 3`);
      understood = true;
    } else if ((m = t.match(/\bRaise (\w+) by (\d)/)) && CAPS.includes(m[1])) {
      if (has(m[1]) && has(m[1]).need < 3) out.changes.push({ op: "raise", cap: m[1], by: bump(+m[2]) });
      understood = true;
    }
    if ((m = t.match(/Name an existing requirement below 3 and raise it by (\d)/))) {
      const c = at.clauses.filter((x) => x.need < 3).sort((x, y) => x.need - y.need)[0];
      if (c) { out.changes.push({ op: "raise", cap: c.cap, by: bump(+m[1]) }); out.notes.push(`raise ${c.cap} (pick another if you prefer)`); }
      understood = true;
    }
    if (/Prevent the attempt/.test(t)) { out.prevent = true; understood = true; }
    if (/Cut Off after allocation/.test(t)) { out.negate = true; understood = true; }

    if ((m = t.match(/friend with (\w+)\. Talk over their \1/i)) || (m = t.match(/talk over one named committed friend's positive (\w+)/i))) {
      const f = friendWith(m[1]);
      if (f) { out.suppress.push({ pid: f.pid, cap: m[1] }); out.notes.push(`talks over ${f.name}'s ${m[1]} (name someone else if you prefer)`); }
      else out.notes.push(`nobody committed has ${m[1]}`);
      understood = true;
    } else if ((m = t.match(/talk over every (\w+) contribution/i))) {
      out.suppress.push({ pid: "*", cap: m[1] }); // every contribution, including a Reply played later
      out.notes.push(`talks over every ${m[1]} contribution this attempt`);
      understood = true;
    } else if (/talk over one named unused carried tool\/helper/i.test(t)) {
      const need = at.clauses.map((c) => c.cap);
      const k = (ctx.kit || []).find((x) => need.some((c) => (x.caps?.[c] || 0) > 0));
      if (k) { for (const cap of need) if ((k.caps?.[cap] || 0) > 0) out.suppress.push({ pid: k.pid, cap }); out.notes.push(`talks over ${k.name}`); }
      else out.notes.push("no carried tool or helper matches the route");
      understood = true;
    }
    if (/Block the assistant from supplying/.test(t)) {
      const only = String(ctx.text || "").match(/\b(Approach|Undertaking|Securing) with at least two clauses/);
      if (only && (at.kind !== "stage" || at.stage !== only[1])) out.manual.push(`Its effect applies only on ${only[1]}.`);
      else if (at.clauses.length < 2 && /at least two clauses/.test(t)) out.notes.push("does nothing: fewer than two clauses");
      else { const c = at.clauses.find((x) => assistantWith(x.cap)); if (c) out.blockAssist = c.cap; else out.notes.push("no eligible nonleader could supply a required capability"); }
      understood = true;
    }
    const rest = [/Call Away/i, /crew (?:loses|chooses)/i, /Crew chooses/, /Replace a named/, /Exchange their levels/, /lower \w+ by/i, /End the Night/, /Remove up to/, /cannot assist/, /Advance/];
    for (const r of rest) if (r.test(t)) { out.manual.push("Part of this card isn't automated: enter it by hand or use the toggles on the pieces."); break; }
    if (!understood && !out.manual.length) out.manual.push("This card's effect isn't automated: enter it by hand.");
    return out;
  }

  function reply(ctx) {
    const t = String(ctx.text || "");
    const out = { contribution: /External /.test(t), cancel: /Cancel its effect/.test(t), friend: null, notes: [], manual: [] };
    // C16 names a nonleader; C24 names any fatigued friend, the leader included.
    const pick = /Remove a committed friend's Fatigue/.test(t) ? (x) => x.fatigue : /Name a committed friend who is not leading/.test(t) ? (x) => !x.leader : null;
    if (pick) {
      const f = (ctx.party || []).find(pick);
      if (f) { out.friend = f.pid; out.notes.push(`names ${f.name}`); }
      else out.notes.push("nobody committed fits this Reply");
    }
    if (/name one required capability/.test(t)) out.manual.push("Name the capability at allocation.");
    return out;
  }

  const api = { intervention, reply, CAPS, STAGES };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.TOWSEffects = api;
})(typeof window !== "undefined" ? window : globalThis);
