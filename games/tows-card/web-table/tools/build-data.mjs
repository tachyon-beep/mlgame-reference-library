// SPDX-License-Identifier: MIT
// Build public/data/cards.json from the TOWS playtest Markdown sources.
// The sources are r10. r12 (26 Nov 2026) keeps r10 card values and uses the r11 vocabulary,
// so the r11 renames are applied here (see R11 below).
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const SRC = join(HERE, "..", "..", "playtest");
const OUT = join(HERE, "..", "public", "data", "cards.json");

// r11 renames (Intel→Notes, Reconnoitre→Look In, Reserve→Standby, Relocate→Reroute,
// Disperse→Clear Out, Sacrifice→Bump; Tuner and Off-book tags dropped).
// "signal reserve" and the verb "reserve" are unchanged in r11.
const R11 = [
  [/,? ?Tuner tag\.?/g, ""], [/,? ?Off-book tag\.?/g, ""],
  [/, (Tuner|Off-book)\b/g, ""], [/ and carries the Tuner tag/g, ""],
  [/\b1 (local )?Intel\b/g, "1 $1Note"], [/\bIntel\b/g, "Notes"],
  [/\bReconnoitre\b/g, "Look In"], [/\breconnoitre\b/g, "look in"],
  [/\bRelocate\b/g, "Reroute"], [/\bDisperse\b/g, "Clear Out"], [/\bDispersing\b/g, "Clearing Out"],
  [/\bsacrifices\b/g, "bumps"], [/\bSacrifice\b/g, "Bump"],
  [/\b(in|to|from|enters|including|across live zones and) reserve\b/g, "$1 standby"],
  [/\bReserve\b(?! the)/g, "Standby"],
];
const r11 = (s) => R11.reduce((t, [re, to]) => t.replace(re, to), s).replace(/\s+\./g, ".").replace(/\s{2,}/g, " ").trim();
const clean = (s) => r11(s.replace(/\*\*/g, ""));

const read = (f) => readFileSync(join(SRC, f), "utf8");
const cells = (line) => line.trim().replace(/^\||\|$/g, "").split("|").map((s) => s.trim());

