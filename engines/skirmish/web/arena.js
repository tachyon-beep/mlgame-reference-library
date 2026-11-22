import {Board,arenaLabel,actionLabel,injuryFace,showReferenceCheckpoint,opponentMenuOrder} from "./board.js";

const $ = id => document.getElementById(id);
const board = new Board($("board"));
const match = {id:null, imported:null, seed:null, opponent:null, referenceSide:0, frames:[], index:0, running:false};
const sharedSide=new URLSearchParams(location.search).get("reference_side")==="1"?1:0;
const seatSelect=$("reference-side");
seatSelect.value=String(history.state?.nextReferenceSide??sharedSide);
const setupSide=()=>Number(seatSelect.value);
const liveMatchKey="underhive.live-match";
const recoveryKey="underhive.last-decision";
const trailKey="underhive.trail-fighter";
const scaleOpeningHelp="The first two openings share a seed. The two ×1 openings change only the seed. At East quay, predict B1’s next action and press Step.";
const pairedOpenings=[
  {
    lineup:"scales",predict:true,
    identity:"48e66c0b48c826ee496ca639aa1e0df965bafa43188e8d853d574c69969867d9",seed:"11",sequence:1,fighter:2,
    summary:"Compare live openings",
    help:scaleOpeningHelp,
    examples:[["scale_0","Veteran ×0","move","dock"],["scale_100","Veteran ×1","move","dock"],
      ["scale_100","Veteran ×1 · different seed","move","dock","834120128"]]
  },
  {
    lineup:"scales",predict:true,playerKey:"516101:trained",
    identity:"080405eccd88954c34ec651afd47902b201f98f74cefd7b8619d410b9fda0b2a",seed:"3417164000",sequence:1,fighter:2,
    summary:"Compare live openings",
    help:scaleOpeningHelp,
    examples:[["scale_0","Veteran ×0","move","dock"],["scale_100","Veteran ×1","move","dock"],
      ["scale_100","Veteran ×1 · different seed","move","dock","3417164165"]]
  },
  {
    lineup:"gym",predict:true,playerKey:"516101:trained",
    identity:"b612f1ba5e8b7f80600cd9ae751b976e0569992bc69a61a859517db9bd146bc4",seed:"3678500000",sequence:21,fighter:0,
    summary:"Compare training stages",
    help:"Play to the same position after 21 decisions. Pick what the opponent will do next.",
    prompt:"Predict the opponent’s next action, then press Step.",
    examples:[["initial","Initial weights","hold",null],["Halfway","Halfway","hold",null],["trained","Trained weights","hold",null]]
  },
  {
    lineup:"gym",predict:false,
    identity:"66bd43469221111d4189e47a47a2059a39fad0e74673cce7177aef07b7b15186",seed:"269000061",sequence:1,fighter:3,
    summary:"Compare before and after training",
    help:"Play B2’s first decision live with the same seed and Reference deployment.",
    examples:[["initial","Before training","hold",null],["trained","After 3,072 games","move","dock"]]
  }
];
let openingStudy;
let trailFighter="",trailRoster;
let policies, preview, timer, generation=0, busy=false, starting=false, cursorRevision=0;
let importRequest=0, importController, continuing=false, observationRequest;
let momentSearch, linkedDecision, seriesBinding, breakdownFrame, breakdownRequest;
let renderedActionMenu;
const current=()=>match.frames[match.index];
const head=()=>match.frames.length-1;
const same=(a,b)=>String(a)===String(b);
const alternativesList=new Intl.ListFormat("en",{type:"disjunction"});
function holdAlternatives(frame){
  if(frame?.event?.kind!=="hold"||!Array.isArray(frame.legal))return "";
  const kinds=new Set(frame.legal.filter(a=>same(a.fighter,frame.event.fighter)).map(a=>a.kind));
  if(!kinds.delete("hold"))return "";
  if(!kinds.size)return "Hold was this fighter’s only legal action.";
  const verbs={move:"move",aim:"aim",shoot:"shoot",crawl:"crawl",stand_up:"stand up",blind_fire:"fire blind",reload:"reload"};
  if(![...kinds].every(kind=>Object.hasOwn(verbs,kind)))return "";
  return "Could "+alternativesList.format([...kinds].map(kind=>verbs[kind]))+".";
}
const legalAtCursor=()=>match.frames[match.index+1]?.legal??current()?.nextLegal;
function aimCaption(frame,before){
  if(frame?.event?.kind!=="aim")return "";
  const after=frame.state,actor=frame.event.fighter;
  if(before?.actions_left===1&&before.aimed===false&&before.active===actor&&
      after.active===null&&after.actions_left===0&&after.aimed===false)return "Aim expired as the activation ended.";
  if(after.active!==actor||after.actions_left!==1||after.aimed!==true)return "";
  const fighter=after.fighters.find(f=>f.id===actor&&f.team===frame.event.team&&f.team===after.turn);
  const menu=legalAtCursor();
  if(!fighter||!menu?.length||!menu.every(a=>a.fighter===actor))return "";
  const shots=menu.filter(a=>a.kind==="shoot"||a.kind==="blind_fire");
  if(!shots.length)return "No legal shot for "+fighter.name+" this activation.";
  const targets=shots.map(a=>after.fighters.find(f=>f.id===a.target)?.name);
  return targets.every(Boolean)?fighter.name+" can shoot "+alternativesList.format([...new Set(targets)])+" with the remaining action.":"";
}
const opponentById=id=>policies?.opponents.find(o=>same(o.id,id));
const refName=()=>policies?.reference.label||"Reference";
function oppName(){
  const id=match.opponent??$("opponent").value;
  const archivedNames={initial:"Initial weights",trained:"Trained weights",rookie:"Rookie",regular:"Regular",veteran:"Veteran",
    lower_midpoint:"Lower midpoint",upper_midpoint:"Upper midpoint"};
  if(match.imported&&/^local-[a-f0-9]{64}$/.test(id)){
    const digest=match.imported.policyProvenance?.opponent.model_sha256;
    return digest?"Local checkpoint "+digest.slice(0,8):"Local checkpoint";
  }
  if(match.imported&&/^scale_(0|25|50|75|100)$/.test(id)){
    return opponentById(id)?.label??"Veteran ×"+Number(id.slice(6))/100;
  }
  if(match.imported)return Object.hasOwn(archivedNames,id)?archivedNames[id]:id||"Opponent";
  return opponentById(id)?.label??(Object.hasOwn(archivedNames,id)?archivedNames[id]:id||"Opponent");
}
const referenceSide=()=>current()?match.referenceSide:setupSide();
const names=()=>referenceSide()===0?[refName(),oppName()]:[oppName(),refName()];
function roundPriority(state,event,before){
  if(!Number.isInteger(before?.round)||event?.round!==before.round||state.round!==before.round+1||
      event.new_round!==state.round||![0,1].includes(before.priority)||state.priority!==state.turn||
      state.recovery||state.active!=null)return "";
  const rolls=event.priority_rolls;
  if(!Array.isArray(rolls)||rolls.length!==1||!Array.isArray(rolls[0])||rolls[0].length!==2||
      !rolls[0].every(die=>Number.isInteger(die)&&die>=1&&die<=6)||
      JSON.stringify(rolls)!==JSON.stringify(state.priority_rolls))return "";
  const [a,b]=rolls[0],tied=a===b,winner=tied?1-before.priority:Number(b>a);
  if(winner!==state.priority)return "";
  const name=names()[winner],prefix="Round "+state.round+" · ";
  return tied?prefix+a+"–"+b+" tie passes priority to "+name:
    prefix+name+" wins priority "+rolls[0][winner]+"–"+rolls[0][1-winner];
}
function nextActor(state,event,before){
  if(!state||state.done||![0,1].includes(state.turn))return "";
  const team=state.fighters.filter(f=>f.team===state.turn&&f.alive);
  const patient=state.recovery;
  const eligible=patient?team.filter(f=>f.id===patient.fighter):
    state.active!=null?team.filter(f=>f.id===state.active):team.filter(f=>f.ready);
  const label=patient?(patient.rolls.length?"Next recovery die choice":"Next recovery"):"Next";
  const turn=roundPriority(state,event,before)||label+" · "+names()[state.turn];
  return eligible.length===1?turn+" · "+eligible[0].name:turn;
}
const catalog=()=>[policies.reference,...policies.opponents];
const policyName=id=>catalog().find(p=>p.id===id)?.label??id;
const validSeed=text=>/^\d+$/.test(text)&&Number.isSafeInteger(Number(text));
function decisionParams(){
  const frame=current();
  if(!match.id||match.imported||frame?.state.arena!=="demo"||!frame.event||seriesBinding?.error)return null;
  return {opponent:match.opponent,seed:match.seed,reference_side:match.referenceSide,
    series_identity:policies.series_identity,decision:match.index,choice:actionKey(frame.event)};
}
function decisionURL(params){return "/?"+new URLSearchParams(params)}
function savedDecision(id){
  try{
    const stored=JSON.parse(sessionStorage.getItem(recoveryKey));
    if(!stored||stored.id!==id)return null;
    const {opponent,seed,reference_side,series_identity,decision,choice}=stored;
    if(typeof opponent!=="string"||!opponent.length||opponent.length>128||
       !Number.isSafeInteger(seed)||seed<0||![0,1].includes(reference_side)||
       !/^[a-f0-9]{64}$/.test(series_identity)||!Number.isSafeInteger(decision)||decision<1||decision>512||
       typeof choice!=="string"||choice.length>256)return null;
    const action=JSON.parse(choice);
    if(!Array.isArray(action)||action.length!==3||!Number.isSafeInteger(action[0])||action[0]<0||
       typeof action[1]!=="string"||!/^[a-z_]+$/.test(action[1])||
       !(action[2]===null||Number.isSafeInteger(action[2])||typeof action[2]==="string"))return null;
    if(series_identity===policies.series_identity&&!opponentById(opponent))return null;
    return {opponent,seed,reference_side,series_identity,decision,choice};
  }catch{return null}
}
window.addEventListener("pagehide",()=>{
  if(!match.id)return;
  if(history.state?.seriesVisit?.id===match.id)saveSeriesVisit();
  try{
    if(sessionStorage.getItem(liveMatchKey)!==match.id)return;
    const params=decisionParams();
    if(params)sessionStorage.setItem(recoveryKey,JSON.stringify({id:match.id,...params}));
    else sessionStorage.removeItem(recoveryKey);
  }catch{} // Browser storage is optional.
});
function showError(message,recovery=null){
  for(const id of ["error","presenter-error"]){
    $(id).hidden=!message;$(id).textContent=message||"";
    if(recovery){
      const link=document.createElement("a");link.href=decisionURL(recovery);
      link.textContent="Recreate decision "+recovery.decision;link.target="_blank";link.rel="noopener";
      $(id).append(" ",link);
    }
  }
}
function reportExpiry(params){
  showError(params?"This live match has expired. Open its original setup to play back to this action.":
    "This live match has expired. Start a fresh fight.",params);
}
function rememberMatch(id){
  if(history.state?.seriesVisit&&history.state.seriesVisit.id!==id){
    const {seriesVisit,...rest}=history.state;
    history.replaceState(rest,"");
  }
  try{
    if(!id||id!==sessionStorage.getItem(liveMatchKey))sessionStorage.removeItem(recoveryKey);
    if(id)sessionStorage.setItem(liveMatchKey,id);
    else sessionStorage.removeItem(liveMatchKey);
    if(id&&trailFighter!=="")sessionStorage.setItem(trailKey,trailFighter);
    else sessionStorage.removeItem(trailKey);
  }catch{
    // Storage can be disabled. The match still runs in this document.
  }
}
function matchToRestore(){
  // Opening a series link, even to the same URL in the same tab, is a new setup.
  if(performance.getEntriesByType("navigation")[0]?.type!=="reload"){
    rememberMatch(null);
    return null;
  }
  try{return sessionStorage.getItem(liveMatchKey)}catch{return null}
}
function connect(online){$("connection").className="connection "+(online?"online":"");$("connection").lastChild.textContent=online?"Connected":"Offline"}
async function apiResponse(path,body,signal=AbortSignal.timeout(15000)){
  const options=body===undefined?{}:{method:"POST",headers:{"Content-Type":"application/json"},body:typeof body==="string"?body:JSON.stringify(body)};
  const r=await fetch(path,{...options,cache:"no-store",mode:"same-origin",redirect:"error",signal});
  if(!r.ok){
    let msg;try{msg=(await r.json()).error}catch{}
    const error=new Error(msg||"Request failed ("+r.status+")");error.status=r.status;throw error;
  }
  return r;
}
async function api(path,body,signal){return (await apiResponse(path,body,signal)).json()}
function teamReadout(side, state){
  const team=state.fighters.filter(f=>f.team===side);
  const role=side===referenceSide()?"ref":"opp";
  const surviving=team.filter(f=>f.alive).map(f=>f.name??String(f.id));
  $(role+"-on-board").textContent=surviving.length+" on board"+(surviving.length?" · "+surviving.join(", "):"");
  const el=$(role+"-squad");
  el.replaceChildren();
  for(const fighter of team){
    const active=state.active===fighter.id;
    const status=!fighter.alive?"Out":fighter.seriously_injured?"Seriously injured":fighter.pinned?"Pinned":active&&state.aimed?"Aimed":active?"Active":fighter.ready?"Ready":"Spent";
    const badge=document.createElement("span");
    badge.className="fighter-status "+status.toLowerCase().replaceAll(" ","-");
    const name=document.createElement("b");
    name.textContent=fighter.name;
    const statusText=document.createElement("span");statusText.textContent=status;
    badge.append(name,statusText);
    if(fighter.toughness!==undefined){
      const stats=document.createElement("small");
      stats.textContent="W"+fighter.hp+"/"+fighter.max_hp+" · T"+fighter.toughness+(fighter.flesh_wounds?" · "+fighter.flesh_wounds+" FW":"");
      stats.title="Wounds "+fighter.hp+" of "+fighter.max_hp+" · Toughness "+fighter.toughness+" · "+fighter.flesh_wounds+" flesh wounds";
      badge.setAttribute("role","group");
      badge.setAttribute("aria-label",fighter.name+", "+status+", "+stats.title+(fighter.alive&&fighter.out_of_ammo?", empty rifle":""));
      badge.append(stats);
    }
    if(fighter.alive&&fighter.out_of_ammo){
      const indicator=document.createElement("span");
      indicator.className="empty-rifle";indicator.textContent="Empty rifle";badge.append(indicator);
    }
    el.append(badge);
  }
}
function updateBenchmark(){
  const o=opponentById($("opponent").value);if(!o)return;
  // Backend results are grouped by reference outcome. Display all figures from the opponent's perspective.
  const wins=o.losses,draws=o.draws,losses=o.wins,n=o.games;
  $("rate").textContent=n?Math.round(wins*100/n)+"%":"—";
  const study=policies.study;
  const provenance=$("learner-provenance");
  const local=o.checkpoint;
  const measuredStage=study?.kind==="training_stages"&&Number.isInteger(o.training_games);
  const guest=!local&&policies.lineup==="gym"&&Number.isInteger(study?.training_games_per_replica)&&!measuredStage;
  const scaled=policies.lineup==="scales"&&Number.isFinite(o.weight_scale)&&o.weight_parent;
  const updates=Number.isInteger(o.training_update)&&Number.isInteger(policies.reference.training_update);
  provenance.hidden=!local&&!guest&&!measuredStage&&!scaled&&!updates&&!o.weight_parents;
  provenance.title=local?"File SHA-256: "+local.file_sha256+" · Model SHA-256: "+local.model_sha256:"";
  if(measuredStage){
    provenance.textContent="Matches replica "+study.replica_seed+" after "+o.training_games.toLocaleString("en-US")+" training games."+
      (local?" "+local.file+" · "+local.key+" · model "+local.model_sha256.slice(0,12):"");
  }else if(local){
    provenance.textContent=local.file+" · "+local.key+" · model "+local.model_sha256.slice(0,12);
  }else if(guest){
    const stage=o.id==="initial"?"before training":"after "+study.training_games_per_replica.toLocaleString("en-US")+" training games";
    provenance.textContent="Gymnasium learner "+stage+". Both checkpoints use replica "+study.replica_seed+" and face the same Reference.";
  }else if(scaled){
    const effect=o.weight_scale===0?"Every legal action is equally likely.":
      o.weight_scale===1?"Uses the trained policy’s original probabilities.":
      "Spreads the probabilities more evenly while keeping the policy’s ranking.";
    provenance.textContent=o.weight_parent+"’s learned weights ×"+o.weight_scale+". "+effect;
  }else if(o.weight_parents){
    const [lower,upper]=o.weight_parents.map(policyName);
    provenance.textContent=o.label+" averages the weights of "+lower+" and "+upper+".";
  }else if(updates){
    provenance.textContent=o.label+" uses training update "+o.training_update+". Reference uses update "+
      policies.reference.training_update+" from the same run.";
  }
  const layoutLabel=study?.arena_family?study.arena_family+" layouts":"layouts";
  if(n&&Number.isInteger(study?.held_out_seeds)){
    $("sample").textContent="in "+n.toLocaleString("en-US")+" held-out games · "+study.arena_family+
      " · "+study.held_out_seeds.toLocaleString("en-US")+" seeds, both deployments";
  }else{
    $("sample").textContent=n?"in "+n+" held-out games"+(Number.isInteger(study?.held_out_layouts)?" on "+study.held_out_layouts+" "+layoutLabel:""):
      policies.reference.checkpoint?"Use Match series to measure this pairing":local?"No held-out evaluation supplied":"Awaiting evaluation";
  }
  for(const [key,val] of [["win",wins],["draw",draws],["loss",losses]])$(key+"-bar").style.width=(n?100*val/n:0)+"%";
  $("wins").textContent=(wins??"—")+" W";$("draws").textContent=(draws??"—")+" D";$("losses").textContent=(losses??"—")+" L";
  if(!current())$("opp-name").textContent=o.label;
}
function status(){
  const f=current(),state=f?.state;
  if(match.imported)return match.imported.complete?"Saved replay":"Partial replay";
  if(!match.id)return"Arena preview";
  if(momentSearch)return"Searching live";
  if(match.index<head())return"Review";
  if(state?.done)return"Final";
  return match.running?"Live":"Paused";
}
function nextOpponent(){
  if(!match.id||match.imported||match.index!==head()||!current()?.state.done)return null;
  const lineup=policies?.opponents||[],index=lineup.findIndex(p=>p.id===match.opponent);
  return index<0?null:lineup[(index+1)%lineup.length];
}
let reviewedRemovalFrame;
function roundLimitDraw(state){
  return state.done&&state.reason==="round_limit"&&state.winner===null&&
    Number.isInteger(state.round_limit)&&state.round===state.round_limit&&
    [0,1].every(team=>state.fighters.some(f=>f.team===team&&f.alive===true));
}
function earlierDrawRemoval(){
  for(let index=head()-1;index>0;index--){
    const {event,state}=match.frames[index];
    if(event?.removed==null)continue;
    const patient=["recover","choose_injury"].includes(event.kind)?event.fighter:
      ["shoot","blind_fire"].includes(event.kind)?event.target:null;
    if(patient==null||!same(patient,event.removed))continue;
    const before=match.frames[index-1].state.fighters,after=state.fighters;
    const lost=before.find(f=>same(f.id,event.removed)&&f.alive===true);
    if(!lost?.name||before.length!==after.length||new Set(before.map(f=>String(f.id))).size!==before.length||
        ![0,1].includes(lost.team)||
        before.filter(f=>f.team===lost.team&&f.alive===true).length!==2)continue;
    const consistent=before.every(f=>{
      const current=after.find(g=>same(g.id,f.id));
      return current&&current.team===f.team&&current.name===f.name&&typeof f.alive==="boolean"&&
        current.alive===(f===lost?false:f.alive);
    });
    if(consistent)return {index,name:lost.name};
  }
  return null;
}
function earlierResultRemoval(){
  const final=match.frames.at(-1)?.state;
  if(match.index!==head()||!final?.done)return null;
  if(roundLimitDraw(final))return earlierDrawRemoval();
  if(final.reason!=="elimination"||![0,1].includes(final.winner))return null;
  const losingTeam=1-final.winner;
  if(final.fighters.some(f=>f.team===losingTeam&&f.alive))return null;
  // Find the last frame where the losing team still had a fighter, then check the recorded removal.
  for(let index=head();index>0;index--){
    const survivors=match.frames[index-1].state.fighters.filter(f=>f.team===losingTeam&&f.alive);
    if(!survivors.length)continue;
    const removed=match.frames[index].event?.removed;
    if(index===head()||survivors.length!==1||removed==null||!same(survivors[0].id,removed))return null;
    return {index,name:survivors[0].name};
  }
  return null;
}
function watchingPredictionMatch(){
  return linkedDecision?.predict&&match.id&&match.id===linkedDecision.matchId&&
    String(match.seed)===linkedDecision.seed&&match.referenceSide===linkedDecision.side&&match.opponent===linkedDecision.opponent;
}
function atGuidedPrediction(){
  return watchingPredictionMatch()&&match.index===linkedDecision.number&&match.index===head();
}
let predictionMenu,livePredictionMenu,livePrediction;
function saveSeriesVisit(){
  // A live step can reach the server before its reply arrives in this tab.
  // A reviewed frame stays fixed; the live head follows the returned recording.
  const visit={id:match.id,index:match.index===head()?null:match.index,prediction:livePrediction,trail:trailFighter,
    actionsOpen:$("available-actions").open,seriesIdentity:policies.series_identity};
  history.replaceState({...history.state,seriesVisit:visit},"");
}
$("match-series").onclick=event=>{
  if(event.button!==0||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey||
      !match.id||match.imported||match.expired||starting||!current())return;
  stop();
  saveSeriesVisit();
  try{sessionStorage.setItem("underhive.series-departure",location.origin+location.pathname+location.search)}catch{}
};
function predictionLabel(action,state){
  const fighter=state.fighters.find(f=>same(f.id,action.fighter));
  return (fighter?.name??action.fighter)+" · "+describeAction(action,state);
}
function predictionOptions(menu,state,placeholder="Choose an action (optional)"){
  return [new Option(placeholder,""),...menu.map(action=>
    new Option(predictionLabel(action,state),actionKey(action)))];
}
function canPredictLive(menu){
  return match.id&&!match.imported&&!match.expired&&match.index===head()&&
    !current()?.state.done&&!match.running&&!starting&&!busy&&!momentSearch&&menu?.length>1&&
    !atGuidedPrediction();
}
$("live-prediction-action").onchange=e=>{
  const menu=legalAtCursor();
  if(!canPredictLive(menu))return;
  const action=menu.find(a=>actionKey(a)===e.target.value);
  livePrediction=action?{id:match.id,index:match.index,choice:actionKey(action)}:null;
  if(atSeriesPrediction())history.replaceState({...history.state,seriesPick:livePrediction?.choice??null},"");
};
function atSeriesPrediction(){
  return linkedDecision?.before&&match.id===linkedDecision.matchId&&match.index===linkedDecision.number&&match.index===head();
}
function updatePrediction(frame,menu){
  const preset=watchingPredictionMatch(),picker=$("prediction-picker"),select=$("prediction-action");
  picker.hidden=!(atGuidedPrediction()&&menu?.length&&!match.running&&!busy&&!starting&&!momentSearch);
  const saved=history.state?.spectatorPrediction;
  const selected=saved?.matchId===match.id?saved.choice:"";
  if(!picker.hidden){
    if(menu!==predictionMenu){
      select.replaceChildren(...predictionOptions(menu,frame.state));
      predictionMenu=menu;
    }
    select.value=selected||"";
  }
  if(livePrediction&&livePrediction.id!==match.id)livePrediction=null;
  const livePicker=$("live-prediction"),liveSelect=$("live-prediction-action");
  livePicker.hidden=!canPredictLive(menu);
  if(!livePicker.hidden){
    if(menu!==livePredictionMenu){
      liveSelect.replaceChildren(...predictionOptions(menu,frame.state,"Choose, then press Step (optional)"));
      livePredictionMenu=menu;
    }
    liveSelect.value=livePrediction?.index===match.index?livePrediction.choice:"";
  }
  const result=$("prediction-result");
  const prediction=preset&&match.index===linkedDecision.number+1&&selected&&frame.legal?.find(a=>actionKey(a)===selected);
  let message="";
  if(prediction){
    const before=match.frames[linkedDecision.number].state,fighter=before.fighters.find(f=>same(f.id,prediction.fighter));
    const action=describeAction(prediction,before);
    message="You predicted "+fighter.name+" would "+action[0].toLowerCase()+action.slice(1)+". "+
      (selected===actionKey(frame.event)?"That matched.":fighter.name+" chose differently.");
  }
  if(!message&&livePrediction?.index===match.index-1&&frame?.event&&livePrediction.id===match.id){
    const guessed=frame.legal?.find(a=>actionKey(a)===livePrediction.choice);
    if(guessed){
      const state=match.frames[match.index-1].state;
      message="You predicted "+predictionLabel(guessed,state)+". "+
        (livePrediction.choice===actionKey(frame.event)?"That matched.":"The policy chose "+predictionLabel(frame.event,state)+".");
    }
  }
  if(result.textContent!==message)result.textContent=message;
}
$("prediction-action").onchange=e=>{
  if($("prediction-picker").hidden||!atGuidedPrediction())return;
  history.replaceState({...history.state,spectatorPrediction:{matchId:match.id,choice:e.target.value}},"");
};
function controls(){
  const state=current()?.state, review=match.index<head(),mode=status();
  $("mode").className="board-readout "+(mode==="Live"?"live":"");
  $("mode").lastChild.textContent=mode;
  const previewOnly=!match.id&&!match.imported;
  const gymExample=openingStudy?.lineup==="gym"&&match.id&&!match.running&&match.index===openingStudy.sequence&&
    String(match.seed)===openingStudy.seed&&match.referenceSide===0;
  const predictionPicker=watchingPredictionMatch()&&!match.running&&!busy&&!starting&&!momentSearch&&
    setupSide()===match.referenceSide&&$("opponent").value===match.opponent&&$("seed-input").value===linkedDecision.seed;
  $("veteran-openings").hidden=(!previewOnly&&!gymExample&&!predictionPicker)||!$("veteran-openings").querySelector("a")||
    (!!openingStudy&&!!seriesBinding?.error);
  $("step").textContent=previewOnly?"Start & step":"Step";
  if(match.imported){
    $("pause").disabled=starting||head()===0;
    $("pause").textContent=match.running?"Pause":review?"Play replay":"Play again";
    $("step").disabled=starting||match.running||!review;
  }else{
    const finished=match.frames.at(-1)?.state.done;
    $("pause").disabled=!match.id||starting||(!review&&state?.done);
    if(finished)$("pause").textContent=review?"Return to result":"Match complete";
    else $("pause").textContent=review?"Return to live":match.running?"Pause":"Resume";
    $("step").disabled=(previewOnly&&!policies?.opponents.length)||busy||starting||match.running||(!review&&state?.done);
  }
  if(match.expired&&!review){
    $("pause").disabled=true;$("step").disabled=true;
  }
  if(momentSearch){
    $("pause").disabled=momentSearch.cancelled;
    $("pause").textContent="Pause search";
  }
  const next=nextOpponent(),nextFight=$("next-fight");
  if(reviewedRemovalFrame!==current())reviewedRemovalFrame=null;
  const removal=earlierResultRemoval(),reviewButton=$("review-elimination");
  reviewButton.hidden=!removal&&!reviewedRemovalFrame;
  reviewButton.toggleAttribute("data-return",!!reviewedRemovalFrame);
  reviewButton.disabled=starting||busy||!!momentSearch;
  if(!reviewButton.hidden)reviewButton.textContent=reviewedRemovalFrame?"Return to result":"Review "+removal.name+"’s removal · #"+removal.index;
  nextFight.hidden=!next;
  if(next){
    nextFight.textContent=(starting?"Starting fight vs ":"New live fight vs ")+next.label;
    nextFight.disabled=starting||busy||!!seriesBinding?.error;
  }
  $("replay-file").disabled=starting;
  seatSelect.disabled=starting;
  $("continue-live").hidden=!match.imported?.canContinue;
  $("continue-live").disabled=continuing||starting||!policies;
  $("continue-live").textContent=continuing?"Continuing…":"Continue live";
  $("fight").disabled=!policies?.opponents.length||starting||!!seriesBinding?.error;
  if(previewOnly&&seriesBinding?.error)$("step").disabled=true;
  $("fresh-setup").hidden=!seriesBinding?.error;
  const link=$("linked-decision");
  link.hidden=!linkedDecision||setupSide()!==linkedDecision.side||$("opponent").value!==linkedDecision.opponent||$("seed-input").value!==linkedDecision.seed||
    (watchingPredictionMatch()&&match.index>=linkedDecision.number&&match.index<=linkedDecision.number+1);
  if(!link.hidden){
    link.textContent=momentSearch?.linked?"Pause fast-forward":linkedDecision.before?
      "Pause before decision "+linkedDecision.before:"Play to decision "+linkedDecision.number;
    link.disabled=starting||(momentSearch?.linked?momentSearch.cancelled:busy);
  }
  $("reuse-seed").disabled=match.seed==null||starting;
  $("fight").querySelector("span").textContent=starting?"Starting…":match.imported?"New live fight":match.id?"New fight":"Fight";
  const frame=current();
  const decisionLink=$("decision-link");
  decisionLink.hidden=!match.id||!!match.imported||!frame?.event||state.arena!=="demo"||match.running||
    starting||busy||!!momentSearch||!!seriesBinding?.error;
  if(decisionLink.hidden)decisionLink.removeAttribute("href");
  else decisionLink.href=decisionURL(decisionParams());
  $("foot-status").textContent=match.imported
    ?mode+" · "+(match.running?"Playing":review?"Paused":"End of recording")
    :mode+(match.id?" · "+match.index+" decision"+(match.index===1?"":"s"):"");
  const available=$("available-actions"),following=match.frames[match.index+1],menu=legalAtCursor();
  updatePrediction(frame,menu);
  available.hidden=!frame||state.done||match.running||!!momentSearch||busy||starting||!menu?.length;
  if(available.hidden){
    available.open=false;if(board.possibleAction)board.locateAction();
  }
  else if(menu!==renderedActionMenu){
    // Native details can paint its contents before the toggle event is dispatched.
    renderAvailable(menu,state,following?.shots??frame?.nextShots);
    renderedActionMenu=menu;
  }
  $("timeline").hidden=!frame;
  $("present").hidden=!frame;
  const slider=$("decision-position");
  slider.max=Math.max(0,head());slider.value=match.index;slider.disabled=starting||!!momentSearch||head()<1;
  const position=match.index+" / "+Math.max(0,head());
  slider.setAttribute("aria-valuetext","Decision "+match.index+" of "+Math.max(0,head()));
  $("decision-number").textContent=position;
  $("decisions").hidden=!frame?.event;
  $("compare-policy").disabled=starting||busy;
  $("moments").hidden=!frame;
  $("moment-type").disabled=!!momentSearch||starting;
  $("moment-go").disabled=starting||(momentSearch?momentSearch.cancelled:busy);
  $("moment-go").textContent=momentSearch?"Cancel":"Find next";
}
function recordedActor(frame){
  const role=frame.event.team===referenceSide()?"reference":"opponent";
  return match.imported.policyProvenance?.[role];
}
function updateCompareControl(frame){
  const control=$("compare-policy");
  const archived=match.imported;
  const actor=archived&&frame?.event?recordedActor(frame):null;
  const compatible=archived?.source&&actor?.model_sha256&&match.rulesVersion===policies?.rules_version;
  const available=policies&&frame?.choices?.length&&(match.id||compatible);
  $("compare-controls").hidden=!available;
  if(!available)return;
  const acting=frame.event.team===referenceSide()?policies.reference.id:match.opponent;
  const key=archived?"archived:"+actor.type+":"+actor.model_sha256:"live:"+acting;
  if(control.dataset.acting!==key){
    const options=catalog().filter(p=>{
      if(!archived)return p.id!==acting;
      const other=policies.policy_provenance[p.id];
      return other.type!==actor.type||other.model_sha256!==actor.model_sha256;
    }).map(p=>new Option(archived?"Installed "+p.label:p.label,p.id));
    control.replaceChildren(new Option("Choose another policy",""),...options);
    control.dataset.acting=key;
  }
  control.value=frame.comparison?.policy||"";
  $("compare-message").textContent=frame.comparison?.message||"";
}
async function compareCurrent(){
  const frame=current(), id=match.id, archive=match.imported, sequence=match.index;
  if(!frame?.choices||(!id&&!archive?.source)||!sequence)return;
  stop();
  const policy=$("compare-policy").value;
  if(!policy){
    delete frame.comparison;
    renderChoices(frame);return;
  }
  const comparison={policy,message:"Loading "+policyName(policy)+" probabilities…"};
  frame.comparison=comparison;
  renderChoices(frame);
  try{
    const query=new URLSearchParams({policy});
    let data;
    if(archive){
      const installed=policies.policy_provenance[policy],actor=recordedActor(frame);
      query.set("model_sha256",installed.model_sha256);
      data=await api("/api/replays/decisions/"+sequence+"/compare?"+query,archive.source,AbortSignal.timeout(60000));
      if(data.side!==frame.event.team||data.recorded.model_sha256!==actor.model_sha256||
         data.installed.model_sha256!==installed.model_sha256)throw new Error("Policy or seat changed");
      comparison.message="Decision "+sequence+" · Recorded model "+actor.model_sha256.slice(0,12)+
        " · Installed model "+installed.model_sha256.slice(0,12);
    }else{
      data=await api("/api/matches/"+encodeURIComponent(id)+"/decisions/"+sequence+"/compare?"+query);
      comparison.message="Decision "+sequence+" · Both policies see the same pre-action state.";
    }
    if(data.sequence!==sequence||data.policy!==policy)throw new Error("Unexpected decision returned");
    comparison.choices=data.choices;comparison.sameDraw=data.same_draw;
  }catch(e){
    comparison.message="Comparison unavailable. "+e.message;
  }
  if(id===match.id&&archive===match.imported&&frame===current()&&frame.comparison===comparison)renderChoices(frame);
}
function sameDrawText(frame,actor,other,state){
  const {sameDraw:draw,choices}=frame.comparison;
  if(!draw)return "";
  if(draw.status==="unknown")return "The original draw is unavailable for this decision.";
  if(!draw.original_action||!draw.alternative_action||actionKey(draw.original_action)!==actionKey(frame.event)||
      !choices.some(c=>actionKey(c.action)===actionKey(draw.alternative_action)))return "";
  const label=a=>(state.fighters.find(f=>same(f.id,a.fighter))?.name??a.fighter)+" · "+describeAction(a,state);
  const selected=label(draw.original_action),alternative=label(draw.alternative_action);
  if(draw.status==="forced"&&draw.uniform===null&&choices.length===1&&actionKey(draw.original_action)===actionKey(draw.alternative_action)){
    return actor+" played "+selected+". "+other+" would also play "+alternative+", the only legal action. No random draw was needed.";
  }
  if(draw.status==="sampled"&&Number.isFinite(draw.uniform)&&draw.uniform>=0&&draw.uniform<1){
    const rounded=draw.uniform.toFixed(6);
    const display="≈"+rounded+(rounded==="1.000000"?", below 1":"");
    return actor+" played "+selected+". For this decision, "+other+" would play "+alternative+
      " using the same random draw ("+display+").";
  }
  return "";
}
function sampledInterval(legal,choices,chosen,uniform){
  if(!Array.isArray(choices)||choices.length!==legal.length)return null;
  const selected=actionKey(chosen);
  let total=0,interval;
  for(const [i,entry] of choices.entries()){
    const p=entry.probability,key=actionKey(legal[i]);
    if(!entry.action||actionKey(entry.action)!==key||!Number.isFinite(p)||p<0||p>1)return null;
    if(key===selected)interval={low:total,high:total+p,slot:i+1};
    total+=p;
  }
  if(!interval||Math.abs(total-1)>8*Number.EPSILON*legal.length)return null;
  // Leave one displayed unit on either side: rounded boundaries and the native
  // linear sampler's successive subtractions can differ near a cut point.
  if(!(uniform-interval.low>1e-6&&interval.high-uniform>1e-6))return null;
  return interval;
}
function drawExplanation(frame,headings,state){
  const {sameDraw:draw,choices}=frame.comparison,legal=frame.legal;
  if(draw?.status!=="sampled"||!Array.isArray(legal)||legal.length<2||
     new Set(legal.map(actionKey)).size!==legal.length)return null;
  const selected=[draw.original_action,draw.alternative_action];
  const ranges=[frame.choices,choices].map((items,i)=>sampledInterval(legal,items,selected[i],draw.uniform));
  if(ranges.some(r=>!r))return null;
  const panel=document.createElement("details");panel.className="draw-explanation";
  const summary=document.createElement("summary");summary.textContent="How the draw picked a move";
  const note=document.createElement("p");
  note.textContent="Add the action chances in legal order, starting at 0. Each highlighted range uses the unrounded probabilities. The white tick marks the shared draw (≈"+draw.uniform.toFixed(6)+"). The labels show the choices returned by the two samplers.";
  panel.append(summary,note);
  for(const [i,{low,high,slot}] of ranges.entries()){
    const label=document.createElement("p");
    label.textContent=headings[i+1]+" · "+predictionLabel(selected[i],state)+" · action "+slot+" of "+legal.length+
      " · ≈"+low.toFixed(6)+" to "+high.toFixed(6);
    const axis=document.createElement("div");axis.className="draw-axis";axis.setAttribute("aria-hidden","true");
    const band=document.createElement("div");band.className="draw-band";
    band.style.setProperty("--low",100*low+"%");band.style.setProperty("--high",100*Math.min(1,high)+"%");
    band.style.setProperty("--draw",100*draw.uniform+"%");
    axis.append("0",band,"1");panel.append(label,axis);
  }
  return panel;
}
function percentText(value){
  const percent=100*value;
  return percent>0&&percent<.1?"<0.1%":percent.toFixed(1)+"%";
}
function actionKey(action){
  return JSON.stringify([action.fighter,action.kind,action.target]);
}
const injuryName={
  flesh_wound:"Flesh wound",
  serious_injury:"Serious injury",
  out_of_action:"Out of action"
};
function describeInjuries(state,event){
  const container=$("injury-events");
  container.replaceChildren();
  const records=event?.injuries||[];
  container.hidden=!records.length&&!state.recovery;
  if(container.hidden)return;
  const name=id=>state.fighters.find(f=>same(f.id,id))?.name??id;
  for(const injury of records){
    const row=document.createElement("div");row.className="injury-row";
    const heading=document.createElement("strong");
    const helper=injury.helper==null?"":" · assisted by "+name(injury.helper);
    heading.textContent=name(injury.fighter)+(injury.source==="recovery"?" · Recovery":" · Injury")+helper;
    row.append(heading);
    for(const [i,value] of injury.rolls.entries()){
      const die=document.createElement("span");
      const chosen=i===injury.chosen;
      die.className="injury-die"+(chosen?" kept":"");
      die.textContent="D6 "+value+(injury.rolls.length>1?" · "+injuryFace(value):"")+(chosen&&injury.rolls.length>1?" ✓":"");
      die.setAttribute("aria-label","Die "+(i+1)+" rolled "+value+", "+injuryFace(value)+(chosen?" (applied)":""));
      row.append(die);
    }
    const outcome=document.createElement("span");
    outcome.className="injury-outcome";
    outcome.textContent=injury.result?injuryName[injury.result]:"Policy to choose a die";
    if(injury.toughness_before!==injury.toughness_after){
      outcome.textContent+=" · Toughness "+injury.toughness_before+" → "+injury.toughness_after;
    }
    if(injury.removed&&injury.result!=="out_of_action")outcome.textContent+=" · Out of action";
    row.append(outcome);container.append(row);
  }
  if(state.recovery&&!records.some(injury=>injury.chosen==null&&same(injury.fighter,state.recovery.fighter))){
    const prompt=document.createElement("p");
    prompt.textContent="End phase · "+name(state.recovery.fighter)+(state.recovery.rolls?.length?" awaits the policy’s recovery die choice.":" is due for a recovery roll.");
    container.append(prompt);
  }
}
function edgeBetween(state,a,b){
  return state.edges.find(e=>(same(e.a,a)&&same(e.b,b))||(same(e.b,a)&&same(e.a,b)));
}
function describeAction(action,state){
  if(action.kind==="move"||action.kind==="crawl"){
    const from=state.fighters.find(f=>same(f.id,action.fighter))?.node;
    const target=state.nodes.find(n=>same(n.id,action.target))?.label??action.target;
    const edge=edgeBetween(state,from,action.target);
    return actionLabel(action,target,edge?.kind);
  }
  const target=state.fighters.find(f=>same(f.id,action.target))?.name??action.target;
  return actionLabel(action,target,null,state.recovery?.rolls?.[action.target]);
}
function assistanceReachCaption(frame,before){
  const event=frame?.event,after=frame?.state;
  if(event?.kind!=="move"||!before||![3,4,5].includes(before.rules_version)||
      before.rules_version!==after.rules_version||after.done||before.turn!==event.team||
      before.phase!=="Action"||!Array.isArray(before.nodes)||!Array.isArray(before.edges))return "";
  const old=before.fighters.find(f=>f.id===event.fighter),mover=after.fighters.find(f=>f.id===event.fighter);
  const standing=f=>f?.alive===true&&f.pinned===false&&f.seriously_injured===false&&f.team===event.team;
  if(!standing(old)||!standing(mover)||!mover.name||old.node!==event.from||mover.node!==event.to||
      event.target!==event.to||!edgeBetween(before,event.from,event.to))return "";
  const ally=before.fighters.find(f=>f.team===event.team&&f.id!==event.fighter&&f.alive===true&&f.seriously_injured===true);
  if(!ally?.name||!after.fighters.some(f=>f.id===ally.id&&f.team===ally.team&&f.node===ally.node&&
      f.alive===true&&f.seriously_injured===true))return "";
  // The v3–v5 recovery rule uses connected stations at the same elevation.
  const height=id=>before.nodes.find(n=>n.id===id)?.z;
  const from=height(event.from),to=height(event.to),patient=height(ally.node);
  if(![from,to,patient].every(Number.isFinite)||to!==patient||!edgeBetween(before,event.to,ally.node)||
      (from===patient&&edgeBetween(before,event.from,ally.node)))return "";
  return mover.name+" is now in range to help "+ally.name+" at recovery.";
}
const shotPercent=new Intl.NumberFormat("en",{style:"percent",maximumFractionDigits:1});
function shotHitChance(shots,action){
  if(!Array.isArray(shots))return "";
  const matches=shots.filter(shot=>shot&&actionKey(shot)===actionKey(action));
  if(matches.length!==1)return "";
  const shot=matches[0],chance=shot.hit_probability;
  if(action.hit_target!==undefined&&shot.hit_target!==action.hit_target)return "";
  return Number.isFinite(chance)&&chance>=0&&chance<=1?shotPercent.format(chance):"";
}
const locatable=a=>["move","crawl","shoot","blind_fire"].includes(a.kind);
function postureCue(fighter,actions,state){
  if(state.phase==="End"&&same(state.recovery?.fighter,fighter.id))return "End phase · Recovery";
  if(state.phase!=="Action"||!(fighter.seriously_injured||fighter.pinned))return "";
  const kinds=new Set(actions.map(a=>a.kind));
  if(fighter.seriously_injured){
    if(kinds.size===2&&kinds.has("hold")&&kinds.has("crawl"))return "Seriously injured. May hold or crawl. Crawl uses both actions.";
    return "Seriously injured.";
  }
  const costs=["Pinned."];
  if(kinds.has("stand_up"))costs.push("Stand up uses one action.");
  if(kinds.has("crawl")&&kinds.has("blind_fire"))costs.push("Crawl and blind fire each use both actions.");
  else if(kinds.has("crawl"))costs.push("Crawl uses both actions.");
  else if(kinds.has("blind_fire"))costs.push("Blind fire uses both actions.");
  return costs.join(" ");
}
function renderAvailable(menu,state,shots){
  const groups=[];
  if(menu.some(locatable)){
    const hint=document.createElement("p");hint.textContent="Select a move or shot to locate it on the board.";groups.push(hint);
  }
  for(const fighter of state.fighters){
    const actions=menu.filter(a=>same(a.fighter,fighter.id));
    if(!actions.length)continue;
    const section=document.createElement("section"),title=document.createElement("h3"),options=document.createElement("ul");
    title.textContent=fighter.name;
    for(const action of actions){
      const option=document.createElement("li"),label=describeAction(action,state);
      if(locatable(action)){
        const chance=shotHitChance(shots,action),odds=chance?chance+" to hit":"";
        const locate=document.createElement("button");locate.type="button";
        const name=document.createElement("span");name.textContent=label;locate.append(name);
        if(odds)locate.append(" · "+odds);
        locate.setAttribute("aria-label","Locate on board: "+locate.textContent);
        locate.onclick=()=>{
          $("available-actions").open=false;
          $("available-actions").querySelector("summary").focus({preventScroll:true});
          board.locateAction(action,odds);
          if(!document.body.classList.contains("presenting"))$("board").scrollIntoView({block:"nearest",behavior:"instant"});
        };
        option.append(locate);
      }else option.textContent=label;
      options.append(option);
    }
    section.append(title);
    const cue=postureCue(fighter,actions,state);
    if(cue){
      const note=document.createElement("p");note.textContent=cue;section.append(note);
    }
    section.append(options);groups.push(section);
  }
  $("action-groups").replaceChildren(...groups);
}
$("board").onclick=()=>{if(board.possibleAction)board.locateAction()};
$("available-actions").ontoggle=()=>{
  if($("available-actions").open&&board.possibleAction)board.locateAction();
};
const scoreFeatures={
  bias:"Constant",hit_chance:"Chance to hit",height:"Elevation",closing:"Closing distance to nearest enemy",
  enemy_in_range:"Opponents in range and sight",incoming:"Incoming hit chance",crossfire:"Shared line of fire",
  actor_pinned:"Fighter pinned",target_pinned:"Target pinned",actor_serious:"Fighter seriously injured",
  target_serious:"Target seriously injured",wound_chance:"Chance to wound",choose_injury:"Choose a recovery die",
  recovery_survives:"Recovery keeps fighter on board",recovery_mobile:"Recovery restores mobility",
  ally_aid_position:"Position to assist an ally",aim_shot_opportunity:"Shot opportunity after aiming",
  move_shot_opportunity:"Shot opportunity after moving",reload_shot_opportunity:"Shot opportunity after reloading",
  actor_out_of_ammo:"Fighter has an empty rifle",target_out_of_ammo:"Target has an empty rifle"
};
function signedScore(value){
  if(value===0)return "0.000";
  const magnitude=Math.abs(value);
  return (value>0?"+":"−")+(magnitude<0.0005||magnitude>=1e6?magnitude.toExponential(2):magnitude.toFixed(3));
}
function displayBreakdown(data,pre,explicit){
  const area=$("score-output");area.replaceChildren();
  function paragraph(text){
    const row=document.createElement("p");row.textContent=text;area.append(row);
  }
  function describe(item){
    const f=pre.fighters.find(f=>same(f.id,item.action.fighter));
    const chance=item.probability==null?"":" · "+percentText(item.probability)+" chance";
    return (f?.name??item.action.fighter)+" · "+describeAction(item.action,pre)+chance;
  }
  paragraph("Selected — "+describe(data.chosen));
  if(data.alternative)paragraph((explicit?"Your alternative — ":"Most likely alternative — ")+describe(data.alternative));
  const unavailable={
    only_action:"This was the only legal action.",
    unknown_model:"This recording has no policy weights or selection probabilities for this decision.",
    nonlinear:"This neural network does not have additive per-feature score contributions.",
    numeric_limit:"Numerical precision prevents a reliable per-feature score breakdown for this decision."
  };
  if(data.status!=="ok"){
    if(data.status==="numeric_limit"&&data.identical_inputs===true){
      const p=data.chosen.probability,q=data.alternative?.probability;
      const rounded=[p,q].every(v=>Number.isFinite(v)&&v>=0&&v<=1)&&percentText(p)===percentText(q);
      paragraph("The two actions have identical input features."+
        (rounded?" Both recorded probabilities display as "+percentText(p)+".":""));
    }
    paragraph(unavailable[data.status]??"Score breakdown unavailable for this decision.");return;
  }
  if(!data.terms.length){
    paragraph("The two actions have identical input features, so this policy gives them equal chances.");
    return;
  }
  const direction=value=>value>0?"Higher for selected":value<0?"Higher for alternative":"Equal";
  const neural=data.method==="integrated_gradients";
  if(neural){
    paragraph("Neural log-score difference (selected minus alternative) "+signedScore(data.gap)+" · "+direction(data.gap));
    paragraph("We use integrated gradients to split the log-score difference among the inputs. We follow a straight line from the alternative inputs to the selected inputs, including fractional values between them. Positive contributions favour the selected action. The policy samples at random using the displayed chances.");
  }else paragraph("Net weighted score difference (selected minus alternative) "+signedScore(data.gap)+" · "+direction(data.gap));
  const table=document.createElement("table");table.className="score-terms";
  table.createCaption().textContent=neural?"Input values and contributions to the neural log-score difference":"Weighted contributions to the score difference";
  const header=table.createTHead().insertRow();
  for(const label of neural?["Feature","Selected input","Alternative input","Contribution"]:["Feature","Contribution","Direction"]){
    const cell=document.createElement("th");cell.scope="col";cell.textContent=label;header.append(cell);
  }
  const body=table.createTBody();
  for(const term of data.terms){
    const row=body.insertRow(),feature=term.feature;
    row.insertCell().textContent=scoreFeatures[feature]??(feature[0].toUpperCase()+feature.slice(1).replaceAll("_"," "));
    if(neural){
      row.insertCell().textContent=term.chosen_value;
      row.insertCell().textContent=term.alternative_value;
    }
    row.insertCell().textContent=signedScore(term.contribution);
    if(!neural)row.insertCell().textContent=direction(term.contribution);
  }
  if(neural){
    const region=document.createElement("div");region.className="neural-terms";region.tabIndex=0;
    region.setAttribute("role","region");region.setAttribute("aria-label","Neural score contributions");
    region.append(table);area.append(region);
  }else area.append(table);
}
function closeBreakdown(){
  breakdownRequest?.abort();breakdownRequest=null;
  $("score-toggle").setAttribute("aria-expanded","false");
  $("score-details").hidden=true;$("score-output").replaceChildren();
  $("score-pair").hidden=true;$("score-alternative").replaceChildren();
}
function showScoreAlternatives(frame,pre,data){
  const picker=$("score-alternative");
  if(picker.options.length||!data.alternative||!Array.isArray(frame.legal)||frame.legal.length<3)return;
  const selected=actionKey(data.chosen.action),likely=actionKey(data.alternative.action);
  const label=action=>(pre.fighters.find(f=>same(f.id,action.fighter))?.name??action.fighter)+" · "+describeAction(action,pre);
  picker.add(new Option("Most likely · "+label(data.alternative.action),""));
  frame.legal.forEach((action,slot)=>{
    const key=actionKey(action);
    if(key!==selected&&key!==likely)picker.add(new Option(label(action),String(slot)));
  });
  $("score-pair").hidden=picker.options.length<2;
}
async function loadBreakdown(){
  const frame=current(),sequence=match.index;
  if(!$("decisions").open||$("score-details").hidden||!frame?.event||breakdownRequest)return;
  stop();
  const pre=match.frames[sequence-1].state;
  const slot=$("score-alternative").value;
  if(slot===""&&frame.scoreBreakdown){
    showScoreAlternatives(frame,pre,frame.scoreBreakdown);displayBreakdown(frame.scoreBreakdown,pre,false);return;
  }
  const controller=breakdownRequest=new AbortController();
  $("score-output").textContent="Loading scores…";
  try{
    const archived=match.imported;
    const source=archived?"/api/replays":"/api/matches/"+encodeURIComponent(match.id);
    const suffix=slot===""?"":"?alternative_slot="+encodeURIComponent(slot);
    const data=await api(source+"/decisions/"+sequence+"/breakdown"+suffix,archived?.source,
      AbortSignal.any([controller.signal,AbortSignal.timeout(60000)]));
    if(controller!==breakdownRequest||current()!==frame||$("score-details").hidden)return;
    if(data.sequence!==sequence||data.side!==frame.event.team||actionKey(data.chosen.action)!==actionKey(frame.event))
      throw new Error("Unexpected recorded decision");
    if(slot!==""&&(!data.alternative||actionKey(data.alternative.action)!==actionKey(frame.legal[Number(slot)])))
      throw new Error("Unexpected comparison action");
    if(slot===""){frame.scoreBreakdown=data;showScoreAlternatives(frame,pre,data)}
    displayBreakdown(data,pre,slot!=="");
  }catch(e){
    if(controller!==breakdownRequest||current()!==frame||$("score-details").hidden)return;
    const area=$("score-output");area.textContent="Could not load scores. "+e.message+" ";
    const retry=document.createElement("button");retry.type="button";retry.className="secondary";
    retry.textContent="Retry score breakdown";retry.onclick=loadBreakdown;area.append(retry);
  }finally{if(breakdownRequest===controller)breakdownRequest=null}
}
$("score-alternative").onchange=()=>{
  breakdownRequest?.abort();breakdownRequest=null;loadBreakdown();
};
$("score-toggle").onclick=()=>{
  if(!$("score-details").hidden){closeBreakdown();return}
  $("score-details").hidden=false;$("score-toggle").setAttribute("aria-expanded","true");loadBreakdown();
};
$("decisions").ontoggle=()=>{if(!$("decisions").open)closeBreakdown()};
function renderChoices(frame){
  if(frame!==breakdownFrame){closeBreakdown();breakdownFrame=frame}
  const el=$("choice-content");el.replaceChildren();
  const observation=$("observation");
  observation.hidden=(!match.id&&!match.imported?.source)||!frame?.event;
  if(observation.hidden)observation.removeAttribute("href");
  else if(match.imported)observation.href="#observation";
  else observation.href="/api/matches/"+encodeURIComponent(match.id)+"/decisions/"+match.index+"/observation";
  updateCompareControl(frame);
  if(!frame?.event)return;
  const {state,legal,event,choices}=frame;
  if(match.imported&&policies&&(!choices?.length||match.rulesVersion!==policies.rules_version)){
    const note=document.createElement("p");note.className="choice-note";
    note.textContent=choices?.length?"This recording uses rules v"+match.rulesVersion+
      ". Installed comparisons use rules v"+policies.rules_version+".":
      "This archive records legal actions without model identities or probabilities for comparison.";
    el.append(note);
  }
  const fighter=id=>state.fighters.find(f=>same(f.id,id))?.name??id;
  const pre=match.frames[match.index-1]?.state;
  const actor=pre?.fighters.find(f=>same(f.id,event.fighter));
  const describe=a=>describeAction(a,pre??state);
  if(actor?.pinned){
    const note=document.createElement("p");
    note.className="choice-note";
    note.textContent=actor.name+" began this decision pinned. Standing up costs one action."+
      (actor.out_of_ammo?"":" Blind fire requires two actions and a legal target.");
    el.append(note);
  }
  if(actor?.out_of_ammo&&pre.phase==="Action"&&!actor.seriously_injured){
    const note=document.createElement("p");note.className="choice-note";
    note.textContent=actor.name+" began this decision with an empty rifle. Reload costs one action and must succeed before the fighter can shoot again.";
    el.append(note);
  }
  if(actor?.seriously_injured&&pre.phase==="Action"){
    const note=document.createElement("p");note.className="choice-note";
    note.textContent=actor.name+" began this decision seriously injured. Crawling uses a full activation.";
    el.append(note);
  }
  for(const enemy of pre?.phase==="Action"?pre.fighters:[]){
    const inCover=pre.nodes.find(n=>same(n.id,enemy.node))?.cover;
    if(enemy.alive&&enemy.team!==event.team&&(enemy.pinned||enemy.seriously_injured)&&inCover){
      const note=document.createElement("p");
      note.className="choice-note";
      note.textContent=enemy.name+" was prone in cover and unavailable as a shooting target.";
      el.append(note);
    }
  }
  const ranked=choices?.length?[...choices].sort((a,b)=>b.probability-a.probability):(legal||[]).map(action=>({action}));
  const picked=choices?.find(item=>actionKey(item.action)===actionKey(event));
  if(picked){
    const summary=document.createElement("p");
    summary.className="decision-pick";
    const choice=fighter(picked.action.fighter)+" · "+describe(picked.action);
    const team=names()[event.team];
    const shot=event.kind==="shoot"||event.kind==="blind_fire";
    if(ranked.length===1&&(!shot||legal?.length===1&&actionKey(legal[0])===actionKey(event))){
      summary.textContent=team+" picked "+choice+". It was the only legal action.";
    }else{
      const chance=percentText(picked.probability);
      if(shot){
        summary.textContent=team+" picked "+choice+".";
        if(choices.length===legal?.length&&Number.isFinite(picked.probability)&&picked.probability>=0&&picked.probability<=1)
          summary.textContent+=" The policy’s chance of choosing this shot was "+chance+".";
      }else summary.textContent=team+" picked "+choice+". Its chance in this draw was "+chance+".";
    }
    if(ranked.length>1&&Number.isFinite(picked.probability)&&Number.isFinite(ranked[0].probability)&&
       percentText(picked.probability)!==percentText(ranked[0].probability)){
      summary.textContent+=(shot?" The highest action-selection probability was ":" The highest chance was ")+percentText(ranked[0].probability)+".";
    }
    if(shot){
      const hit=shotHitChance(frame.shots,event);
      if(hit)summary.textContent+=" Once fired, the shot’s chance to hit was "+hit+".";
    }
    el.prepend(summary);
  }
  const comparison=frame.comparison?.choices;
  if(comparison){
    const table=document.createElement("table");
    table.className="policy-table";
    const caption=table.createCaption();
    caption.textContent="Chance of choosing each legal action";
    const header=table.createTHead().insertRow();
    const actorLabel=names()[event.team], comparedLabel=policyName(frame.comparison.policy);
    const headings=match.imported?["Action","Recorded "+actorLabel,"Installed "+comparedLabel]
      :["Action",actorLabel,comparedLabel];
    const draw=frame.comparison.sameDraw;
    const text=sameDrawText(frame,headings[1],headings[2],pre);
    const otherPick=text&&(draw.status==="sampled"||draw.status==="forced")?actionKey(draw.alternative_action):null;
    if(text){
      const note=document.createElement("p");note.className="same-draw decision-pick";note.textContent=text;
      if(frame.comparison.sameDraw.status==="sampled")note.title="Exact random draw "+frame.comparison.sameDraw.uniform;
      el.append(note);
      const explanation=drawExplanation(frame,headings,pre);
      if(explanation)el.append(explanation);
    }
    for(const value of headings){
      const th=document.createElement("th");th.scope="col";th.textContent=value;header.append(th);
    }
    const rows=table.createTBody();
    const byAction=new Map(comparison.map(item=>[actionKey(item.action),item.probability]));
    for(const {action,probability} of ranked){
      const row=rows.insertRow();
      const label=row.insertCell();
      label.textContent=fighter(action.fighter)+" · "+describe(action);
      const key=actionKey(action),played=key===actionKey(event);
      if(played)row.className="selected-action";
      for(const [chance,tag] of [[probability,played?"Played":""],[byAction.get(key),key===otherPick?"Would play":""]]){
        const cell=row.insertCell();
        cell.textContent=chance===undefined?"—":percentText(chance);
        if(tag){
          const mark=document.createElement("em");mark.textContent=tag;cell.append(" ",mark);
        }
      }
    }
    el.append(table);
  }else{
    const title=document.createElement("p");
    title.className="choice-heading";
    title.textContent=choices?.length?names()[event.team]+" policy · chance of choosing each action":"Legal actions";
    el.append(title);
    const list=document.createElement("ol");list.className="choices-list";
    for(const {action,probability} of ranked){
      const selected=same(action.fighter,event.fighter)&&action.kind===event.kind&&action.target===event.target;
      const line=document.createElement("li");
      const label=document.createElement("span");
      label.textContent=fighter(action.fighter)+" · "+describe(action);
      line.append(label);
      if(selected){
        line.className="selected-action";
        const mark=document.createElement("em");mark.textContent="Chosen";line.append(mark);
      }
      if(typeof probability==="number"){
        const pct=document.createElement("strong");
        const percent=100*probability;
        pct.textContent=percentText(probability);
        line.append(pct);
        line.style.setProperty("--probability",percent+"%");
      }
      list.append(line);
    }
    el.append(list);
  }
  const dice=[shotRolls(event),ammoRolls(event,true)].filter(Boolean).join(" ");
  if(dice){
    const note=document.createElement("p");note.className="decision-dice";
    note.textContent=dice;el.append(note);
  }
}
function ammoRolls(event,includeOrdinaryFirepower=false){
  const ammo=event?.ammo;
  if(!ammo)return "";
  if(event.kind==="reload")return "Reload check "+ammo.check+" (needs "+ammo.target+"+).";
  if(ammo.check!=null)return "Firepower "+ammo.firepower+" (ammo symbol) · Ammo check "+ammo.check+" (needs "+ammo.target+"+).";
  return includeOrdinaryFirepower?"Firepower "+ammo.firepower+" (ammo check on 1).":"";
}
function recoveryDice(event,legal){
  if(!["recover","choose_injury"].includes(event?.kind))return "";
  const injury=event.injuries?.find(i=>i.source==="recovery"&&i.fighter===event.fighter);
  if(!Array.isArray(injury?.rolls)||!injury.rolls.every(n=>Number.isInteger(n)&&n>=1&&n<=6))return "";
  if(event.kind==="recover"&&event.target===null&&injury.helper===null&&injury.chosen===0&&injury.rolls.length===1){
    const only=legal?.length===1?legal[0]:null;
    const required=only?.kind==="recover"&&only.fighter===event.fighter&&only.target===null;
    return (required?"Required recovery roll · ":"Recovery die ")+injury.rolls[0]+".";
  }
  if(injury.helper==null||injury.rolls.length!==2)return "";
  const {rolls,chosen}=injury,faces=rolls.map(n=>injuryFace(n).toLowerCase());
  const die=i=>rolls[i]+" ("+faces[i]+")";
  if(event.kind==="recover"){
    if(chosen===null&&injury.result===null&&faces[0]!==faces[1])return "Recovery options "+die(0)+" or "+die(1)+".";
    if(chosen===0&&faces[0]===faces[1])return "Recovery dice "+rolls.join(" and ")+" both mean "+faces[0]+".";
  }
  if(event.kind==="choose_injury"&&(chosen===0||chosen===1))
    return "Kept "+die(chosen)+" over "+die(1-chosen)+".";
  return "";
}
function lastToughnessPoint(event,state){
  const injury=event?.injuries?.find(i=>i.result==="flesh_wound");
  const fighter=injury&&state.fighters.find(f=>f.id===injury.fighter);
  if(!fighter)return "";
  if(injury.removed===true&&injury.toughness_before===1&&injury.toughness_after===0)
    return fighter.name+" lost their last Toughness point (1 → 0).";
  if(injury.removed===false&&injury.toughness_before===2&&injury.toughness_after===1&&
      fighter.alive&&fighter.toughness===1&&state.fighters.every(f=>f.team!==fighter.team||f===fighter||f.alive===false)){
    return names()[fighter.team]+"’s last fighter, "+fighter.name+", has 1 Toughness. One more flesh wound takes "+fighter.name+" out.";
  }
  return "";
}
function shotRolls(event){
  if(!["shoot","blind_fire"].includes(event?.kind)||!event.rolls?.length)return "";
  const rolls=[...event.rolls],parts=[];
  if(event.improbable)parts.push("Improbable shot "+rolls.shift()+" (needs 6)");
  if(rolls.length)parts.push("Hit roll "+rolls.shift()+" (needs "+(event.improbable?4:event.hit_target)+"+)");
  if(rolls.length)parts.push("Wound roll "+rolls.shift()+" (needs "+(event.wound_target??4)+"+)");
  const injury=event.injuries?.find(i=>i.source==="shot"&&i.fighter===event.target);
  if(injury?.chosen===0&&injury.rolls?.length===1){
    const die=injury.rolls[0];
    if(Number.isInteger(die)&&die>=1&&die<=6)parts.push("Injury die "+die);
  }
  return parts.join(" · ")+".";
}
function refreshFeed(){
  const items=match.frames.slice(Math.max(1,match.index-24),match.index+1).reverse();
  $("count").textContent=match.index;$("empty").hidden=match.index>0;
  $("empty").textContent=match.imported?(head()?"Play or step through the saved decisions.":"This replay contains only the starting position."):"Start a match to see each policy’s moves.";
  const list=$("log");list.replaceChildren();
  for(const [i,f] of items.entries()){
    const ev=f.event;if(!ev)continue;
    const li=document.createElement("li"), info=document.createElement("button"), p=document.createElement("p");
    const index=match.index-i;
    li.className=ev.team===referenceSide()?"reference":"opponent";
    info.type="button";info.className="feed-review";
    info.disabled=!!momentSearch;
    info.textContent="R"+ev.round+" / "+names()[ev.team]+" · #"+index;
    info.title="Review this decision";info.setAttribute("aria-label","Review decision "+index);
    info.onclick=()=>{seek(index);$("decisions").open=true};
    p.textContent=ev.text;li.append(info,p);list.append(li);
  }
}
function movementTrail(state){
  const roster=match.frames[0]?.state;
  $("trail-picker").hidden=!roster;
  if(roster&&roster!==trailRoster){
    trailRoster=roster;
    const options=roster.fighters.map(f=>new Option(f.name,String(f.id)));
    $("trail-fighter").replaceChildren(new Option("Off",""),...options);
    if(!options.some(o=>o.value===trailFighter))trailFighter="";
    $("trail-fighter").value=trailFighter;
  }
  const fighter=roster&&state.fighters.find(f=>String(f.id)===trailFighter);
  const summary=$("trail-text");
  $("trail-summary").hidden=!fighter&&!state.done;
  if(!fighter){summary.textContent="";return null}
  const counts={walk:0,stairs:0,ladder:0},segments=new Map();
  let latest,sequence;
  for(let i=1;i<=match.index;i++){
    const e=match.frames[i].event;
    if(!same(e.fighter,fighter.id)||(e.kind!=="move"&&e.kind!=="crawl"))continue;
    counts[e.route]++;
    // Draw each physical edge once. The arrow follows the last traversal.
    const key=JSON.stringify([String(e.from),String(e.to)].sort());
    segments.set(key,e);
    latest=e;sequence=i;
  }
  const routeNames={walk:"flat",stairs:"stairs",ladder:"ladder"};
  const totals=Object.entries(counts).filter(([,n])=>n).map(([kind,n])=>routeNames[kind]+" "+n).join(" · ");
  const place=id=>state.nodes.find(n=>same(n.id,id))?.label??id;
  let who=fighter.name;
  if(!fighter.alive)who+=" out of action";
  else if(fighter.seriously_injured)who+=" seriously injured";
  else if(fighter.pinned)who+=" pinned";
  if(latest){
    const detail=document.createElement("span");detail.className="trail-totals";detail.textContent=totals+" | ";
    const last="Last "+(latest.kind==="crawl"?"crawl":"move")+" #"+sequence+" · "+place(latest.from)+" → "+place(latest.to)+" ("+routeNames[latest.route]+")";
    summary.replaceChildren(who+" · ",detail,last);
  }else{
    summary.textContent=who+(fighter.alive?" at "+place(fighter.node):"")+" · No moves yet.";
  }
  return {fighter,segments,latest};
}
function roundStakes(state){
  const present=[0,1].map(team=>state.fighters.some(f=>f.team===team&&f.alive));
  const atLimit=Number.isInteger(state.round_limit)&&state.round===state.round_limit;
  if(state.done){
    if(roundLimitDraw(state))
      return ["Round "+state.round+" ended","Both gangs still had at least one fighter on the board."];
    return null;
  }
  const empty=present.indexOf(false);
  if(empty>=0&&present.includes(true))
    return ["Round "+state.round,names()[empty]+" has no fighters on the board. The result is decided at round end."];
  if(atLimit)return ["Final round","A draw if both gangs have a fighter on the board at round end."];
  return null;
}
function render(animate=true){
  const frame=current(),s=frame?.state||preview;if(!s){controls();return}
  $("setup-heading").textContent=match.imported?"Next match setup":"Match setup";
  $("recorded-models").hidden=!match.imported;
  document.querySelector(".benchmark").hidden=!!match.imported;
  $("reference-checkpoint").hidden=!!match.imported||!policies?.reference.checkpoint;
  const ev=frame?.event;
  const trail=movementTrail(s);
  const result=$("result");
  board.set(s,ev,animate,referenceSide(),trail,names());
  $("deploy-note").hidden=referenceSide()===0;
  document.querySelector(".scoreboard").classList.toggle("swapped",referenceSide()===1);
  $("arena-name").textContent=arenaLabel(s.arena);
  const rules=s.rules_version??match.rulesVersion??policies?.rules_version??1;
  $("rules-version").textContent="Rules v"+rules;
  for(const option of $("moment-type").querySelectorAll("[data-ammo]")){
    option.hidden=rules<5;option.disabled=rules<5;
  }
  if($("moment-type").selectedOptions[0]?.disabled)$("moment-type").value="injury";
  $("ref-name").textContent=refName();$("opp-name").textContent=oppName();
  const playerKey=match.id&&!match.imported&&match.referenceKey;
  const player=$("player-checkpoint");
  player.hidden=!playerKey;
  player.textContent=playerKey?"Model · "+playerKey:"";
  player.title=playerKey||"";
  $("round").textContent=String(s.round).padStart(2,"0");
  $("round-limit").textContent=Number.isInteger(s.round_limit)&&s.round_limit>0?"of "+s.round_limit:"";
  teamReadout(0,s);teamReadout(1,s);
  const stakes=$("round-stakes"), message=roundStakes(s);
  stakes.hidden=!message;
  if(message){
    stakes.querySelector("strong").textContent=message[0];
    stakes.querySelector("span").textContent=message[1];
  }
  $("phase").textContent=s.recovery?"Recovery":"";
  $("seed").textContent=match.seed==null?"Seed —":"Seed "+match.seed;
  result.hidden=!s.done;
  if(s.done)result.textContent=s.winner==null?(s.reason==="round_limit"?"Draw · round limit":"Draw"):names()[s.winner]+" wins";
  $("caption-action").textContent=ev?.text??(frame?"Priority to "+names()[s.turn]+".":"Fighters at their starting positions.");
  const prompt=atGuidedPrediction()&&!match.running?(openingStudy.prompt??"Predict B1’s next action, then press Step."):"";
  const before=match.frames[match.index-1]?.state;
  $("caption-alternatives").textContent=prompt||holdAlternatives(frame)||aimCaption(frame,before)||assistanceReachCaption(frame,before);
  $("caption-dice").textContent=[shotRolls(ev),recoveryDice(ev,frame?.legal),lastToughnessPoint(ev,s),ammoRolls(ev)].filter(Boolean).join(" ");
  $("caption-byline").textContent=ev?"Decision "+match.index+" · "+names()[ev.team]:"Opening position";
  $("caption-byline").classList.toggle("opponent",ev?.team!==undefined&&ev.team!==referenceSide());
  const next=$("next-actor");
  next.textContent=nextActor(frame?.state,ev,match.frames[match.index-1]?.state);next.hidden=!next.textContent;
  next.classList.toggle("opponent",s.turn!==referenceSide());
  describeInjuries(s,ev);
  $("replay").hidden=!match.id;if(match.id)$("replay").href="/api/matches/"+encodeURIComponent(match.id)+"/replay";
  renderChoices(frame);refreshFeed();controls();
}
function stop(){match.running=false;clearTimeout(timer);controls()}
function seek(index){
  if(momentSearch||!current()||!Number.isInteger(index)||index<0||index>head())return;
  cancelObservation();
  cursorRevision++;
  $("moment-progress").textContent="";
  stop();match.index=index;render(false);
}
function schedule(delay=Math.round(1600/Number($("speed").value))){
  clearTimeout(timer);
  if(match.running&&!busy&&!starting)timer=setTimeout(()=>advance(),delay);
}
async function nextLiveFrame(id,after){
  const data=await api("/api/matches/"+encodeURIComponent(id)+"/step",{after});
  if(data.sequence!==after+1||!data.event)throw new Error("Unexpected live decision cursor");
  return {state:data.state,event:data.event,legal:data.legal,shots:data.shots,choices:data.choices,nextLegal:data.next_legal,nextShots:data.next_shots};
}
function isMoment(frame,type){
  const event=frame.event;
  if(!event)return false;
  if(type==="stairs"||type==="ladder"){
    return (event.kind==="move"||event.kind==="crawl")&&event.route===type;
  }
  if(type==="mobile-hold"){
    return event.kind==="hold"&&frame.legal?.some(action=>same(action.fighter,event.fighter)&&
      (action.kind==="move"||action.kind==="crawl"));
  }
  if(type==="shot")return event.kind==="shoot"||event.kind==="blind_fire";
  if(type==="injury")return event.injuries?.some(injury=>injury.source==="shot");
  if(type==="recovery")return event.kind==="choose_injury";
  if(type==="empty")return event.ammo?.firepower===1&&event.ammo.passed===false;
  if(type==="reload")return event.kind==="reload";
  return type==="removal"&&event.removed!=null;
}
function cancelMomentSearch(){
  if(!momentSearch)return;
  momentSearch.cancelled=true;
  $("moment-progress").textContent="Pausing at the current decision…";
  controls();
}
function resetMoments(){
  momentSearch=null;
  $("moment-progress").textContent="";
}
async function findMoment(linked=null){
  if(momentSearch){cancelMomentSearch();return}
  if(starting||busy||!current())return;
  stop();
  const type=$("moment-type").value;
  const eventLabel=linked?"Linked action":$("moment-type").selectedOptions[0].textContent;
  const progress=$("moment-progress");
  const wanted=(frame,index)=>linked?index===linked.number:isMoment(frame,type);
  function inspect(index){
    if(linked?.before){
      if(current().state.done){
        showError("This battle ended before decision "+linked.before+".");return;
      }
      linked.matchId=match.id;
      const choice=history.state?.seriesPick;
      if(choice&&current().nextLegal?.some(action=>actionKey(action)===choice))
        livePrediction={id:match.id,index,choice};
      $("decisions").open=false;
      progress.textContent="Paused before decision "+linked.before+". Choose a legal action, then press Step.";
      render(false);
      return;
    }
    const ev=match.frames[index].event;
    if(linked&&(linked.choice&&JSON.stringify([ev.fighter,ev.kind,ev.target])!==linked.choice||
      linked.event&&ev.text!==linked.event)){
      showError("This live action differs from the saved series. Run a new series to refresh the link.");
      linkedDecision=null;
      controls();
      return;
    }
    if(linked?.predict){
      linked.matchId=match.id;
      history.replaceState({...history.state,predictionMatchId:match.id},"");
    }
    if(linked)render(false);
    $("decisions").open=!linked?.predict;
    progress.textContent=eventLabel+" at decision "+index+".";
    if(linked&&!linked.predict)$("decisions").querySelector("summary").focus();
  }
  // The current frame has already happened. Review later cached decisions in order.
  const next=match.frames.findIndex((f,i)=>(linked||i>match.index)&&wanted(f,i));
  if(next>=0){
    seek(next);inspect(next);
    return;
  }
  if(match.imported||match.frames[head()].state.done){
    progress.textContent="No later matching event in this "+(match.imported?"recording.":"battle.");
    if(linked)showError("This battle ended before decision "+linked.number+".");
    return;
  }
  if(match.expired){reportExpiry(decisionParams());return}
  const task=momentSearch={cancelled:false,linked:!!linked};
  const epoch=generation;
  busy=true;match.index=head();
  showError(null);render(false);
  progress.textContent="Resolving live decisions after "+head()+"…";
  let lastUpdate=performance.now();
  try{
    while(!task.cancelled&&!current().state.done){
      const frame=await nextLiveFrame(match.id,head());
      if(epoch!==generation)return;
      match.frames.push(frame);match.index=head();
      if(wanted(frame,head())||frame.state.done||task.cancelled)break;
      if(performance.now()-lastUpdate>=300){
        render(false);progress.textContent="Searching live · decision "+head();
        lastUpdate=performance.now();
      }
      // Keep the presenter controls responsive and cap stepping at 20 requests/second.
      await new Promise(resolve=>setTimeout(resolve,50));
      if(epoch!==generation)return;
    }
    connect(true);
    if(task.cancelled)progress.textContent="Search paused at decision "+head()+".";
    else if(wanted(current(),head()))inspect(head());
    else{
      progress.textContent="Battle finished without a later matching event.";
      if(linked)showError("This battle ended before decision "+linked.number+".");
    }
  }catch(e){
    if(epoch===generation){
      connect(e.status===404);progress.textContent="Search paused at decision "+head()+".";
      if(linked&&e.status===404){
        linked.expiredMatch=match.id;
        showError("This live match expired. Select Play to decision to restart it with the same seed.");
      }else if(e.status===404){
        match.expired=true;reportExpiry(decisionParams());
      }else showError(e.message+(linked?". Use Play to decision to retry.":". Use Find next to resume the search."));
    }
  }finally{
    if(epoch===generation){momentSearch=null;busy=false;render(false)}
  }
}
async function advance(){
  if(starting||busy||!current())return;
  $("moment-progress").textContent="";
  if(match.index<head()){
    match.index++;
    if(match.imported&&match.index===head())stop();
    render();schedule();return;
  }
  if(!match.id){stop();return}
  if(current().state.done){stop();return}
  const epoch=generation, requestedCursor=cursorRevision;busy=true;controls();showError(null);
  try{
    const data=await nextLiveFrame(match.id,head());
    if(epoch!==generation)return;
    match.frames.push(data);
    // A spectator can review an older decision while a live request is in flight.
    if(match.index===head()-1&&requestedCursor===cursorRevision)match.index=head();
    if(data.state.done)stop();connect(true);render();
  }catch(e){
    if(epoch===generation){
      connect(e.status===404);stop();
      if(e.status===404){match.expired=true;reportExpiry(decisionParams())}
      else showError("Match paused. "+e.message+". Use Step or Resume to retry.");
    }
  }finally{
    if(epoch===generation){busy=false;controls();schedule()}
  }
}
async function start(autoplay=true,next=null){
  if(starting)return;
  if(seriesBinding?.error){showError(seriesBinding.error);return}
  const text=next?"":$("seed-input").value.trim();
  if(text&&!validSeed(text)){
    $("seed-input").setAttribute("aria-invalid","true");
    showError("Use a whole-number seed from 0 to 9007199254740991, or leave it blank.");
    $("seed-input").focus();return;
  }
  const epoch=++generation;
  resetMoments();
  cancelImport();
  replayMessage("");
  stop();busy=false;starting=true;controls();showError(null);
  const opponent=next?.id??$("opponent").value;
  try{
    const request={opponent,reference_side:next?match.referenceSide:setupSide(),
      series_identity:seriesBinding?.identity??policies.series_identity,
      policies:{reference:policies.policy_provenance.reference,[opponent]:policies.policy_provenance[opponent]}};
    if(text)request.seed=Number(text);
    const data=await api("/api/matches",request);if(epoch!==generation)return;
    Object.assign(match,{id:data.id,expired:false,imported:null,seed:data.seed,opponent:data.opponent??opponent,referenceSide:data.reference_side??0,
      referenceKey:policies.reference.checkpoint?.key,
      rulesVersion:data.state.rules_version??policies.rules_version,frames:[{state:data.state,nextLegal:data.next_legal,nextShots:data.next_shots}],index:0,running:autoplay&&!data.state.done});
    if(next){
      linkedDecision=null;seriesBinding=null;seatSelect.value=String(match.referenceSide);
      $("opponent").value=opponent;$("seed-input").value="";
      $("seed-help").textContent="Reuse a seed to compare policies from the same opening.";
      const url=new URL(location.href);
      for(const key of ["seed","decision","before","choice","event","series_identity","predict"])url.searchParams.delete(key);
      url.searchParams.set("opponent",opponent);url.searchParams.set("reference_side",seatSelect.value);
      history.replaceState(null,"",url);updateBenchmark();
    }
    rememberMatch(data.id);
    $("decisions").open=false;connect(true);render(false);
    return data.id;
  }catch(e){if(epoch===generation){
    if(e.status===409){
      seriesBinding={identity:policies.series_identity,error:seriesBinding?e.message:"The installed lineup changed after setup opened. Open a fresh match setup."};
      linkedDecision=null;
    }
    connect(e.status===409);showError("Could not start the match. "+(seriesBinding?.error??e.message));
  }}
  finally{if(epoch===generation){starting=false;controls();schedule(640)}}
}
function replayMessage(text,error=false){
  const message=$("replay-message");
  message.hidden=!text;message.textContent=text;
  message.classList.toggle("error",error);
}
function recordedModels(data){
  for(const role of ["reference","opponent"]){
    const info=data.policy_provenance?.[role],line=$("recorded-"+role);
    const seat=role==="reference"?data.reference_side:1-data.reference_side;
    const heading=(role==="reference"?"Reference":"Opponent")+" · "+(seat===1?"east":"west")+" · ";
    if(!info?.model_sha256){
      line.textContent=heading+"Checkpoint identity unavailable in this replay";
      line.removeAttribute("title");
    }else{
      const model=info.type==="linear"?"Linear policy":"Gym actor "+info.replica_seed+" / "+info.stage;
      line.textContent=heading+model+" · model "+info.model_sha256.slice(0,12);
      line.title="Model SHA-256: "+info.model_sha256+
        (info.checkpoint_sha256?" · Recorded file SHA-256: "+info.checkpoint_sha256:"");
    }
  }
}
function cancelImport(){
  importRequest++;
  importController?.abort();
  importController=null;
  continuing=false;
  cancelObservation();
  if(match.imported)match.imported.canContinue=false;
  controls();
}
function recordedFrames(data){
  // Only the map graph is omitted from per-decision snapshots.
  const {nodes,edges}=data.initial;
  const frames=[{state:data.initial},...data.decisions.map(record=>({
    state:{nodes,edges,...record.state},event:record.event,legal:record.legal,shots:record.shots,choices:record.choices
  }))];
  frames.at(-1).nextLegal=data.next_legal;frames.at(-1).nextShots=data.next_shots;
  return frames;
}
function showLiveRecord(data,referenceKey,visit=null){
  const frames=recordedFrames(data);
  cancelObservation();clearTimeout(timer);resetMoments();busy=false;
  Object.assign(match,{id:data.id,expired:false,imported:null,seed:data.seed,opponent:data.opponent,referenceSide:data.reference_side??0,
    rulesVersion:data.rules_version,referenceKey,frames,index:frames.length-1,running:false});
  if(visit&&visit.seriesIdentity===policies.series_identity&&visit.id===data.id){
    if(Number.isInteger(visit.index)&&visit.index>=0&&visit.index<frames.length)match.index=visit.index;
    trailFighter=visit.trail;
    const pick=visit.prediction;
    if(pick?.id===data.id&&Number.isInteger(pick.index)&&pick.index>=0&&pick.index<frames.length){
      const menu=frames[pick.index+1]?.legal??frames[pick.index].nextLegal;
      if(menu?.some(a=>actionKey(a)===pick.choice))livePrediction=pick;
    }
    $("available-actions").open=visit.actionsOpen===true;
  }
  if(opponentById(data.opponent))$("opponent").value=data.opponent;
  if(history.state?.nextReferenceSide==null)seatSelect.value=String(match.referenceSide);
  rememberMatch(data.id);updateBenchmark();render(false);
}
async function continueReplay(){
  const source=match.imported?.source;
  if(!match.imported?.canContinue||!source||continuing||starting||!policies)return;
  const request=importRequest;
  continuing=true;stop();replayMessage("");showError(null);
  importController=new AbortController();
  try{
    const signal=AbortSignal.any([importController.signal,AbortSignal.timeout(60000)]);
    const data=await api("/api/replays/continue",source,signal);
    let referenceKey;
    if(policies.reference.checkpoint){
      // The server may have restarted since the archive was opened. A replay
      // identifies model weights, but does not carry the local checkpoint key.
      try{
        const installed=(await api("/api/policies",undefined,signal)).reference.checkpoint;
        if(installed?.key===policies.reference.checkpoint.key&&
           installed.file_sha256===policies.reference.checkpoint.file_sha256&&
           installed.model_sha256===match.imported?.policyProvenance?.reference.model_sha256)
          referenceKey=installed.key;
      }catch{} // The live match is usable even if its optional label is unavailable.
    }
    if(request!==importRequest)return;
    const focused=document.activeElement===$("continue-live");
    showLiveRecord(data,referenceKey);connect(true);
    if(focused)$("step").focus({preventScroll:true});
  }catch(e){
    if(request===importRequest)replayMessage("Could not continue this replay. "+e.message,true);
  }finally{
    if(request===importRequest){importController=null;continuing=false;controls()}
  }
}
async function openReplay(file){
  if(!file||starting)return;
  cancelImport();
  if(file.size>8*1024*1024){
    replayMessage("Choose a replay file of 8 MiB or smaller.",true);
    return;
  }
  const request=importRequest;
  importController=new AbortController();
  const signal=AbortSignal.any([importController.signal,AbortSignal.timeout(60000)]);
  replayMessage("Verifying "+file.name+" on the local server…");
  try{
    const text=await file.text();
    if(request!==importRequest)return;
    const data=await api("/api/replays/inspect",text,signal);
    if(request!==importRequest)return;
    const frames=recordedFrames(data);
    // Swap displays only after verification succeeds. A late live step belongs
    // to the old match and must never become part of the imported timeline.
    generation++;busy=false;clearTimeout(timer);resetMoments();cancelObservation();
    recordedModels(data);
    Object.assign(match,{id:null,expired:false,imported:{complete:data.complete,policyProvenance:data.policy_provenance,
      source:text,canContinue:data.can_continue===true&&!data.complete},rulesVersion:data.rules_version,
      seed:data.seed,opponent:data.opponent,referenceSide:data.reference_side??0,frames,index:0,running:false});
    rememberMatch(null);
    $("decisions").open=false;
    showError(null);connect(true);replayMessage("");render(false);
  }catch(e){
    if(request===importRequest)replayMessage("Could not open replay. "+e.message,true);
  }finally{
    if(request===importRequest)importController=null;
  }
}
$("fight").onclick=()=>start();
$("review-elimination").onclick=()=>{
  if(starting||busy||momentSearch||!document.body.classList.contains("presenting"))return;
  if(reviewedRemovalFrame&&current()===reviewedRemovalFrame){
    seek(head());
  }else{
    const removal=earlierResultRemoval();
    if(!removal)return;
    seek(removal.index);
    reviewedRemovalFrame=current();
    controls();
  }
  $("review-elimination").focus({preventScroll:true});
};
$("next-fight").onclick=async()=>{
  const next=nextOpponent();
  if(!next||starting||busy||!document.body.classList.contains("presenting"))return;
  const id=await start(true,next);
  if(document.body.classList.contains("presenting")){
    if(id===match.id)$("pause").focus({preventScroll:true});
    else if(!id&&!$("next-fight").disabled)$("next-fight").focus({preventScroll:true});
  }
};
$("continue-live").onclick=continueReplay;
function cancelObservation(){
  observationRequest?.controller.abort();
  observationRequest=null;
  $("observation").removeAttribute("aria-busy");
}
$("observation").onclick=async event=>{
  const archive=match.imported;
  if(!archive)return; // Live matches use their direct download link.
  event.preventDefault();
  if(starting||!archive.source||!current()?.event||observationRequest?.frame===current())return;
  cancelObservation();
  const sequence=match.index, seed=match.seed, frame=current();
  const request={frame,controller:new AbortController()};
  observationRequest=request;
  $("observation").setAttribute("aria-busy","true");
  try{
    const signal=AbortSignal.any([request.controller.signal,AbortSignal.timeout(60000)]);
    const response=await apiResponse("/api/replays/decisions/"+sequence+"/observation",archive.source,signal);
    const blob=await response.blob();
    // Autoplay may have advanced. The download belongs to the decision clicked.
    if(request!==observationRequest||archive!==match.imported)return;
    const link=document.createElement("a");
    link.href=URL.createObjectURL(blob);link.download="decision-"+seed+"-"+sequence+".json";
    link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1000);
  }catch(error){
    if(request===observationRequest)replayMessage("Could not save observation. "+error.message,true);
  }finally{
    if(request===observationRequest)cancelObservation();
  }
};
$("pause").onclick=()=>{
  if(momentSearch){cancelMomentSearch();return}
  if(match.imported){
    if(match.running){stop();return}
    if(!head())return;
    if(match.index===head())seek(0);
    match.running=true;controls();schedule(0);return;
  }
  if(match.index<head()){match.index=head();match.running=!match.expired&&!current().state.done;render(false);schedule();return}
  if(match.running){stop();return}
  match.running=true;controls();schedule(0);
};
$("step").onclick=async event=>{
  cancelObservation();
  const button=event.currentTarget;
  const keepFocus=event.detail===0&&document.activeElement===button;
  if(!match.id&&!match.imported){
    const id=await start(false);
    if(id&&match.id===id)await advance();
  }else{
    await advance();
  }
  // Chromium blurs disabled buttons while the live decision is being fetched.
  if(keepFocus&&!button.disabled&&document.activeElement===document.body)button.focus({preventScroll:true});
};
let readingPosition=0;
function setPresenter(enabled){
  if(enabled)readingPosition=window.scrollY;
  document.body.classList.toggle("presenting",enabled);
  $("present").textContent=enabled?"Exit presenter view":"Presenter view";
  $("present").setAttribute("aria-pressed",String(enabled));
  window.scrollTo({top:enabled?0:readingPosition,behavior:"instant"});
  $("present").focus({preventScroll:true});
}
$("present").onclick=()=>setPresenter(!document.body.classList.contains("presenting"));
document.addEventListener("keydown",event=>{
  if(event.key==="Escape"&&board.possibleAction){
    board.locateAction();return;
  }
  if(event.key==="Escape"&&$("available-actions").open){
    $("available-actions").open=false;$("available-actions").querySelector("summary").focus({preventScroll:true});return;
  }
  if(event.key==="Escape"&&document.body.classList.contains("presenting")&&
      !event.defaultPrevented&&!event.target.closest("input,select,textarea,[contenteditable]")){
    setPresenter(false);
  }
});
$("trail-fighter").onchange=e=>{
  trailFighter=e.currentTarget.value;
  rememberMatch(match.id);
  render(false);
};
$("moment-go").onclick=()=>findMoment();
async function playLinkedDecision(){
  if(momentSearch?.linked){cancelMomentSearch();return}
  const link=linkedDecision;
  if(!link||busy||starting||$("linked-decision").hidden)return;
  stop();starting=true;controls();
  try{
    const installed=await api("/api/policies");
    if(installed.series_identity!==policies.series_identity){
      linkedDecision=null;
      seriesBinding.error="The installed checkpoints or rules changed. Refresh the arena and run a new series.";
      showError(seriesBinding.error);
      return;
    }
  }catch(e){
    connect(false);showError("Could not check the installed policies. "+e.message+". Select the linked decision to retry.");
    return;
  }finally{starting=false;controls()}
  if($("linked-decision").hidden)return;
  if(!match.id||match.expired||match.id===link.expiredMatch||match.opponent!==link.opponent||
    (link.before&&head()>link.number)||
    String(match.seed)!==link.seed||match.referenceSide!==link.side){
    const id=await start(false);
    if(!id||id!==match.id)return;
  }
  if($("linked-decision").hidden)return;
  showError(null);
  await findMoment(link);
  if(link.predict&&atGuidedPrediction())$("step").focus();
}
$("linked-decision").onclick=playLinkedDecision;
$("moment-type").onchange=()=>{$("moment-progress").textContent=""};
$("decision-position").oninput=e=>seek(Number(e.currentTarget.value));
$("replay-file").onchange=e=>{
  const [file]=e.currentTarget.files;
  e.currentTarget.value="";
  openReplay(file);
};
$("speed").onchange=()=>schedule();
$("opponent").onchange=()=>{
  if(momentSearch?.linked)cancelMomentSearch();
  updateBenchmark();if(!current())render(false);else controls();
};
seatSelect.onchange=()=>{
  if(momentSearch?.linked)cancelMomentSearch();
  // Restore this draft setup on reload without changing any shared decision URL.
  history.replaceState({...history.state,nextReferenceSide:setupSide()},"");
  if(current())controls();else render(false);
};
$("compare-policy").onfocus=()=>{if(match.running)stop()};
$("compare-policy").onchange=compareCurrent;
$("seed-input").oninput=()=>{
  if(momentSearch?.linked)cancelMomentSearch();
  $("seed-input").removeAttribute("aria-invalid");showError(null);controls();
};
$("reuse-seed").onclick=()=>{
  if(match.seed==null)return;
  $("seed-input").value=String(match.seed);
  $("seed-input").dispatchEvent(new Event("input"));
};
function addPairedOpenings(study){
  const details=$("veteran-openings"),nav=details.querySelector("nav");
  $("opponent").after(details);details.querySelector("summary").textContent=study.summary;
  details.querySelector("p").textContent=study.help;nav.setAttribute("aria-label",study.summary);
  for(const [opponent,label,kind,target,seed=study.seed] of study.examples){
    const link=document.createElement("a"),choice=JSON.stringify([study.fighter,kind,target]);
    link.textContent=label;
    const params=new URLSearchParams({opponent,seed,reference_side:"0",decision:study.sequence,
      choice,series_identity:study.identity});
    const predict=study.predict;
    if(predict)params.set("predict","1");
    link.href="/?"+params;
    link.onclick=async event=>{
      if(event.button!==0||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
      event.preventDefault();
      if(starting||busy||seriesBinding?.error)return;
      $("opponent").value=opponent;$("seed-input").value=seed;seatSelect.value="0";
      seriesBinding={identity:study.identity};
      const sample=linkedDecision={opponent,side:0,seed,number:study.sequence,choice,predict,expiredMatch:match.id};
      updateBenchmark();controls();await playLinkedDecision();
      if(linkedDecision===sample&&match.id&&match.opponent===opponent&&match.index===study.sequence&&
          JSON.stringify([current().event.fighter,current().event.kind,current().event.target])===choice){
        history.replaceState(predict?{predictionMatchId:match.id}:null,"",link.href);
      }
    };
    nav.append(link);
  }
}
async function initialize(){
  const visit=performance.getEntriesByType("navigation")[0]?.type==="back_forward"?history.state?.seriesVisit:null;
  const savedId=visit?.id??matchToRestore(), epoch=generation, initialImport=importRequest;
  try{
    [policies,preview]=await Promise.all([api("/api/policies"),api("/api/arena")]);
    if(policies.rules_version===5&&["tiers","midpoints"].includes(policies.lineup)&&!policies.reference.checkpoint){
      const nav=$("veteran-openings").querySelector("nav");
      for(const [label,seed] of [["Stairs",641000031],["Ladder",641000084],["Hold position",641000035]]){
        const link=document.createElement("a");
        link.textContent=label;
        link.href="/?"+new URLSearchParams({opponent:"veteran",reference_side:"0",seed,
          series_identity:policies.series_identity});
        nav.append(link);
      }
    }else{
      openingStudy=pairedOpenings.find(study=>study.lineup===policies.lineup&&study.identity===policies.series_identity&&
        (study.playerKey?study.playerKey===policies.reference.checkpoint?.key:!policies.reference.checkpoint));
      if(openingStudy)addPairedOpenings(openingStudy);
    }
    showReferenceCheckpoint($("reference-checkpoint"),policies.reference.checkpoint);
    $("opponent").replaceChildren(...opponentMenuOrder(policies).map(o=>{
      const option=document.createElement("option");option.value=o.id;option.textContent=o.label;return option;
    }));
    $("opponent").disabled=!policies.opponents.length;
    const preferred=policies.local_opponent??policies.named_opponents?.[0];
    if(preferred)$("opponent").value=preferred;
    const setup=new URLSearchParams(location.search);
    if(opponentById(setup.get("opponent")))$("opponent").value=setup.get("opponent");
    const seed=setup.get("seed");
    if(seed!==null&&validSeed(seed))$("seed-input").value=seed;
    const before=setup.has("before");
    if(setup.has("series_identity")||setup.has("decision")||before){
      seriesBinding={identity:setup.get("series_identity")};
      const jump=setup.has("decision"),number=Number(setup.get("decision")),choice=setup.get("choice"),event=setup.get("event");
      const beforeNumber=Number(setup.get("before"));
      const predictionKeys=["before","opponent","seed","reference_side","series_identity"];
      if(before&&(setup.size!==predictionKeys.length||predictionKeys.some(key=>setup.getAll(key).length!==1)||
          !/^[1-9]\d*$/.test(setup.get("before"))||!Number.isSafeInteger(beforeNumber)||beforeNumber>512||
          !/^[a-f0-9]{64}$/.test(seriesBinding.identity))||
        !validSeed(seed)||String(Number(seed))!==seed||!setup.get("opponent")||
        !["0","1"].includes(setup.get("reference_side"))||(jump&&(!/^[1-9]\d*$/.test(setup.get("decision"))||
          !Number.isSafeInteger(number)||number>512||(!choice&&!event)))){
        seriesBinding.error="Invalid game link. Reopen the original fixture or decision link.";
      }else if(seriesBinding.identity!==policies.series_identity){
        seriesBinding.error="The installed checkpoints or rules differ from this game. Start the viewer with the original lineup and checkpoint options, then reopen this link.";
      }else if(!opponentById(setup.get("opponent"))){
        seriesBinding.error="Invalid opponent for this lineup. Reopen the original fixture or decision link.";
      }else if(before){
        seatSelect.value=String(sharedSide);
        linkedDecision={before:beforeNumber,number:beforeNumber-1,opponent:setup.get("opponent"),side:sharedSide,seed};
        $("seed-help").textContent="This link recreates the seeded live position on each visit. Refresh keeps your prediction.";
      }else if(jump){
        const opponent=setup.get("opponent"),study=openingStudy;
        const predict=setup.get("predict")==="1"&&sharedSide===0&&study?.predict&&
          number===study.sequence&&study.examples.some(([id,,kind,target,exampleSeed=study.seed])=>
            id===opponent&&seed===exampleSeed&&choice===JSON.stringify([study.fighter,kind,target]));
        linkedDecision={number,opponent,side:sharedSide,seed,choice,event,predict,matchId:history.state?.predictionMatchId};
      }
      if(seriesBinding.error)showError(seriesBinding.error);
    }else if(setup.has("opponent")&&seed!==null){
      $("seed-help").textContent="This setup link uses the currently installed lineup. It contains no checkpoint identity.";
    }
    updateBenchmark();connect(true);render(false);
    if(generation===epoch&&importRequest===initialImport){
      if(before){
        if(linkedDecision?.before)await playLinkedDecision();
      }else if(savedId)await restoreLive(savedId,epoch,initialImport,visit);
    }
  }catch(e){connect(false);showError("Could not load the arena. "+e.message+". Refresh to retry.")}
}
async function restoreLive(id,epoch,initialImport,visit){
  const stillCurrent=()=>generation===epoch&&importRequest===initialImport;
  try{
    const data=await api("/api/matches/"+encodeURIComponent(id));
    if(!stillCurrent())return;
    if(data.id!==id)throw new Error("Unexpected live match returned");
    try{trailFighter=sessionStorage.getItem(trailKey)??""}catch{}
    showLiveRecord(data,policies.reference.checkpoint?.key,visit);
  }catch(e){
    if(!stillCurrent())return;
    if(e.status===404){
      const recovery=savedDecision(id);
      rememberMatch(null);
      if(recovery)reportExpiry(recovery);
      else replayMessage("This tab’s previous match has expired. Start a fresh fight.");
    }else{
      replayMessage("Could not restore the live match. Refresh to retry, or start a fresh fight.",true);
    }
  }
}
initialize();
