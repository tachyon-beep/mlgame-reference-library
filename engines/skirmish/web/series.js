import {actionLabel,showReferenceCheckpoint,opponentMenuOrder} from "./board.js";

const $=id=>document.getElementById(id);
const storageKey="underhive.match-series.v1";
let catalog, series, importing=false;

// Only the series entry reached from a live fight offers a trip back to it.
try{
  const departure=sessionStorage.getItem("underhive.series-departure");
  sessionStorage.removeItem("underhive.series-departure");
  if(departure&&document.referrer===departure)
    history.replaceState({...history.state,fromLiveArena:true},"");
}catch{}
$("live-arena").onclick=event=>{
  if(history.state?.fromLiveArena&&history.length>1&&event.button===0&&
      !event.ctrlKey&&!event.metaKey&&!event.shiftKey&&!event.altKey){
    event.preventDefault();history.back();
  }
};

const label=id=>catalog.opponents.find(policy=>policy.id===id)?.label||id;
const nextSeed=()=>series.first+series.fixtures.length;
const complete=()=>series.fixtures.length===series.total;

function freshSeed(){
  const [high,low]=crypto.getRandomValues(new Uint32Array(2));
  return high*65536+(low&65535);
}
function error(message){
  $("error").hidden=!message;
  $("error").textContent=message;
}
function controls(){
  const locked=!!series;
  for(const id of ["opponent-one","opponent-two","seed-count","first-seed"])$(id).disabled=locked||importing||!catalog;
  const pausing=series?.busy&&!series.running;
  $("run").textContent=!series?"Run series":pausing?"Finishing seed…":series.running?"Pause":complete()?"Complete":"Resume";
  $("open-results").disabled=!catalog||importing||!!series?.busy||!!series?.running;
  $("run").disabled=importing||!catalog||pausing||(locked&&complete());
  $("reset").hidden=importing||!series||series.running||series.busy;
  $("download-results").hidden=!series?.fixtures.length;
  if(importing){$("progress").textContent="Verifying saved games…";return}
  if(!series)return;
  const count=series.fixtures.length;
  const stage=complete()?"Complete":series.running?"Running":pausing?"Pausing":"Paused";
  $("progress").textContent=stage+" · "+count+" / "+series.total+" seeds finished · "+(count*4)+" games"+
    (complete()?"":" · "+(series.busy?"Resolving":"Next")+" seed "+nextSeed());
}
function recordFor(opponent){
  const played=series.fixtures.flatMap(f=>f.games).filter(g=>g.opponent===opponent);
  const wins=played.filter(g=>g.winner==="opponent").length;
  const draws=played.filter(g=>g.winner===null).length;
  return {games:played.length,wins,draws,losses:played.length-wins-draws};
}
function downloadResults(){
  if(!series?.fixtures.length)return;
  const standings={};
  for(const opponent of series.opponents){
    const {wins,draws,losses}=recordFor(opponent);
    standings[opponent]={wins,draws,losses};
  }
  const results={format:"underhive-series-v1",arena:"demo",rules_version:catalog.rules_version,
    lineup:catalog.lineup,series_identity:catalog.series_identity,first_seed:series.first,
    planned_seeds:series.total,completed_seeds:series.fixtures.length,
    completed_games:series.fixtures.reduce((n,f)=>n+f.games.length,0),opponents:series.opponents,
    policies:series.policies,standings,fixtures:series.fixtures};
  const file=new Blob([JSON.stringify(results,null,2)+"\n"],{type:"application/json"});
  const link=document.createElement("a");
  link.href=URL.createObjectURL(file);
  link.download="underhive-series-"+series.first+"-"+results.completed_seeds+"-of-"+series.total+".json";
  link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),1000);
}
$("download-results").onclick=downloadResults;
function summaries(){
  const nodes=series.opponents.map(opponent=>{
    const {games,wins,draws,losses}=recordFor(opponent);
    const panel=document.createElement("article");panel.className="panel summary-card";panel.dataset.opponent=opponent;
    const heading=document.createElement("div");heading.className="summary-head";
    const title=document.createElement("h3");title.textContent=label(opponent);
    const sample=document.createElement("span");sample.className="summary-total";sample.textContent=games+" games";
    heading.append(title,sample);
    const metrics=document.createElement("div");metrics.className="summary-metrics";
    const rate=document.createElement("strong");rate.className="series-rate";
    rate.textContent=games?Math.round(100*wins/games)+"%":"—";
    const description=document.createElement("small");description.textContent="win rate";rate.append(description);metrics.append(rate);
    const bar=document.createElement("div");bar.className="summary-bar";bar.setAttribute("aria-hidden","true");
    const record=document.createElement("div");record.className="summary-record";
    for(const [count,one,many] of [[wins,"win","wins"],[draws,"draw","draws"],[losses,"loss","losses"]]){
      const segment=document.createElement("i");segment.style.width=(games?100*count/games:0)+"%";bar.append(segment);
      const item=document.createElement("span");item.textContent=count+" "+(count===1?one:many);record.append(item);
    }
    panel.append(heading,metrics,bar,record);
    const completed=series.fixtures.length;
    if(completed){
      const winningSeeds=series.fixtures.filter(fixture=>
        fixture.games.some(game=>game.opponent===opponent&&game.winner==="opponent")).length;
      const openings=document.createElement("small");openings.className="summary-total";
      openings.textContent="Wins on "+winningSeeds+" of "+completed+" opening "+(completed===1?"seed":"seeds");
      panel.append(openings);
    }
    return panel;
  });
  $("summaries").replaceChildren(...nodes);
  pairedOutcomes();
}
function pairedOutcomes(){
  const section=$("paired-outcomes");
  section.hidden=!series.fixtures.length;
  if(section.hidden)return;
  const rank={reference:0,null:1,opponent:2};
  const groups=[[],[],[]];
  for(const fixture of series.fixtures){
    for(const seat of [0,1]){
      const first=rank[fixture.games[seat].winner],second=rank[fixture.games[seat+2].winner];
      const group=first>second?0:first===second?1:2;
      groups[group].push({seed:fixture.seed,seat});
    }
  }
  const labels=[label(series.opponents[0])+" did better","Same result",label(series.opponents[1])+" did better"];
  section.querySelectorAll("tbody tr").forEach((row,index)=>{
    const pairs=groups[index],example=pairs[0],link=row.querySelector("a");
    row.cells[0].textContent=labels[index];
    row.cells[1].textContent=String(pairs.length);
    link.hidden=!example;
    if(example){
      link.href="#pair-"+example.seed+"-"+example.seat;
      link.textContent="Seed "+example.seed+" · Ref "+(example.seat===0?"west":"east");
    }else{
      link.removeAttribute("href");
      link.textContent="";
    }
  });
}
function renderFixture(fixture){
  const row=document.createElement("li");row.className="fixture";
  const header=document.createElement("div");header.className="fixture-head";
  const title=document.createElement("strong");title.textContent="Seed "+fixture.seed;header.append(title);
  const games=document.createElement("div");games.className="fixture-games";
  for(const game of fixture.games){
    const opponent=label(game.opponent), side=game.reference_side===0?"west":"east";
    const result=game.winner==="opponent"?opponent+" wins":game.winner==="reference"?catalog.reference.label+" wins":"Draw";
    const link=document.createElement("a");link.className="game-result";link.target="_blank";link.rel="noopener";
    if(game.opponent===series.opponents[0])link.id="pair-"+fixture.seed+"-"+game.reference_side;
    link.href="/?"+new URLSearchParams({opponent:game.opponent,seed:fixture.seed,reference_side:game.reference_side,
      series_identity:fixture.series_identity});
    link.setAttribute("aria-label","Watch "+opponent+" against "+catalog.reference.label+" live, seed "+fixture.seed+
      ", "+catalog.reference.label+" starts "+side+". "+result+". Opens a new tab.");
    const seat=document.createElement("span");seat.className="game-deploy";seat.textContent=opponent+" · Ref "+side;
    const outcome=document.createElement("b");outcome.textContent=result;
    const arrow=document.createElement("span");arrow.textContent="↗";arrow.setAttribute("aria-hidden","true");outcome.append(arrow);
    const duration=document.createElement("small");duration.textContent=game.rounds+" rounds · "+game.decisions+" decisions";
    link.append(seat,outcome,duration);games.append(link);
  }
  row.append(header,games);
  if(fixture.first_differences){
    const details=document.createElement("details");
    const summary=document.createElement("summary");
    summary.textContent="First different decisions";
    details.append(summary);
    const note=document.createElement("p");
    note.textContent="Each pair shares a board position until its first different sampled action. Different samplers can choose different actions even with identical probabilities.";
    details.append(note);
    fixture.first_differences.forEach((difference,side)=>{
      const section=document.createElement("div");
      const heading=document.createElement("strong");
      heading.textContent="Reference "+(side===0?"west":"east")+" · "+(difference
        ?"Round "+difference.round+", decision "+difference.decision
        :"Both games chose the same actions throughout");
      section.append(heading);
      difference?.events.forEach((event,index)=>{
        const line=document.createElement("p");
        const action=difference.actions?.[index];
        const chosen=action? action.actor_name+" · "+actionLabel(action,action.target_name,action.route,action.roll):null;
        const opponent=fixture.games[2*index].opponent;
        line.textContent=label(opponent)+" — "+(chosen?chosen+". ":"")+event+" ";
        const link=document.createElement("a");
        const query=new URLSearchParams({opponent,seed:fixture.seed,reference_side:side,decision:difference.decision,
          series_identity:fixture.series_identity});
        if(action)query.set("choice",JSON.stringify([action.fighter,action.kind,action.target]));
        else query.set("event",event);
        link.href="/?"+query;link.target="_blank";link.rel="noopener";
        link.textContent="Inspect decision "+difference.decision;
        link.setAttribute("aria-label",link.textContent+" for "+label(opponent)+", Reference "+
          (side===0?"west":"east")+", seed "+fixture.seed+". Opens a new tab.");
        line.append(link);
        section.append(line);
      });
      details.append(section);
    });
    row.append(details);
    if(fixture.first_differences.some(Boolean)){
      const toggle=document.createElement("button"),predictions=document.createElement("div");
      toggle.type="button";toggle.textContent="Predict the first different decision";
      predictions.id="predictions-"+fixture.seed;predictions.hidden=true;
      toggle.setAttribute("aria-controls",predictions.id);toggle.setAttribute("aria-expanded","false");
      toggle.onclick=()=>{
        predictions.hidden=!predictions.hidden;toggle.setAttribute("aria-expanded",String(!predictions.hidden));
      };
      fixture.first_differences.forEach((difference,side)=>{
        if(!difference)return;
        for(const opponent of series.opponents){
          const line=document.createElement("p"),link=document.createElement("a");
          link.href="/?"+new URLSearchParams({opponent,seed:fixture.seed,reference_side:side,
            before:difference.decision,series_identity:fixture.series_identity});
          link.target="_blank";link.rel="noopener";
          link.textContent=label(opponent)+" · Reference "+(side===0?"west":"east")+" · Predict decision "+difference.decision;
          link.setAttribute("aria-label",link.textContent+", seed "+fixture.seed+". Opens a new tab.");
          line.append(link);predictions.append(line);
        }
      });
      row.append(toggle,predictions);
    }
  }
  $("fixtures").append(row);
}
async function request(path,body,timeout=30000){
  const options=body?{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)}:{};
  const response=await fetch(path,{...options,cache:"no-store",mode:"same-origin",redirect:"error",signal:AbortSignal.timeout(timeout)});
  const result=await response.json();
  if(!response.ok)throw new Error(result.error||"Request failed ("+response.status+")");
  return result;
}
function validSeriesAction(a){
  if(!a||!Number.isSafeInteger(a.fighter)||typeof a.actor_name!=="string"||!a.actor_name)return false;
  const namedTarget=typeof a.target_name==="string"&&a.target_name.length>0;
  switch(a.kind){
    case "move":case "crawl":return typeof a.target==="string"&&namedTarget&&typeof a.route==="string";
    case "recover":if(a.target===null)return true;
      return Number.isSafeInteger(a.target)&&namedTarget;
    case "shoot":case "blind_fire":return Number.isSafeInteger(a.target)&&namedTarget;
    case "choose_injury":return (a.target===0||a.target===1)&&Number.isInteger(a.roll)&&a.roll>=1&&a.roll<=6;
    case "aim":case "hold":case "stand_up":case "reload":return a.target===null;
    default:return false;
  }
}
function validateFixture(fixture,seed,opponents){
  if(fixture.series_identity!==catalog.series_identity)throw new Error("Installed checkpoints or rules changed during the series");
  if(fixture.rules_version!==catalog.rules_version)throw new Error("Rules version changed during the series");
  if(fixture.seed!==seed||!Array.isArray(fixture.games)||fixture.games.length!==4)throw new Error("Incomplete seed results");
  for(const [i,game] of fixture.games.entries()){
    if(game.opponent!==opponents[Math.floor(i/2)]||game.reference_side!==i%2||
       ![null,"reference","opponent"].includes(game.winner)||!Number.isSafeInteger(game.rounds)||game.rounds<1||
       !Number.isSafeInteger(game.decisions)||game.decisions<1||typeof game.reason!=="string"||!game.reason){
      throw new Error("Unexpected game in seed results");
    }
  }
  // Saved fixtures from earlier viewers have outcomes only.
  const differences=fixture.first_differences;
  if(differences!==undefined&&(!Array.isArray(differences)||differences.length!==2||
      !differences.every((d,side)=>d===null||(d&&Number.isSafeInteger(d.decision)&&d.decision>=1&&
        d.decision<=Math.min(fixture.games[side].decisions,fixture.games[side+2].decisions)&&
        Number.isSafeInteger(d.round)&&d.round>=1&&Array.isArray(d.events)&&d.events.length===2&&
        d.events.every(event=>typeof event==="string"&&event.length)&&
        (d.actions===undefined||(Array.isArray(d.actions)&&d.actions.length===2&&d.actions.every(validSeriesAction))))))){
    throw new Error("Invalid paired decision comparison");
  }
}
function clearSaved(){
  try{sessionStorage.removeItem(storageKey)}catch{/* The series can run without tab storage. */}
}
function saveSeries(){
  const {opponents,total,first,fixtures,policies}=series;
  try{
    sessionStorage.setItem(storageKey,JSON.stringify({
      lineup:catalog.lineup,series_identity:catalog.series_identity,rules_version:catalog.rules_version,
      opponents,total,first,fixtures,policies
    }));
  }catch{/* Keep the completed fixtures in memory when storage is unavailable. */}
}
function selectedPolicies(opponents){
  return Object.fromEntries(["reference",...opponents].map(id=>[id,catalog.policy_provenance[id]]));
}
function restoredPolicies(opponents,saved){
  const selected=selectedPolicies(opponents);
  for(const [id,current] of Object.entries(selected)){
    const identity={id,label:current.label,type:current.type,model_sha256:current.model_sha256,
      checkpoint_sha256:current.type==="linear"?null:current.checkpoint_sha256};
    if(current.type!=="linear")Object.assign(identity,{replica_seed:current.replica_seed,stage:current.stage});
    // Older tabs recorded descriptors' collective fingerprint, but no linear pack or filename.
    if(saved===undefined){selected[id]=identity;continue}
    const recorded=saved?.[id];
    if(!recorded||Object.entries(identity).some(([key,value])=>key!=="checkpoint_sha256"&&recorded[key]!==value)||
       (recorded.checkpoint_sha256!==current.checkpoint_sha256&&
        !(current.type==="linear"&&recorded.checkpoint_sha256===null))||
       (recorded.key!==undefined&&(recorded.key!==current.key||typeof recorded.file!=="string"||!recorded.checkpoint_sha256))||
       (recorded.key===undefined&&recorded.file!==undefined)){
      throw new Error("The recorded policy or its source checkpoint differs from the current lineup.");
    }
    selected[id]={...identity,checkpoint_sha256:recorded.checkpoint_sha256};
    if(recorded.key!==undefined)Object.assign(selected[id],{file:recorded.file,key:recorded.key});
  }
  return selected;
}
function validateSetup(opponents,total,first){
  if(!Array.isArray(opponents)||opponents.length!==2||!opponents.every(id=>catalog.opponents.some(p=>p.id===id))||
      opponents[0]===opponents[1])throw new Error("Choose two different installed opponents.");
  if(!Number.isInteger(total)||total<1||total>24)throw new Error("Choose 1 to 24 seeds.");
  if(!Number.isSafeInteger(first)||first<0||first>Number.MAX_SAFE_INTEGER-(total-1)){
    throw new Error("Use a nonnegative whole starting seed so every seed fits within 9007199254740991.");
  }
}
function displaySavedSeries(saved){
  const {lineup,series_identity,rules_version,opponents,total,first,fixtures,policies}=saved;
  if(series_identity!==catalog.series_identity||rules_version!==catalog.rules_version||
     (lineup!==undefined&&lineup!==catalog.lineup)){
    throw new Error("The installed checkpoints or rules have changed.");
  }
  validateSetup(opponents,total,first);
  if(!Array.isArray(fixtures)||fixtures.length>total)throw new Error("Invalid completed fixture count.");
  fixtures.forEach((fixture,i)=>validateFixture(fixture,first+i,opponents));
  series={opponents,total,first,fixtures,policies:restoredPolicies(opponents,policies),busy:false,running:false};
  $("opponent-one").value=opponents[0];$("opponent-two").value=opponents[1];
  $("first-seed").value=first;$("seed-count").value=total;
  $("fixtures").replaceChildren();
  fixtures.forEach(renderFixture);summaries();$("results").hidden=false;
}
function restoreSeries(){
  let saved;
  try{saved=sessionStorage.getItem(storageKey)}catch{return}
  if(saved===null)return;
  try{
    displaySavedSeries(JSON.parse(saved));
  }catch(e){
    clearSaved();
    error("Could not restore the saved series. "+(e instanceof SyntaxError?"Invalid saved data.":e.message));
  }
}
$("open-results").onchange=async event=>{
  const picker=event.currentTarget;
  const file=picker.files?.[0];
  picker.value="";
  if(!file||!catalog||importing||series?.busy||series?.running)return;
  importing=true;error("");controls();
  try{
    if(file.size>1024*1024)throw new Error("Choose a results file no larger than 1 MiB.");
    const saved=JSON.parse(await file.text());
    if(saved?.format!=="underhive-series-v1")throw new Error("Choose a Match series results file.");
    await request("/api/series/verify",saved,180000);
    displaySavedSeries({...saved,first:saved.first_seed,total:saved.planned_seeds});
    saveSeries();
  }catch(e){
    error("Could not open results. "+(e instanceof SyntaxError?"Invalid JSON.":e.message));
  }finally{
    importing=false;
    if(!series)$("progress").textContent="Ready to run.";
    controls();
  }
};
async function run(){
  const active=series;
  if(active.running||active.busy||complete())return;
  const worker=Symbol();
  active.worker=worker;
  active.running=true;error("");controls();
  while(active===series&&active.worker===worker&&active.running&&!complete()){
    const seed=nextSeed();
    active.busy=true;controls();
    try{
      const fixture=await request("/api/series/fixture",{opponents:active.opponents,seed,
        series_identity:catalog.series_identity,policies:active.policies});
      validateFixture(fixture,seed,active.opponents);
      active.fixtures.push(fixture);saveSeries();renderFixture(fixture);summaries();
    }catch(e){
      active.running=false;
      error("Seed "+seed+" could not finish. "+e.message+". Resume to retry this seed.");
    }finally{
      active.busy=false;
      if(complete())active.running=false;
      controls();
    }
    if(active.running)await new Promise(resolve=>setTimeout(resolve,180));
  }
}
function firstSeries(){
  const opponents=[$("opponent-one").value,$("opponent-two").value];
  const countText=$("seed-count").value.trim(),total=Number(countText);
  const firstText=$("first-seed").value.trim(),first=firstText?Number(firstText):freshSeed();
  if(!/^\d+$/.test(countText))return error("Choose 1 to 24 seeds.");
  if(firstText&&!/^\d+$/.test(firstText)){
    return error("Use a nonnegative whole starting seed so every seed fits within 9007199254740991.");
  }
  try{validateSetup(opponents,total,first)}catch(e){return error(e.message)}
  series={opponents,total,first,fixtures:[],policies:selectedPolicies(opponents),busy:false,running:false};
  saveSeries();
  $("results").hidden=false;summaries();run();
}
$("series-form").onsubmit=e=>{
  e.preventDefault();
  if(!catalog||importing)return;
  if(!series){firstSeries();return}
  if(series.running){series.running=false;controls();return}
  run();
};
$("reset").onclick=()=>{
  if(!series||series.running||series.busy)return;
  clearSaved();series=null;$("fixtures").replaceChildren();$("results").hidden=true;error("");
  $("progress").textContent="Ready to run.";controls();
};
function keepDistinct(changed,other){
  if(changed.value===other.value)other.value=catalog.opponents.find(p=>p.id!==changed.value).id;
}
$("opponent-one").onchange=()=>keepDistinct($("opponent-one"),$("opponent-two"));
$("opponent-two").onchange=()=>keepDistinct($("opponent-two"),$("opponent-one"));
async function initialize(){
  try{
    const data=await request("/api/policies");
    if(!data.reference||data.opponents.length<2)throw new Error("Two installed opponents are required.");
    if(typeof data.series_identity!=="string"||!data.series_identity||!Number.isInteger(data.rules_version)||
       typeof data.lineup!=="string"||![data.reference,...data.opponents].every(p=>data.policy_provenance?.[p.id]?.model_sha256)){
      throw new Error("The server could not identify the installed series checkpoints and rules.");
    }
    catalog=data;
    const named=catalog.named_opponents??[];
    showReferenceCheckpoint($("reference-checkpoint"),catalog.reference.checkpoint);
    if(catalog.rules_version)$("rules-version").textContent="Rules v"+catalog.rules_version;
    if(catalog.lineup==="gym"&&catalog.study&&!catalog.local_opponent&&!named.length){
      document.querySelector(".series-intro").textContent="Compare the same Gymnasium learner before and after "+
        catalog.study.training_games_per_replica.toLocaleString("en-US")+" training games. Each seed plays four games against Reference, with each checkpoint taking both sides of the arena.";
    }else if(catalog.lineup==="scales"&&!catalog.local_opponent&&!named.length){
      const parent=catalog.opponents[0].weight_parent;
      document.querySelector(".series-intro").textContent="Compare two weight settings of the same trained "+parent+
        " policy. Each seed plays four live games against "+catalog.reference.label+", with each setting taking both sides of the arena.";
    }
    for(const [index,id] of ["opponent-one","opponent-two"].entries()){
      $(id).replaceChildren(...opponentMenuOrder(data).map(p=>new Option(p.label,p.id)));
      $(id).value=named.length>=2?named[index]:data.opponents[index===0?0:data.opponents.length-1].id;
    }
    $("progress").textContent="Ready to run.";restoreSeries();controls();
  }catch(e){$("progress").textContent="";error(e.message)}
}
initialize();
