const $=id=>document.getElementById(id);
let catalog, series;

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
  for(const id of ["opponent-one","opponent-two","seed-count","first-seed"])$(id).disabled=locked||!catalog;
  const pausing=series?.busy&&!series.running;
  $("run").textContent=!series?"Run series":pausing?"Finishing seed…":series.running?"Pause":complete()?"Complete":"Resume";
  $("run").disabled=!catalog||pausing||(locked&&complete());
  $("reset").hidden=!series||series.running||series.busy;
  if(!series)return;
  const count=series.fixtures.length;
  const stage=complete()?"Complete":series.running?"Running":pausing?"Pausing":"Paused";
  $("progress").textContent=stage+" · "+count+" / "+series.total+" seeds finished · "+(count*4)+" games"+
    (complete()?"":" · "+(series.busy?"Resolving":"Next")+" seed "+nextSeed());
}
function summaries(){
  const nodes=series.opponents.map(opponent=>{
    const games=series.fixtures.flatMap(f=>f.games).filter(g=>g.opponent===opponent);
    const wins=games.filter(g=>g.winner==="opponent").length;
    const draws=games.filter(g=>g.winner===null).length;
    const losses=games.length-wins-draws;
    const panel=document.createElement("article");panel.className="panel summary-card";panel.dataset.opponent=opponent;
    const heading=document.createElement("div");heading.className="summary-head";
    const title=document.createElement("h3");title.textContent=label(opponent);
    const sample=document.createElement("span");sample.className="summary-total";sample.textContent=games.length+" games";
    heading.append(title,sample);
    const metrics=document.createElement("div");metrics.className="summary-metrics";
    const rate=document.createElement("strong");rate.className="series-rate";
    rate.textContent=games.length?Math.round(100*wins/games.length)+"%":"—";
    const description=document.createElement("small");description.textContent="win rate";rate.append(description);metrics.append(rate);
    const bar=document.createElement("div");bar.className="summary-bar";bar.setAttribute("aria-hidden","true");
    const record=document.createElement("div");record.className="summary-record";
    for(const [count,one,many] of [[wins,"win","wins"],[draws,"draw","draws"],[losses,"loss","losses"]]){
      const segment=document.createElement("i");segment.style.width=(games.length?100*count/games.length:0)+"%";bar.append(segment);
      const item=document.createElement("span");item.textContent=count+" "+(count===1?one:many);record.append(item);
    }
    panel.append(heading,metrics,bar,record);return panel;
  });
  $("summaries").replaceChildren(...nodes);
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
    link.href="/?"+new URLSearchParams({opponent:game.opponent,seed:fixture.seed,reference_side:game.reference_side});
    link.setAttribute("aria-label","Watch "+opponent+" against "+catalog.reference.label+" live, seed "+fixture.seed+
      ", "+catalog.reference.label+" starts "+side+". "+result+". Opens a new tab.");
    const seat=document.createElement("span");seat.className="game-deploy";seat.textContent=opponent+" · Ref "+side;
    const outcome=document.createElement("b");outcome.textContent=result;
    const arrow=document.createElement("span");arrow.textContent="↗";arrow.setAttribute("aria-hidden","true");outcome.append(arrow);
    const duration=document.createElement("small");duration.textContent=game.rounds+" rounds · "+game.decisions+" decisions";
    link.append(seat,outcome,duration);games.append(link);
  }
  row.append(header,games);$("fixtures").append(row);
}
async function request(path,body){
  const options=body?{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)}:{};
  const response=await fetch(path,{...options,cache:"no-store",mode:"same-origin",redirect:"error",signal:AbortSignal.timeout(30000)});
  const result=await response.json();
  if(!response.ok)throw new Error(result.error||"Request failed ("+response.status+")");
  return result;
}
function validateFixture(fixture,seed,opponents){
  if(fixture.rules_version!==catalog.rules_version)throw new Error("Rules version changed during the series");
  if(fixture.seed!==seed||!Array.isArray(fixture.games)||fixture.games.length!==4)throw new Error("Incomplete seed results");
  for(const [i,game] of fixture.games.entries()){
    if(game.opponent!==opponents[Math.floor(i/2)]||game.reference_side!==i%2||
       ![null,"reference","opponent"].includes(game.winner)||!Number.isInteger(game.rounds)||!Number.isInteger(game.decisions)){
      throw new Error("Unexpected game in seed results");
    }
  }
}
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
      const fixture=await request("/api/series/fixture",{opponents:active.opponents,seed});
      validateFixture(fixture,seed,active.opponents);
      active.fixtures.push(fixture);renderFixture(fixture);summaries();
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
  if(opponents[0]===opponents[1])return error("Choose two different opponents.");
  if(!/^\d+$/.test(countText)||total<1||total>24)return error("Choose 1 to 24 seeds.");
  if((firstText&&!/^\d+$/.test(firstText))||!Number.isSafeInteger(first)||first>Number.MAX_SAFE_INTEGER-(total-1)){
    return error("Use a nonnegative whole starting seed so every seed fits within 9007199254740991.");
  }
  series={opponents,total,first,fixtures:[],busy:false,running:false};
  $("results").hidden=false;summaries();run();
}
$("series-form").onsubmit=e=>{
  e.preventDefault();
  if(!catalog)return;
  if(!series){firstSeries();return}
  if(series.running){series.running=false;controls();return}
  run();
};
$("reset").onclick=()=>{
  if(!series||series.running||series.busy)return;
  series=null;$("fixtures").replaceChildren();$("results").hidden=true;error("");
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
    catalog=data;
    if(catalog.rules_version)$("rules-version").textContent="Rules v"+catalog.rules_version;
    if(catalog.lineup==="gym"&&catalog.study){
      document.querySelector(".series-intro").textContent="Compare the same Gymnasium learner before and after "+
        catalog.study.training_games_per_replica.toLocaleString("en-US")+" training games. Each seed plays four games against Reference, with each checkpoint taking both sides of the arena.";
    }
    for(const [index,id] of ["opponent-one","opponent-two"].entries()){
      $(id).replaceChildren(...data.opponents.map(p=>new Option(p.label,p.id)));
      $(id).value=data.opponents[index===0?0:data.opponents.length-1].id;
    }
    $("progress").textContent="Ready to run.";controls();
  }catch(e){$("progress").textContent="";error(e.message)}
}
initialize();
