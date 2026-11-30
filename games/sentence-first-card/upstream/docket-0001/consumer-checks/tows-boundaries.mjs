// Directed cases. State preparation is explicit; each observed decision uses the external table API.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
import "./fixed-environment.mjs";
const root = resolve(process.argv[2]);
const { newState, setupGame, apply, place, viewFor } = await import(pathToFileURL(resolve(root, "server/game.mjs")));
const { planAftermath, parseCaps } = await import(pathToFileURL(resolve(root, "server/rules.mjs")));
const data = JSON.parse(readFileSync(resolve(root, "public/data/cards.json"), "utf8"));
const report = {};
function fresh() {
  const s = newState("boundary");
  setupGame(s, data, {rules: "guided"});
  return s;
}
const go = (s, seat, type, args = {}, stock = data) => apply(s, stock, seat, {type,...args});
const board = s => s.zones.board.map(id => s.pieces[id]);
function dusk(s) {
  go(s, "crew", "dawnUpkeep");
  go(s, "world", "dayPass");
  go(s, "crew", "dayPass");
}
for (const [card,cap,effect] of [["W11","Voice","prevent"],["W12","Wiring","negate"]]) {
  let s, target, route;
  for (let i=0; !route && i<100; i++) {
    s=fresh();
    for (target of board(s)) {
      const row=data.programmes[target.ref].positions[target.counters.dial];
      route=row.stages.Approach.find(r=>r.req.includes(cap) && (card!=="W12" || r.req.includes("Signal"))
        && !(row.tight && r.closedWhenTight));
      if (route) break;
    }
  }
  assert.ok(route);
  const plan = Object.values(s.pieces).find(p=>p.ref===card);
  place(s,plan.pid,"hand:world");
  dusk(s);
  const friends=s.zones["home:friends"].map(pid=>s.pieces[pid]);
  const leader=card==="W12" ? friends.find(f=>parseCaps(data.friends.find(row=>row.id===f.ref).caps).Signal) : friends[0];
  go(s,"crew","duskCommit",{pid:target.pid,friends:[leader.pid]});
  go(s,"crew","toNight");
  const before={cue:s.players.crew.cues, supplies:s.players.world.supplies, response:s.players.world.responses,
    effort:leader.counters.effort, stage:target.counters.stage};
  go(s,"crew","nightChallenge",{route:route.route,leader:leader.pid});
  const allocation=card==="W12"?[{source:leader.pid,cap:"Signal"}]:[];
  if (card==="W12") {
    const ordinary=structuredClone(s);
    go(ordinary,"world","nightNoIntervene");
    go(ordinary,"crew","nightNoReply");
    go(ordinary,"crew","nightAllocate",{contrib:allocation});
    assert.equal(ordinary.night.transmissions, (s.night.transmissions || 0) + 1);
    assert.equal(ordinary.night.attempt.step,"check");
  }
  go(s,"world","nightIntervene",{source:plan.pid,[effect]:true});
  go(s,"crew","nightNoReply");
  const ended=go(s,"crew","nightAllocate",{contrib:allocation});
  assert.equal(s.night.transmissions || 0, 0);
  assert.equal(s.night.attempt,null);
  assert.equal(s.pieces[plan.pid].zone,"discard:world");
  assert.equal(s.players.crew.cues,before.cue-1);
  assert.equal(s.players.world.responses,before.response-1);
  assert.equal(s.players.world.supplies,before.supplies-data.deckCards[card].cost-1);
  assert.equal(leader.counters.effort,before.effort-(effect==="negate"?1:0));
  assert.equal(target.counters.stage,before.stage);
  assert.match(ended.summary,effect==="negate"?/Cut Off after allocation/:/effort is released/);
  assert.throws(()=>go(s,"crew","nightResolve"),/Allocate first/);
  report[card]={effect,attemptClosed:true,cueSpent:1,responseSpent:1,worldSuppliesSpent:before.supplies-s.players.world.supplies,
    effortSpent:before.effort-leader.counters.effort,separateCheckAvailable:false};
  if (card==="W12") report.W12.signalTransmissions={paidUnderCutOff:0,sameAllocationUnopposed:1};
}

