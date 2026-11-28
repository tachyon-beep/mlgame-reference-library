// Run only through the temporary server in scripts/browser_check.py. Examples:
// python3 scripts/browser_check.py --quiet-http --lineup scales web/tests/endurance.cjs -- --output /tmp/browser-smoke.jsonl --games 5 --interval 0 --reference-side 1
// python3 scripts/browser_check.py --quiet-http web/tests/endurance.cjs -- --output /tmp/browser-soak.jsonl --until 2026-11-21T11:00:00Z --interval 180
const assert=require("node:assert/strict");
const fs=require("node:fs/promises");
const {parseArgs}=require("node:util");
const {setTimeout:sleep}=require("node:timers/promises");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const [base,...args]=process.argv.slice(2);
const {values}=parseArgs({args,options:{
  output:{type:"string"},games:{type:"string"},until:{type:"string"},
  interval:{type:"string",default:"180"},"first-seed":{type:"string",default:"461000000"},
  "reference-side":{type:"string",default:"0"}
}});
const deadline=values.until?Date.parse(values.until):Infinity;
const limit=values.games?Number(values.games):Infinity;
const interval=Number(values.interval)*1000,firstSeed=Number(values["first-seed"]);
if(!values.output||!/^http:\/\/127\.0\.0\.1:\d+\/?$/.test(base)||
    Boolean(values.games)===Boolean(values.until)||!(interval>=0&&Number.isFinite(interval))||
    (values.games&&(!Number.isSafeInteger(limit)||limit<1))||
    (values.until&&(!/(Z|[+-]\d\d:\d\d)$/.test(values.until)||!(deadline>Date.now())||interval===0))||
    !Number.isSafeInteger(firstSeed)||firstSeed<0||!["0","1"].includes(values["reference-side"])){
  throw new Error("Provide a fresh --output path, one positive --games or future zoned --until, an interval in seconds, and a loopback test server.");
}
const referenceSide=Number(values["reference-side"]);
async function run(){
  const log=await fs.open(values.output,"wx");
  let browser,page,stopping=false,browserError,phase="launch",battle=0,seed,opponent;
  const abort=new AbortController();
  function reportError(error){
    if(!stopping&&!browserError){browserError=error;abort.abort()}
  }
  function healthy(){if(browserError)throw browserError}
  const record=entry=>log.writeFile(JSON.stringify({at:new Date().toISOString(),...entry})+"\n");
  try{
    browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
    browser.on("disconnected",()=>reportError(new Error("Browser disconnected")));
    const context=await browser.newContext({viewport:{width:1280,height:720},reducedMotion:"reduce",acceptDownloads:true});
    page=await context.newPage();page.setDefaultTimeout(15000);
    page.on("pageerror",reportError);
    page.on("crash",()=>reportError(new Error("Page renderer crashed")));
    const cdp=await context.newCDPSession(page);
    await cdp.send("Performance.enable");
    phase="catalog";
    const response=await context.request.get(new URL("/api/policies",base).href);
    assert.ok(response.ok());
    const catalog=await response.json();
    const opponents=catalog.opponents.map(row=>row.id);
    assert.ok(opponents.length>0&&!opponents.includes("reference"));
    assert.equal(new Set(opponents).size,opponents.length);
    await page.goto(new URL("/?reference_side="+referenceSide,base).href);
    await page.waitForSelector("#fight:enabled");
    const ids=await page.locator("#opponent option").evaluateAll(options=>options.map(o=>o.value));
    assert.deepEqual(ids,opponents);
    const round=page.locator("#round"),mode=page.locator("#mode"),result=page.locator("#result");
    const trail=page.getByLabel("Movement trail");
    const count=async()=>Number(await page.locator("#count").textContent());
    const state=async(expected,index=null)=>page.waitForFunction(([mode,n])=>{
      const error=document.querySelector("#error");
      if(!error.hidden)throw new Error(error.textContent);
      return document.querySelector("#mode").textContent===mode&&(n===null||Number(document.querySelector("#count").textContent)===n);
    },[expected,index]);
    const fetchReplay=async path=>page.evaluate(async path=>{
      const response=await fetch(path,{cache:"no-store"});
      if(!response.ok)throw new Error("Export status "+response.status);
      return response.json();
    },path);
    await page.locator("#speed").selectOption("4");
    console.log(JSON.stringify({started:new Date().toISOString(),pid:process.pid,server:base,output:values.output,intervalSeconds:interval/1000,until:values.until,games:values.games}));
    while(battle<limit&&Date.now()<deadline){
      healthy();
      // Leave time to close the isolated server at the requested cutoff.
      if(deadline-Date.now()<45000){await sleep(deadline-Date.now(),null,{signal:abort.signal});break}
      const began=Date.now();
      opponent=opponents[battle%opponents.length];seed=firstSeed+battle;
      assert.ok(Number.isSafeInteger(seed));
      const refreshed=battle%7===1,reopened=battle%8===2,presented=battle%3===0;
      phase="start";
      await page.getByLabel("Opponent policy").selectOption(opponent);
      await page.getByLabel("Match seed").fill(String(seed));
      await page.locator("#fight").click();
      // A rejected match start keeps the previous result on screen. Surface the viewer's error before looking for Pause.
      await state("Live");
      await page.getByRole("button",{name:"Pause",exact:true}).click();
      await state("Paused",0);
      assert.equal(await page.locator("#seed").textContent(),"Seed "+seed);
      const replayPath=await page.locator("#replay").getAttribute("href");
      const fighter=battle%2?"A1":"B1";
      await trail.selectOption({label:fighter});
      phase="step";
      await page.locator("#step").click();await state("Paused",1);
      if(refreshed){
        phase="refresh";await page.reload();await state("Paused",1);
        assert.equal(await page.locator("#replay").getAttribute("href"),replayPath);
        assert.equal(await trail.locator("option:checked").textContent(),fighter);
        await page.locator("#speed").selectOption("4");
      }
      if(presented){phase="present";await page.getByRole("button",{name:"Presenter view",exact:true}).click()}
      phase="autoplay";
      await page.locator("#pause").click();
      await page.waitForFunction(()=>Number(document.querySelector("#count").textContent)>=2);
      await page.getByRole("button",{name:"Pause",exact:true}).click();await state("Paused");
      if(presented)await page.getByRole("button",{name:"Exit presenter view"}).click();
      phase="finish live";
      const moments=page.locator("#moments");
      if(!await moments.evaluate(el=>el.open))await moments.locator("summary").click();
      await page.getByLabel("Next event").selectOption("removal");
      while((await mode.textContent())!=="Final"){
        healthy();
        const before=await count();
        await page.locator("#moment-go").click();
        await page.waitForFunction(previous=>{
          if(!document.querySelector("#error").hidden)throw new Error(document.querySelector("#error").textContent);
          return document.querySelector("#moment-go").textContent==="Find next"&&Number(document.querySelector("#count").textContent)>previous;
        },before,{timeout:60000});
      }
      phase="verify export";
      const doc=await fetchReplay(replayPath);
      const n=await count(),final=doc.decisions.at(-1).state;
      assert.equal(doc.seed,seed);assert.equal(doc.reference_side,referenceSide);assert.equal(doc.opponent,opponent);assert.equal(doc.decisions.length,n);
      assert.equal(final.done,true);assert.equal(Number(await round.textContent()),final.round);
      const [refName,oppName]=await Promise.all([page.locator("#ref-name").textContent(),page.locator("#opp-name").textContent()]);
      const expected=final.winner===null?"Draw"+(final.reason==="round_limit"?" · round limit":""):
        (final.winner===doc.reference_side?refName:oppName)+" wins";
      assert.equal(await result.textContent(),expected);
      if(reopened){
        phase="reopen replay";
        const pending=page.waitForEvent("download");await page.locator("#replay").click();
        const downloaded=await pending;
        try{
          await page.getByLabel("Open replay").setInputFiles({name:downloaded.suggestedFilename(),mimeType:"application/json",buffer:await fs.readFile(await downloaded.path())});
        }finally{await downloaded.delete()}
        await state("Saved replay",0);
        await page.getByRole("slider",{name:/Decision/}).fill(String(n));await state("Saved replay",n);
        assert.equal(await result.textContent(),expected);assert.equal(Number(await round.textContent()),final.round);
      }
      phase="measure";
      healthy();assert.equal(context.pages().length,1);
      const metrics=await cdp.send("Performance.getMetrics"),dom=await cdp.send("Memory.getDOMCounters");
      const heap=metrics.metrics.find(m=>m.name==="JSHeapUsedSize")?.value;
      await record({battle:battle+1,seed,opponent,lineup:catalog.lineup,reference_side:referenceSide,
        model_sha256:catalog.policy_provenance[opponent].model_sha256,decisions:n,rounds:final.round,winner:final.winner,reason:final.reason,
        refresh:refreshed,reopen:reopened,present:presented,seconds:+((Date.now()-began)/1000).toFixed(2),
        heapMiB:heap===undefined?null:+(heap/1048576).toFixed(1),dom:await page.locator("*").count(),
        rendererNodes:dom.nodes,rendererDocuments:dom.documents});
      battle++;phase="idle";
      const wait=Math.min(deadline-Date.now(),interval-(Date.now()-began));
      if(battle<limit&&wait>0)await sleep(wait,null,{signal:abort.signal});
    }
    healthy();
    console.log(JSON.stringify({finished:new Date().toISOString(),battles:battle,output:values.output}));
  }catch(failure){
    const error=browserError||failure;
    let cursor=null,mode=null,displayedSeed=null,viewerError=null;
    if(page&&!page.isClosed()){
      try{
        [cursor,mode,displayedSeed]=await Promise.all(["#count","#mode","#seed"].map(css=>page.locator(css).textContent({timeout:1000})));
        if(await page.locator("#error").isVisible())viewerError=await page.locator("#error").textContent({timeout:1000});
      }catch{}
    }
    await record({error:String(error).slice(0,550),phase,battle:battle+1,seed,opponent,cursor,mode,displayedSeed,viewerError});throw error;
  }finally{
    stopping=true;
    try{await browser?.close()}finally{await log.close()}
  }
}
run().catch(error=>{console.error(error);process.exitCode=1});
