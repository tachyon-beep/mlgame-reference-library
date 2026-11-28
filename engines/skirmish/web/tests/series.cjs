// node web/tests/series.cjs http://127.0.0.1:8000
const assert=require("node:assert/strict");
const {readFile}=require("node:fs/promises");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const base=process.argv[2];
if(!base)throw new Error("Pass the local demo URL.");
async function checkDownload(page,catalog,fixtures,planned,opponents,historical=false){
  const requests=[];
  const observe=request=>{if(/^https?:/.test(request.url()))requests.push(request.url())};
  page.on("request",observe);
  let download;
  try{
    [download]=await Promise.all([page.waitForEvent("download"),page.getByRole("button",{name:"Download results"}).click()]);
    const data=JSON.parse(await readFile(await download.path(),"utf8"));
    const first=fixtures[0].seed,played=fixtures.flatMap(f=>f.games);
    assert.equal(download.suggestedFilename(),`underhive-series-${first}-${fixtures.length}-of-${planned}.json`);
    const policies=Object.fromEntries(["reference",...opponents].map(id=>{
      const provenance={...catalog.policy_provenance[id]};
      if(historical){
        delete provenance.file;delete provenance.key;
        if(provenance.type==="linear")provenance.checkpoint_sha256=null;
      }
      return [id,provenance];
    }));
    assert.ok(Object.values(policies).every(p=>/^[0-9a-f]{64}$/.test(p.model_sha256)));
    const standings=Object.fromEntries(opponents.map(id=>{
      const mine=played.filter(g=>g.opponent===id);
      return [id,{wins:mine.filter(g=>g.winner==="opponent").length,draws:mine.filter(g=>g.winner===null).length,
        losses:mine.filter(g=>g.winner==="reference").length}];
    }));
    assert.deepEqual(data,{format:"underhive-series-v1",arena:"demo",rules_version:catalog.rules_version,
      lineup:catalog.lineup,series_identity:catalog.series_identity,first_seed:first,planned_seeds:planned,
      completed_seeds:fixtures.length,completed_games:played.length,opponents,policies,standings,fixtures});
    assert.deepEqual(requests,[],"Downloading completed games should need no network requests");
  }finally{page.off("request",observe)}
}
async function checkPairedOutcomes(page, fixtures){
  const expected=[[],[],[]];
  const rank={reference:0,null:1,opponent:2};
  for(const fixture of fixtures){
    for(const seat of [0,1]){
      const first=rank[fixture.games[seat].winner],second=rank[fixture.games[seat+2].winner];
      expected[first>second?0:first===second?1:2].push([fixture.seed,seat]);
    }
  }
  const rows=page.locator("#paired-outcomes tbody tr");
  assert.equal(await rows.count(),3);
  for(const [index,pairs] of expected.entries()){
    const row=rows.nth(index);
    assert.equal(await row.locator("td").first().innerText(),String(pairs.length));
    const link=row.locator("a");
    assert.equal(await link.isVisible(),pairs.length>0);
    if(pairs.length){
      const [seed,seat]=pairs[0];
      const anchor=await link.getAttribute("href");
      assert.equal(await page.locator(anchor).count(),1);
      const fixtureUrl=new URL(await page.locator(anchor).getAttribute("href"),base);
      assert.equal(fixtureUrl.searchParams.get("seed"),String(seed));
      assert.equal(fixtureUrl.searchParams.get("reference_side"),String(seat));
    }
  }
}
async function refreshFirstFixture(context){
  const page=await context.newPage();
  try{
    await page.goto(new URL("/series.html",base).href);
    await page.getByLabel("Number of seeds").fill("1");
    await page.getByLabel("Starting seed").fill("");
    await page.getByLabel("First opponent").selectOption("veteran");
    const opponents=[await page.getByLabel("First opponent").inputValue(),await page.getByLabel("Second opponent").inputValue()];
    // Compute the four games on the real server but hold their response until reload.
    let ready,release;
    const received=new Promise(resolve=>ready=resolve),gate=new Promise(resolve=>release=resolve);
    await page.route("**/api/series/fixture",async route=>{
      const result=await route.fetch();
      ready(await result.json());
      await gate;
      await route.abort();
    },{times:1});
    await page.getByRole("button",{name:"Run series"}).click();
    const fixture=await received;
    try{await page.reload()}finally{release()}
    await page.waitForSelector("#run:enabled");
    assert.equal(await page.locator("#run").textContent(),"Resume","Restore setup before the first fixture has returned");
    assert.equal(await page.getByLabel("Starting seed").inputValue(),String(fixture.seed));
    assert.equal(await page.locator(".fixture").count(),0);
    const retried=page.waitForResponse(r=>r.url().endsWith("/api/series/fixture"));
    await page.getByRole("button",{name:"Resume"}).click();
    const response=await retried;
    const request=response.request().postDataJSON();
    assert.deepEqual(request.opponents,opponents);assert.equal(request.seed,fixture.seed);
    assert.equal(request.series_identity,fixture.series_identity);
    assert.deepEqual(Object.keys(request.policies),["reference",...opponents]);
    assert.deepEqual(await response.json(),fixture);
    await page.getByRole("button",{name:"Complete"}).waitFor();
    assert.equal(await page.locator(".game-result").count(),4);
  }finally{await page.close()}
}
async function main(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const context=await browser.newContext({viewport:{width:1366,height:900},reducedMotion:"reduce"});
    const page=await context.newPage(),errors=[],requests=[],completed=[];
    context.on("page",p=>p.on("pageerror",e=>errors.push(e.message)));
    await refreshFirstFixture(context);
    page.on("pageerror",e=>errors.push(e.message));
    const url=s=>new URL(s,base).href;
    await page.goto(base); await page.getByRole("link",{name:"Match series"}).click();
    await page.getByRole("button",{name:"Run series"}).waitFor();
    const catalog=await(await page.request.get(url("/api/policies"))).json(),serverRules=catalog.rules_version;
    const storageKey="underhive.match-series.v1";
    await page.waitForFunction(v=>document.querySelector("#rules-version").textContent==="Rules v"+v,serverRules);
    await page.getByLabel("Number of seeds").fill("25");await page.getByRole("button",{name:"Run series"}).click();
    assert.match(await page.getByRole("alert").textContent(),/1 to 24/);
    await page.getByLabel("Number of seeds").fill("3");await page.getByLabel("Starting seed").fill("9007199254740991");
    await page.getByRole("button",{name:"Run series"}).click();assert.match(await page.getByRole("alert").textContent(),/whole starting seed/);
    await page.getByLabel("Starting seed").fill("418");
    await page.getByLabel("First opponent").selectOption("veteran");
    assert.equal(await page.getByLabel("Second opponent").inputValue(),"rookie");
    await page.getByLabel("First opponent").selectOption("rookie");
    assert.notEqual(await page.getByLabel("Second opponent").inputValue(),"rookie");
    await page.getByLabel("Second opponent").selectOption("veteran");
    assert.equal(await page.getByLabel("Second opponent").inputValue(),"veteran");
    let inflight=0,peak=0,release,seen,holdRetry,releaseRetry,finishRetry;
    const block=new Promise(resolve=>release=resolve);
    const started=new Promise(resolve=>seen=resolve);
    const retryStarted=new Promise(resolve=>holdRetry=resolve);
    const retryBlock=new Promise(resolve=>releaseRetry=resolve);
    const retryFinished=new Promise(resolve=>finishRetry=resolve);
    await page.route("**/api/series/fixture",async route=>{
      inflight++;peak=Math.max(inflight,peak);
      try{
        const body=route.request().postDataJSON();requests.push(body);
        if(requests.length===1){seen();await block}
        if(requests.length===2){await route.fulfill({status:503,contentType:"application/json",body:'{"error":"Temporary test failure"}'});return}
        if(requests.length===4){
          holdRetry();await retryBlock;
          try{await route.abort()}finally{finishRetry()}
          return;
        }
        const response=await route.fetch();
        const data=await response.json();
        if(requests.length===3){await route.fulfill({json:{...data,series_identity:"different-checkpoints"}});return}
        assert.equal(data.series_identity,catalog.series_identity);completed.push(data);
        await route.fulfill({response});
      }finally{inflight--}
    });
    await page.getByRole("button",{name:"Run series"}).click();await started;
    assert.ok(await page.locator("#download-results").isHidden(),"No completed game is available yet");
    await page.getByRole("button",{name:"Pause",exact:true}).click();release();
    await page.getByRole("button",{name:"Resume"}).waitFor();
    assert.equal(await page.locator(".fixture").count(),1);
    await page.reload();await page.getByRole("button",{name:"Resume"}).waitFor();
    assert.match(await page.locator("#progress").textContent(),/Paused · 1 \/ 3.*Next seed 419/);
    await checkDownload(page,catalog,completed,3,["rookie","veteran"]);
    await checkPairedOutcomes(page,completed);
    assert.equal(await page.getByLabel("First opponent").inputValue(),"rookie");
    assert.equal(await page.getByLabel("Second opponent").inputValue(),"veteran");
    assert.equal(await page.getByLabel("Number of seeds").inputValue(),"3");
    assert.equal(await page.getByLabel("Starting seed").inputValue(),"418");
    await page.getByRole("button",{name:"Resume"}).click();await page.getByText(/Temporary test failure/).waitFor();
    assert.equal(await page.locator(".fixture").count(),1);
    await page.getByRole("button",{name:"Resume"}).click();await page.getByRole("alert").filter({hasText:/checkpoints or rules changed/}).waitFor();
    assert.equal(await page.locator(".fixture").count(),1);
    await page.getByRole("button",{name:"Resume"}).click();await retryStarted;
    await checkDownload(page,catalog,completed,3,["rookie","veteran"]);
    await checkPairedOutcomes(page,completed);
    await page.reload();releaseRetry();await retryFinished;
    await page.getByRole("button",{name:"Resume"}).waitFor();
    assert.match(await page.locator("#progress").textContent(),/Paused · 1 \/ 3.*Next seed 419/);
    await page.getByRole("button",{name:"Resume"}).click();await page.getByRole("button",{name:"Complete"}).waitFor();
    await page.reload();await page.getByRole("button",{name:"Complete"}).waitFor();
    assert.match(await page.locator("#progress").textContent(),/Complete · 3 \/ 3.*12 games/);
    await checkDownload(page,catalog,completed,3,["rookie","veteran"]);
    await checkPairedOutcomes(page,completed);
    assert.equal(peak,1);assert.deepEqual(requests.map(r=>r.seed),[418,419,419,419,419,420]);
    assert.ok(requests.every(r=>r.opponents.join(",")==="rookie,veteran"));
    const games=completed.flatMap(f=>f.games);
    for(const id of ["rookie","veteran"]){
      const mine=games.filter(g=>g.opponent===id);
      const summary=page.locator('[data-opponent="'+id+'"]');
      assert.equal(await summary.locator(".summary-total").textContent(),"6 games");
      const counts=await summary.locator(".summary-record span").allTextContents();
      assert.deepEqual(counts.map(t=>parseInt(t,10)),["opponent",null,"reference"].map(w=>mine.filter(g=>g.winner===w).length));
    }
    assert.equal(await page.locator(".game-result").count(),12);
    const comparison=page.locator(".fixture details").first();
    await comparison.locator("summary").click();
    for(const [side,difference] of completed[0].first_differences.entries()){
      const section=comparison.locator("div").nth(side);
      assert.match(await section.textContent(),side===0?/Reference west/:/Reference east/);
      if(difference){
        assert.ok((await section.textContent()).includes("decision "+difference.decision));
        for(const event of difference.events)assert.ok((await section.textContent()).includes(event));
      }else assert.match(await section.textContent(),/same actions throughout/);
    }
    for(const [i,game] of games.entries()){
      const href=new URL(await page.locator(".game-result").nth(i).getAttribute("href"),base);
      assert.equal(href.searchParams.get("opponent"),game.opponent);
      assert.equal(Number(href.searchParams.get("reference_side")),game.reference_side);
      assert.equal(Number(href.searchParams.get("seed")),completed[Math.floor(i/4)].seed);
    }
    if(process.env.SERIES_SCREENSHOT)await page.screenshot({path:process.env.SERIES_SCREENSHOT,fullPage:true});
    const slot=games.findIndex(g=>g.opponent==="veteran"&&g.reference_side===1&&g.winner!==null);
    assert.ok(slot>=0,"sample must exercise an east-seated outright winner");
    const seed=completed[Math.floor(slot/4)].seed,game=games[slot];
    assert.equal(game.reference_side,1);
    const opened=context.waitForEvent("page");await page.locator(".game-result").nth(slot).click();
    const live=await opened;await live.waitForLoadState();
    assert.equal(await live.locator("#seed-input").inputValue(),String(seed));
    await live.getByRole("button",{name:"Fight",exact:true}).click();await live.getByRole("button",{name:"Pause",exact:true}).click();
    assert.equal(await live.locator("#rules-version").textContent(),"Rules v"+serverRules);
    if(serverRules<5)assert.ok(await live.locator("#moment-type [data-ammo]").evaluateAll(opts=>opts.every(o=>o.disabled&&o.hidden)));
    assert.ok(await live.locator("#deploy-note").isVisible());
    assert.ok(await live.locator("#ref-squad").getByText("B1",{exact:true}).isVisible());
    assert.ok(await live.locator("#opp-squad").getByText("A1",{exact:true}).isVisible());
    const position=await live.locator(".scoreboard").evaluate(score=>{
      const ref=score.querySelector(".ref"),opp=score.querySelector(".opp");
      return [ref.getBoundingClientRect().x>opp.getBoundingClientRect().x,getComputedStyle(ref.querySelector(".team-title i")).backgroundColor,getComputedStyle(opp.querySelector(".team-title i")).backgroundColor];
    });
    assert.deepEqual(position,[true,"rgb(126, 219, 213)","rgb(255, 155, 117)"]);
    assert.match(await live.locator("#board").getAttribute("aria-label"),/Reference deploys east/);
    const one=live.waitForResponse(r=>r.url().endsWith("/step"));await live.getByRole("button",{name:"Step",exact:true}).click();
    const first=await(await one).json();await live.waitForFunction(()=>document.querySelector("#count").textContent==="1");
    const acting=first.event.team===1?"reference":game.opponent;
    const li=live.locator("#log li").first();
    assert.equal(await li.getAttribute("class"),acting==="reference"?"reference":"opponent");
    await live.locator("#decisions summary").click();const options=await live.locator("#compare-policy option").evaluateAll(items=>items.map(i=>i.value));
    assert.ok(!options.includes(acting));assert.ok(options.includes(acting==="reference"?game.opponent:"reference"));
    const replayHref=await live.locator("#replay").getAttribute("href");
    const matchPath=replayHref.replace(/\/replay$/,"");
    // Independently finish the same live match behind the direct game link and confirm the fixture's result.
    let s=first.state,seq=1;
    while(!s.done){
      const result=await(await page.request.post(url(matchPath+"/step"),{data:{after:seq}})).json();
      s=result.state;seq++;
    }
    assert.equal(seq,game.decisions);assert.equal(s.round,game.rounds);
    const winner=s.winner==null?null:s.winner===1?"reference":"opponent";
    assert.equal(winner,game.winner);
    const replay=await(await page.request.get(url(replayHref))).json();
    assert.equal(replay.reference_side,1);
    await live.close();
    const archive=await context.newPage();await archive.goto(base);
    await archive.getByLabel("Open replay").setInputFiles({name:"east.json",mimeType:"application/json",buffer:Buffer.from(JSON.stringify(replay))});
    await archive.waitForFunction(()=>document.querySelector("#mode").textContent==="Saved replay");
    assert.ok(await archive.locator("#deploy-note").isVisible());
    await archive.getByRole("slider",{name:/Decision/}).fill(String(seq));
    assert.equal(await archive.locator("#result").textContent(),winner==="reference"?"Reference wins":winner==="opponent"?"Veteran wins":s.reason==="round_limit"?"Draw · round limit":"Draw");
    await archive.close();
    await page.setViewportSize({width:375,height:812});
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    const snapshot=JSON.parse(await page.evaluate(key=>sessionStorage.getItem(key),storageKey));
    // The v1 session key also holds older outcome-only fixtures and event-only comparisons.
    const historical=structuredClone(snapshot);
    delete historical.policies;delete historical.lineup;
    delete historical.fixtures[0].first_differences;
    for(const d of historical.fixtures[1].first_differences)if(d)delete d.actions;
    await page.evaluate(([key,val])=>sessionStorage.setItem(key,JSON.stringify(val)),[storageKey,historical]);
    await page.reload();
    await page.locator(".fixture").nth(2).waitFor();
    await checkDownload(page,catalog,historical.fixtures,3,["rookie","veteran"],true);
    assert.equal(await page.locator(".fixture").first().locator("details").count(),0);
    const previous=page.locator(".fixture").nth(1).locator("details");
    await previous.locator("summary").click();
    for(const d of historical.fixtures[1].first_differences){
      if(d)for(const event of d.events)assert.ok((await previous.textContent()).includes(event));
    }
    const recovery=structuredClone(snapshot);
    const actions=[{fighter:2,actor_name:"B1",kind:"recover",target:null},
      {fighter:2,actor_name:"B1",kind:"recover",target:3,target_name:"B2"}];
    const outcome="B1 recovery: flesh wound (out of action).";
    recovery.fixtures[0].first_differences[0]={decision:1,round:1,actions,events:[outcome,outcome]};
    await page.evaluate(([key,val])=>sessionStorage.setItem(key,JSON.stringify(val)),[storageKey,recovery]);
    await page.reload();
    const paired=page.locator(".fixture").first().locator("details");
    await paired.locator("summary").click();
    const lines=await paired.locator("div").first().locator("p").allTextContents();
    assert.ok(lines[0].includes("B1 · Recover alone")&&lines[0].includes(outcome));
    assert.ok(lines[1].includes("B1 · Get assistance from B2")&&lines[1].includes(outcome));
    assert.ok((await paired.textContent()).includes("even with identical probabilities"));
    const swapped=route=>route.fulfill({json:{...catalog,series_identity:"replacement-with-same-opponent-ids"}});
    await page.route("**/api/policies",swapped);
    await page.reload();await page.getByText(/installed checkpoints or rules have changed/).waitFor();
    assert.equal(await page.locator(".fixture").count(),0);
    await page.unroute("**/api/policies",swapped);
    for(const broken of ["{",{...snapshot,opponents:["unknown","veteran"]},{...snapshot,total:1},
      {...snapshot,first:-1},{...snapshot,fixtures:[snapshot.fixtures[1]]},{...snapshot,rules_version:999},
      {...snapshot,policies:{...snapshot.policies,reference:{...snapshot.policies.reference,checkpoint_sha256:"f".repeat(64)}}},
      {...snapshot,fixtures:[{...snapshot.fixtures[0],series_identity:"other-pack"}]},
      {...snapshot,fixtures:[{...snapshot.fixtures[0],games:[]}]}]){
      await page.evaluate(([key,val])=>sessionStorage.setItem(key,typeof val==="string"?val:JSON.stringify(val)),[storageKey,broken]);
      await page.reload();await page.getByText(/Could not restore the saved series/).waitFor();
      assert.equal(await page.locator(".fixture").count(),0);
      assert.equal(await page.evaluate(key=>sessionStorage.getItem(key),storageKey),null);
    }
    await page.evaluate(([key,val])=>sessionStorage.setItem(key,JSON.stringify(val)),[storageKey,snapshot]);
    await page.reload();await page.getByRole("button",{name:"New setup"}).click();
    await page.reload();await page.getByRole("button",{name:"Run series"}).waitFor();
    assert.equal(await page.evaluate(key=>sessionStorage.getItem(key),storageKey),null);
    await page.addInitScript(()=>Object.defineProperty(window,"sessionStorage",{get(){throw new DOMException("Storage disabled","SecurityError")}}));
    await page.reload();await page.getByLabel("Starting seed").fill("");await page.getByLabel("Number of seeds").fill("1");
    await page.getByRole("button",{name:"Run series"}).click();await page.getByRole("button",{name:"Complete"}).waitFor();
    const fresh=requests.at(-1).seed;assert.ok(Number.isSafeInteger(fresh)&&fresh>=0);assert.notEqual(fresh,seed);
    assert.deepEqual(errors,[]);console.log("Series browser checks passed for paired seeds "+completed[0].seed+"–"+completed[2].seed+
      ", partial, in-flight and completed refresh, changed checkpoints, invalid or blocked storage, explicit reset and swapped live/replay winner.");
  }finally{await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1});