function awardScenario(ref, changes = {}, defer = false) {
  const s=fresh(), stock=structuredClone(data), live=board(s), subject=live[0];
  subject.ref=ref;
  Object.assign(stock.programmes[ref], changes);
  for (const p of live) p.counters.dial=0;
  if(defer) {
    for (const p of live.slice(1,3)) {p.ref="P01"; p.counters.dial=3;}
  }
  function settle(dial) {
    s.meta.phase="Aftermath"; s.aftermathDone=false; s.night={declined:true,ended:true};
    subject.counters.dial=dial;
    const plan=planAftermath(s,stock), row=plan.paid.find(r=>r.pid===subject.pid);
    go(s,"world","aftermath",{},stock);
    return row?.paid ?? 0;
  }
  const first=settle(2), afterFirst=subject.counters.holdPaid || 0;
  const retry=defer ? settle(2) : 0;
  const last=settle(3);
  assert.equal(s.pieces[subject.pid].zone,"resolved");
  return [first,afterFirst,retry,last];
}
report.hold = {
  zeroNoMark: awardScenario("P05"), positiveSyntheticNoMark: awardScenario("P01", {hold: null}),
  printedMark: awardScenario("P01"), cappedThenPaid: awardScenario("P01", {}, true)
};
assert.deepEqual(report.hold,{zeroNoMark:[0,0,0,0],positiveSyntheticNoMark:[0,0,0,2],
  printedMark:[1,1,0,1],cappedThenPaid:[0,0,1,1]});

// The builder separately accepted this invalid definition. Observe the first payment at Ratings III.
const [paidOnInvalidMark] = awardScenario("P01", {worldPoints: 0});
assert.equal(paidOnInvalidMark, 1);
report.invalidStock = {zeroAwardWithRatings: {expected: "reject definition", observedHoldPaid: paidOnInvalidMark}};

const atDusk=fresh(); dusk(atDusk);
for(const seat of ["crew","world"]) while(atDusk.zones["hand:"+seat].length<8)
  place(atDusk,atDusk.zones["deck:"+seat][0],"hand:"+seat);
const crewCards=atDusk.zones["hand:crew"], worldCard=atDusk.zones["hand:world"][0];
const branch=i=>{
  const s=structuredClone(atDusk);
  const ack=go(s,"crew","duskDiscard",{cards:[crewCards[i]]});
  assert.ok(ack.hideAll);
  return s;
};
const a=branch(0), b=branch(1);
for(const viewer of ["world",null]) {
  assert.deepEqual(viewFor(a,viewer,data),viewFor(b,viewer,data));
  assert.deepEqual(viewFor(a,viewer,data),viewFor(JSON.parse(JSON.stringify(a)),viewer,data));
}
go(a,"world","duskDiscard",{cards:[worldCard]});
assert.equal(a.pieces[worldCard].zone,"discard:world");
assert.equal(a.pieces[crewCards[0]].zone,"discard:crew");
assert.ok(viewFor(a,"world",data).pieces[crewCards[0]].ref);
const raw=structuredClone(atDusk);
go(raw,"crew","move",{pid:crewCards[0],to:"discard:crew"});
assert.ok(viewFor(raw,"world",data).pieces[crewCards[0]].ref && raw.zones["hand:world"].length===8);
report.discard={guidedDuskDiscardHidesFirstChoice:true,serializedOpposingViewMatches:true,
  jointReveal:true,genericMoveExposesFirstChoice:true};

// Recovery fixture at Dawn, after arrivals with a departed programme and one unbound Plan per role.
const recovery=fresh();
const gone=board(recovery)[0];
for(const seat of ["crew","world"]) {
  const p=Object.values(recovery.pieces).find(p=>p.kind==="card" && p.owner===seat &&
    /Plan/.test(data.deckCards[p.ref]?.type));
  p.faceUp=false; place(recovery,p.pid,`p:${gone.pid}:plans`);
}
for(const p of board(recovery)) p.counters.dial=0;
gone.counters.dial=data.programmes[gone.ref].positions.length-1;
recovery.meta.phase="Aftermath";recovery.night={declined:true,ended:true};
go(recovery,"world","aftermath");go(recovery,"world","dawnAdvance");
go(recovery,"world","dawnRefill",{pid:recovery.zones.queue[0]});go(recovery,"world","dawnArrivals");
const first=recovery.zones["unbound:crew"][0];
assert.ok(first && recovery.zones["unbound:world"].length===1);
const destination=`p:${recovery.zones.board[0]}:plans`;
go(recovery,"crew","move",{pid:first,to:destination,faceUp:false});
const visible=viewFor(recovery,"world",data).pieces[first];
assert.equal(visible.ref,undefined);
assert.equal(visible.zone,destination);
assert.equal(recovery.zones["unbound:world"].length,1);
report.recovery={firstDestinationAlreadyPublic:true,firstCardIdentityHidden:true,secondChoiceOutstanding:true};
// Independent review sequences. These assertions document the pinned table's current behaviour.
const opener = newState("late-residue");
go(opener, "crew", "setup", {options: {prelude: true}});
for (let i = 0; i < 2; i++) go(opener, "world", "preludeHelper", {pid: opener.zones.board[0]});
for (let i = 0; i < 2; i++) {
  go(opener, "crew", "preludeDawn");
  go(opener, "crew", "duskDecline");
  go(opener, "crew", "toNight");
  go(opener, "world", "aftermath");
}
assert.ok(opener.meta.residue);
assert.equal(opener.zones["hand:world"].length, 5);
go(opener, "crew", "dawnUpkeep");
assert.equal(opener.meta.phase, "Day");
assert.equal(viewFor(opener, "world", data).zones["hand:world"].length, 6);
go(opener, "world", "preludeResidue", {pid: opener.zones.board[0]});
assert.equal(opener.meta.residue, false);
report.setup = {worldHandSizeBeforeLateResidue: 6, placementAcceptedIn: "Day"};