// Flavour text keyed by ID.
const fiction = {};
for (const block of read("profile-fiction.md").split(/^### /m).slice(1)) {
  const [id, ...rest] = block.split("\n");
  fiction[id.trim()] = clean(rest.join(" "));
}

// Station directory.
const dir = read("directory.md");
const section = (title) => dir.split(/^## /m).find((b) => b.startsWith(title)) || "";
const rows = (text, re) => text.split("\n").filter((l) => re.test(l)).map(cells);

const friends = rows(section("The six friends"), /^\| (Heather|Devon|Nadia|Sam|Travis|Mara) \|/).map(([name, caps, flavour]) => ({
  id: "F-" + name.toUpperCase(), name, caps: clean(caps), text: clean(flavour), effort: 3, power: name === "Mara",
}));

const powers = {};
for (const [idName, faction, intervention, drive, anchor] of rows(section("Fixtures"), /^\| [XW]\d\d /)) {
  const [id, ...n] = idName.split(" ");
  powers[id] = { id, name: n.join(" "), kind: "power", faction, intervention: clean(intervention), drive: clean(drive), anchor: clean(anchor), tokenOnly: id.startsWith("X") };
}
const specialists = {};
for (const [idName, faction, move, pay, effect, anchor] of rows(section("Station specialists"), /^\| S\d\d /)) {
  const [id, ...n] = idName.split(" ");
  specialists[id] = { id, name: n.join(" "), kind: "specialist", faction, move: +move, pay: +pay, effect: clean(effect), anchor: clean(anchor) };
}
const holdings = {};
for (const [idName, owner, hire, helper] of rows(section("Holdings"), /^\| H\d\d /)) {
  const [id, ...n] = idName.split(" ");
  const [helperName, ...profile] = clean(helper).split(", ");
  holdings[id] = { id, name: n.join(" "), kind: "holding", owner: owner === "Crew" ? "crew" : "world", faction: owner === "Crew" ? null : owner, hire: +hire, helper: helperName, helperText: profile.join(", ") };
}
// Faction base helpers come from H01–H08.
const factionHelper = {};
for (const h of Object.values(holdings)) if (h.faction && +h.id.slice(1) <= 8) factionHelper[h.faction] = h.id;

// Draw decks.
const deckCards = {};
const decks = { crew: [], world: [] };
for (const line of read("decks.md").split("\n")) {
  if (!/^\| [CW]\d\d \|/.test(line)) continue;
  const [id, name, count, cost, play] = cells(line);
  const side = id[0] === "C" ? "crew" : "world";
  let text = clean(play);
  const type = /^Tool\./.test(play) ? "Tool" : /^Fixture\./.test(play) ? "Power" : /attachment/i.test(play.split(".")[0]) ? "Attachment"
    : /^Day\./.test(play) ? "Day Plan" : /Reply/.test(play.split(".")[0] + play.split(".")[1]) ? "Night Plan · Reply" : "Night Plan";
  if (type === "Power" && powers[id]) {
    const p = powers[id];
    text = `Fixture (${p.faction}). Intervention: ${p.intervention} Drive: ${p.drive}. Anchor: ${p.anchor}.`;
  }
  deckCards[id] = { id, name, side, count: +count, cost: +cost, type, text, fiction: fiction[id] || "" };
  for (let i = 0; i < +count; i++) decks[side].push(id);
}

// Programmes.
const programmes = {};
for (const block of read("programmes.md").split(/^## /m).slice(1)) {
  const [head, ...lines] = block.split("\n");
  const m = head.match(/^(P\d\d) — (.+)$/);
  if (!m) continue;
  const [, id, name] = m;
  const body = lines.filter((l) => l.trim());
  const story = clean(body.find((l) => !l.startsWith("|") && !l.startsWith("**")) || "");
  const stats = body.find((l) => /^\*\*(Minor|Major)\.\*\*/.test(l)) || "";
  const arrLine = body.find((l) => l.startsWith("**Arrivals:**")) || "";
  const facLine = body.find((l) => l.startsWith("**Faction:**")) || "";
  const get = (re) => (stats.match(re) || [])[1];
  const arrivals = {};
  const arrText = (arrLine.match(/\*\*Arrivals:\*\* (.*?)\s*\*\*Reward:\*\*/) || [])[1] || "";
  for (const part of arrText.replace(/\.$/, "").split(";")) {
    const am = part.trim().match(/^([IV]+): (.+)$/);
    if (!am) continue;
    for (const item of am[2].split(",")) {
      const t = item.trim();
      let ref, temp = /temporary/.test(t);
      const fm = t.match(/^(F\d) helper/);
      if (fm) ref = { type: "helper", holding: factionHelper[fm[1]], faction: fm[1] };
      else ref = { type: t[0] === "H" ? "holding" : t[0] === "S" ? "specialist" : "power", id: t.split(" ")[0], temp };
      (arrivals[am[1]] ||= []).push(ref);
    }
  }
  const positions = [];
  for (const l of body) {
    if (!/^\| [IV]+[ (|]/.test(l)) continue;
    const [dial, a, u, s, effect] = cells(l);
    const route = (cell) => cell.split("<br>").map((r) => {
      const closed = /^~~/.test(r);
      const t = r.replace(/~~/g, "");
      const hard = t.includes("◆");
      const rm = t.replace("◆", "").trim().match(/^([AB]): (.+)$/);
      return { route: rm[1], req: rm[2].replace(/ AND /g, " + "), hard, closedWhenTight: closed };
    });
    positions.push({
      pos: dial.split(" ")[0], tight: /tight/.test(dial), final: /final/.test(dial),
      stages: { Approach: route(a), Undertaking: route(u), Securing: route(s) },
      effect: effect === "—" ? "" : clean(effect),
    });
  }
  const reward = clean((arrLine.match(/\*\*Reward:\*\* (.*)$/) || [])[1] || "none");
  // What each route is, in a few words: "**Routes:** Approach A: …; B: …. Undertaking A: …. Securing A: …; B: …."
  const routeNames = {};
  const routesLine = (body.find((l) => l.startsWith("**Routes:**")) || "").replace("**Routes:**", "").trim().replace(/\.$/, "");
  for (const part of routesLine.split(". ")) {
    const sm = part.match(/^(Approach|Undertaking|Securing) (.+)$/);
    if (!sm) continue;
    for (const one of sm[2].split("; ")) {
      const om = one.match(/^([AB]): (.+)$/);
      if (om) (routeNames[sm[1]] ||= {})[om[1]] = clean(om[2]);
    }
  }
  if (Object.keys(routeNames).length !== 3) throw new Error(`${id}: route descriptions missing`);
  programmes[id] = {
    id, name, story,
    size: /Major/.test(stats) ? "Major" : "Minor",
    final: get(/Final position \*\*([IV]+)\*\*/),
    hold: get(/Ratings at \*\*([IV]+)\*\*/) || null,
    finale: /\*\*Finale\.\*\*/.test(stats),
    tightFrom: get(/tight from \*\*([IV]+)\*\*/),
    securePoints: +(get(/Secured \*\*(\d+) points?\*\*/) || 0),
    worldPoints: +(get(/Airs \*\*(\d+) points?\*\*/) || 0),
    familiar: get(/Familiar from \*\*([IV]+)\*\*/) || null,
    faction: (facLine.match(/\*\*Faction:\*\* (F\d)/) || [])[1],
    desk: clean((facLine.match(/\*\*Desk:\*\* ([^·]+?) ·/) || [])[1] || ""),
    arrivalsText: clean(arrText), arrivals, reward, positions, routeNames,
  };
  if (positions.length < 3) throw new Error(`${id}: parsed ${positions.length} positions`);
}

// Prelude: Before the Schedule (playtest/prelude.md). The three openers join the programme table with size "Prelude".
const prelude = { openers: [] };
{
  const text = read("prelude.md");
  const blocks = text.split(/^## /m).slice(1);
  const field = (body, label) => clean(((body.match(new RegExp(`\\*\\*${label}\\.?\\*\\*:?\\s*([^\\n]*)`)) || [])[1] || "").trim());
  for (const block of blocks) {
    const [head, ...lines] = block.split("\n");
    const body = lines.join("\n");
    if (/^O0/.test(head)) {
      const paras = lines.filter((l) => l.trim() && !/^\*[^*]/.test(l.trim()));
      prelude.signOn = clean(paras.find((l) => !l.startsWith("**")) || "");
      prelude.closing = field(body, "Closing text");
      prelude.closingSecured = clean(((body.match(/\*\*If the crew Secured an opener, add:\*\*\s*(.*)/) || [])[1] || "").replace(/^"|"$/g, ""));
      prelude.closingNone = clean(((body.match(/\*\*If the crew Secured none, add:\*\*\s*(.*)/) || [])[1] || "").replace(/^"|"$/g, ""));
      continue;
    }
    const m = head.match(/^(O\d) — (.+)$/);
    if (!m) continue;
    const [, id, name] = m;
    const story = clean(lines.find((l) => l.trim() && !l.startsWith("**") && !l.startsWith("|")) || "");
    const faction = (body.match(/Desk:\*\*[^\n]*?(F\d)/) || [])[1];
    const desk = clean((body.match(/\*\*Desk:\*\* ([^·\n]+?) · F\d/) || [])[1] || "");
    const headStart = clean(((body.match(/\*\*Head start if Secured:\*\*\s*([^\n]*)/) || [])[1] || ""));
    const positions = [];
    for (const l of lines) {
      if (!/^\| [IV]+ \|/.test(l)) continue;
      const [dial, a, u, sec] = cells(l);
      const route = (cell) => cell.split("<br>").map((r) => { const rm = r.trim().match(/^([AB]): (.+)$/); return { route: rm[1], req: rm[2].replace(/ AND /g, " + "), hard: false, closedWhenTight: false }; });
      positions.push({ pos: dial, tight: false, final: false, stages: { Approach: route(a), Undertaking: route(u), Securing: route(sec) }, effect: "" });
    }
    const helper = factionHelper[faction];
    programmes[id] = {
      id, name, story, size: "Prelude", final: null, hold: null, tightFrom: null, familiar: null, securePoints: 0, worldPoints: 0, faction, desk,
      arrivalsText: `I: ${faction} helper`, arrivals: { I: [{ type: "helper", holding: helper, faction }] }, reward: headStart ? `Head start: ${headStart}` : "none", positions,
      prelude: { headStart, trail: field(body, "The trail"), secured: field(body, "Secured"), salvaged: field(body, "Salvaged"), conclusion: field(body, "Airs"), leftBehind: field(body, "Left behind") },
    };
    if (positions.length !== 2) throw new Error(`${id}: parsed ${positions.length} prelude rows`);
    prelude.openers.push(id);
  }
  if (prelude.openers.length !== 3) throw new Error("expected three prelude openers");
}

// Icons from the TOWS design system (edition/master-manual/design-system/assets), recoloured to currentColor.
// r11/r12 call the eye mark Notes, so intel.svg is published as "notes".
const DS = join(HERE, "..", "..", "edition", "master-manual", "design-system", "assets");
const icons = {};
for (const [dir, names] of [["Capabilities", ["wiring", "privacy", "voice", "hands", "memory", "signal"]], ["Marks", ["hard", "tight", "seal", "supply", "intel", "effort", "fatigue", "stun", "used"]], ["Phases", ["dawn", "day", "dusk", "night", "aftermath"]], ["Seats", ["crew", "world"]]]) {
  for (const n of names) {
    const svg = readFileSync(join(DS, dir, n + ".svg"), "utf8");
    const viewBox = svg.match(/viewBox="([^"]+)"/)[1];
    const fillRule = (svg.match(/<svg[^>]*fill-rule="([^"]+)"/) || [])[1] || "nonzero";
    const body = svg.replace(/^[\s\S]*?<svg[^>]*>/, "").replace(/<\/svg>\s*$/, "").replace(/<title>[\s\S]*?<\/title>/, "").replace(/#1c1a17/g, "currentColor").trim();
    icons[n === "intel" ? "notes" : n] = { viewBox, fillRule, body };
  }
}

// Endings read after the final score: the rulebook's prompts and the Years later reading (edition/programme-endings.md).
// Nothing here changes a result; the table only deals the lines in order so nobody has to work out which apply.
const yearsLater = (() => {
  const md = readFileSync(join(HERE, "..", "..", "edition", "programme-endings.md"), "utf8");
  const rb = read("rulebook.md");
  const sec = (text, head, level = "##") => {
    const i = text.indexOf(`\n${head}\n`); if (i < 0) throw new Error(`programme-endings.md: no ${head}`);
    const rest = text.slice(i + head.length + 2);
    const stop = rest.search(new RegExp(`\\n#{2,${level.length}} |\\n---\\s*\\n`));
    return stop < 0 ? rest : rest.slice(0, stop);
  };
  const paras = (t) => t.split(/\n\s*\n/).map((x) => x.trim()).filter((x) => x && !/^---/.test(x));
  const bold = (t) => { const m = t.match(/^\*\*(.+?)\*\*\s*([\s\S]*)$/); return m ? [m[1].replace(/\.$/, ""), m[2]] : [null, t]; };
  const prompt = (label) => clean(((rb.match(new RegExp(`\\*\\*${label}\\.\\*\\*\\s*([^\\n]*)`)) || [])[1] || ""));
  const ylSec = sec(md, "## Years later", "##");
  const intro = paras(ylSec.slice(0, ylSec.indexOf("### "))).map(clean);
  const lines = {};
  for (const p of paras(sec(md, "### Program lines", "###"))) {
    const m = p.match(/^\*\*(P\d\d) ([^*]+)\*\*\s*·[^.]*?points?\.\s*([\s\S]*)$/);
    if (m) lines[m[1]] = clean(m[3].replace(/\s*\*Coda available\.\*\s*$/, ""));
  }
  const codas = {};
  const hard = paras(sec(md, "## After a particularly hard game"));
  for (let i = 0; i < hard.length; i++) {
    const m = hard[i].match(/^\*\*(P\d\d) [^*]+\*\*\s*([\s\S]*)$/);
    if (m && hard[i + 1]?.startsWith(">")) codas[m[1]] = { when: clean(m[2]), text: clean(hard[i + 1].replace(/^>\s*/gm, "")) };
  }
  const ww = paras(sec(md, "### If the World won with 10 or more", "###"));
  const glimpses = ww.slice(1).map((p) => { const [title, text] = bold(p); return { title, text: clean(text) }; }).filter((g) => g.title);
  const cw = paras(sec(md, "### If the Crew won", "###"));
  const kept = {}; let handover = [];
  for (let i = 2; i < cw.length; i++) {
    const [title, text] = bold(cw[i]);
    const m = title && title.match(/^(P\d\d) /);
    if (m) kept[m[1]] = clean(text);
    else if (title === "The Handover") handover = [clean(text), ...cw.slice(i + 1).map(clean)];
  }
  // Each program's three endings, shown at the table when it departs.
  const endings = {};
  for (const block of md.split(/\n## /).slice(1)) {
    const m = block.match(/^(P\d\d) — /); if (!m) continue;
    const e = { Secure: [], Salvage: [], Airs: [] };
    for (const x of block.matchAll(/^\*\*(Secure|Salvage|Airs)(?: · ([^*]+?))?\.\*\*\s*(.*)$/gm)) e[x[1]].push({ label: x[2] ? clean(x[2]) : "", text: clean(x[3]) });
    endings[m[1]] = e;
  }
  if (Object.keys(endings).length !== 30 || Object.values(endings).some((e) => !e.Secure.length || !e.Salvage.length || !e.Airs.length)) throw new Error("programme-endings.md: each program needs Secure, Salvage and Airs");
  const out = {
    endings,
    prompts: { after: prompt("After the final score"), crew: prompt("Crew victory"), world: prompt("World victory"), draw: clean((rb.match(/On a draw, ([^.]*\.)/) || [])[0] || "") },
    intro, lines, codas,
    worldWin: { intro: clean(ww[0]), glimpses },
    crewWin: { intro: clean(cw[0]), order: clean(cw[1]), kept, handover },
  };
  if (Object.keys(lines).length !== 30) throw new Error(`Years later: parsed ${Object.keys(lines).length} program lines`);
  if (glimpses.length < 1 || !handover.length || !out.prompts.after) throw new Error("Years later: missing a section");
  return out;
})();

// The printed books show one label per piece: its desk beside the faction code ("Desk: Booking · F6").
// Fixtures, specialists and helpers take the desk that drives their faction (playtest/references.py DESKS);
// programs name their own desk, chosen by story.
const factions = { F1: "The Archive", F2: "Booking", F3: "Engineering", F4: "The Call-In Line", F5: "The Call-In Line", F6: "Booking", F7: "The Host", F8: "The Archive" };
const out = {
  source: "tachyon-beep/ml_card_game playtest/*.md and edition/programme-endings.md (RC1), built by web-table/tools/build-data.mjs",
  licence: "The One Who Stayed theme text: CC BY 4.0, The One Who Stayed project. Produced with AI assistance.",
  factions, friends, powers, specialists, holdings, factionHelper, deckCards, decks, programmes, prelude, icons, yearsLater,
};
if (decks.crew.length !== 40 || decks.world.length !== 40) throw new Error(`deck sizes ${decks.crew.length}/${decks.world.length}`);
if (Object.values(programmes).filter((p) => p.size !== "Prelude").length !== 30) throw new Error("expected 30 programmes");
mkdirSync(dirname(OUT), { recursive: true });
writeFileSync(OUT, JSON.stringify(out, null, 1));
const leftovers = JSON.stringify(out).match(/\b(Intel|Reconnoitre|Relocate|Disperse|Sacrifice|Tuner|Off-book)\b/g);
console.log(`wrote ${OUT}: ${Object.keys(programmes).length - prelude.openers.length} programmes + ${prelude.openers.length} prelude openers, ${decks.crew.length}+${decks.world.length} cards, ${Object.keys(powers).length} powers, ${Object.keys(specialists).length} specialists, ${Object.keys(holdings).length} holdings`);
if (leftovers) console.log("r10 words left:", leftovers);