const pending = fresh();
go(pending, "crew", "dawnUpkeep");
for (let i = 0; i < 4; i++) go(pending, pending.day.turn, "dayAct", {act: "draw"});
go(pending, "world", "dayPass");
go(pending, "crew", "dayPass");
const [initial, replacement] = pending.zones["hand:crew"];
const target = pending.zones.board[0], friend = pending.zones["home:friends"][0];
go(pending, "crew", "duskDiscard", {cards: [initial]});
go(pending, "crew", "duskCommit", {pid: target, friends: [friend]});
const worldView = viewFor(pending, "world", data);
assert.equal(pending.zones["hand:crew"].length, 8);
assert.equal(pending.zones["hand:world"].length, 8);
assert.equal(worldView.rules.night.target, target);
assert.equal(worldView.pieces[friend].zone, `p:${target}:visitors`);
go(pending, "crew", "duskDiscard", {cards: [replacement]});
go(pending, "world", "duskDiscard", {cards: [pending.zones["hand:world"][0]]});
assert.equal(pending.pieces[initial].zone, "hand:crew");
assert.equal(pending.pieces[replacement].zone, "discard:crew");
report.discard.commitmentVisibleBeforeJointDiscard = true;
report.discard.pendingSelectionCanBeReplaced = true;

// Select a deal with X00 at a Hands/Wiring Approach and W12 naturally in hand.
function archivistCase() {
  for (let i = 0; i < 2000; i++) {
    const s = fresh(), program = board(s)[1];
    if (!["P06", "P11"].includes(program.ref)) continue;
    const row = data.programmes[program.ref].positions[program.counters.dial];
    const route = row.stages.Approach.find(r => r.req.includes("Hands") && r.req.includes("Wiring")
      && !(row.tight && r.closedWhenTight));
    if (!route) continue;
    dusk(s);
    const w12 = s.zones["hand:world"].map(id => s.pieces[id]).find(p => p.ref === "W12");
    if (!w12) continue;
    const archivist = s.zones[`p:${program.pid}:power`].map(id => s.pieces[id]).find(p => p.ref === "X00");
    const devon = s.zones["home:friends"].map(id => s.pieces[id]).find(p => p.ref === "F-DEVON");
    go(s, "crew", "duskCommit", {pid: program.pid, friends: [devon.pid]});
    go(s, "crew", "toNight");
    go(s, "crew", "nightChallenge", {route: route.route, leader: devon.pid});
    go(s, "world", "nightIntervene", {source: w12.pid, negate: true});
    go(s, "crew", "nightNoReply");
    const before = devon.counters.effort;
    go(s, "crew", "nightAllocate", {contrib: [{source: devon.pid, cap: "Hands"}]});
    assert.equal(before - devon.counters.effort, 1);
    assert.equal(s.night.attempt, null);
    assert.equal(archivist.counters.strain, 0);
    assert.equal(archivist.counters.drive, 0);
    return {handsEffortSpent: 1, expectedStrain: 1, observedStrain: 0, driveMarked: false};
  }
  throw Error("No matching Archivist/W12 deal in the fixed sequence");
}
report.W12.archivist = archivistCase();
console.log(JSON.stringify(report,null,2));
