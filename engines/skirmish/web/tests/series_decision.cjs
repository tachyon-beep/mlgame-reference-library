// python3 scripts/browser_check.py web/tests/series_decision.cjs
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const base=process.argv[2];
const seed=641000021;

async function run(){
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH});
  try{
    const context=await browser.newContext();
    const series=await context.newPage();
    await series.goto(new URL("/series.html",base).href);
    await series.getByLabel("First opponent").selectOption("rookie");
    await series.getByLabel("Second opponent").selectOption("regular");
    await series.getByLabel("Number of seeds").fill("1");
    await series.getByLabel("Starting seed").fill(String(seed));
    const completed=series.waitForResponse(r=>r.url().endsWith("/api/series/fixture"));
    await series.locator("#run").click();
    const fixture=await (await completed).json();
    await series.locator(".fixture summary").click();
    const links=series.locator(".fixture details a");
    assert.equal(await links.count(),4);
    let savedURL;
    for(let i=0;i<4;i++){
      const side=Math.floor(i/2),opponent=["rookie","regular"][i%2];
      const d=fixture.first_differences[side],anchor=links.nth(i);
      const opened=context.waitForEvent("page");
      await anchor.click();
      const live=await opened;
      const button=live.locator("#linked-decision");
      await button.waitFor();
      assert.equal(await live.locator("#replay").isVisible(),false);
      assert.equal(await live.locator("#opponent").inputValue(),opponent);
      assert.equal(await live.locator("#seed-input").inputValue(),String(seed));
      assert.equal(new URL(live.url()).searchParams.get("reference_side"),String(side));
      const stepRequests=[];
      live.on("request",req=>{if(req.url().endsWith("/step"))stepRequests.push(req.postDataJSON().after)});
      if(i===3){
        // A lost response can still commit its step server-side. Retrying uses its original cursor.
        await live.route("**/step",async route=>{await route.fetch();await route.abort()},{times:1});
        await button.click();
        await live.locator("#error").filter({hasText:"retry"}).waitFor();
        assert.equal(await live.locator("#decision-position").inputValue(),"0");
        // Cancel a subsequent fast-forward with one request in flight.
        let release,registered;
        const gate=new Promise(r=>release=r),blocked=new Promise(r=>registered=r);
        await live.route("**/step",async route=>{registered();await gate;await route.continue()},{times:1});
        await button.click();await blocked;
        await live.getByRole("button",{name:"Pause fast-forward"}).click();
        release();
        await live.waitForFunction(()=>document.querySelector("#linked-decision").disabled===false);
        assert.equal(await live.locator("#decision-position").inputValue(),"1");
        assert.equal(await live.locator("#decisions").evaluate(el=>el.open),false);
        await live.reload();await button.waitFor();
        await live.waitForFunction(()=>document.querySelector("#decision-position").value==="1");
      }
      await button.click();await live.waitForFunction(n=>document.querySelector("#decisions").open&&
        document.querySelector("#decision-position").value===String(n),d.decision);
      assert.equal(await live.locator("#caption-action").textContent(),d.events[i%2]);
      assert.match(await live.locator("#mode").textContent(),/Paused|Final/);
      const data=await (await live.request.get(new URL(await live.locator("#replay").getAttribute("href"),base).href)).json();
      assert.equal(data.decisions.length,d.decision);
      assert.equal(data.reference_side,side);
      assert.equal(data.opponent,opponent);
      const {fighter,kind,target}=d.actions[i%2];
      assert.deepEqual(data.decisions.at(-1).action,{fighter,kind,target});
      if(i!==3)assert.deepEqual(stepRequests,Array.from({length:d.decision},(_,j)=>j));
      if(i===0)savedURL=live.url();
      await live.close();
    }
    // Event-only fixtures retained the reference seat, decision index and resulting event.
    await series.evaluate(()=>{
      const key="underhive.match-series.v1",saved=JSON.parse(sessionStorage.getItem(key));
      for(const d of saved.fixtures[0].first_differences)if(d)delete d.actions;
      sessionStorage.setItem(key,JSON.stringify(saved));
    });
    await series.reload();
    await series.locator(".fixture summary").click();
    const historical=new URL(await links.nth(3).getAttribute("href"),base);
    assert.equal(historical.searchParams.has("choice"),false);
    assert.equal(historical.searchParams.get("event"),fixture.first_differences[1].events[1]);
    const old=await context.newPage();await old.goto(historical.href);
    await old.route("**/step",route=>route.fulfill({status:404,json:{error:"Match expired"}}),{times:1});
    await old.locator("#linked-decision").click();
    await old.locator("#error").filter({hasText:"restart it with the same seed"}).waitFor();
    await old.locator("#linked-decision").click();
    await old.waitForFunction(()=>document.querySelector("#decisions").open);
    assert.equal(await old.locator("#caption-action").textContent(),fixture.first_differences[1].events[1]);
    await old.close();
    const invalid=await context.newPage();
    let starts=0; invalid.on("request",r=>{if(r.url().endsWith("/api/matches")&&r.method()==="POST")starts++});
    for(const [key,value,msg] of [["decision","513","Invalid"],["reference_side","2","Invalid"],
      ["opponent","unknown","Invalid"],["series_identity","outdated","differ"]]){
      const bad=new URL(savedURL);bad.searchParams.set(key,value);
      await invalid.goto(bad.href);await invalid.locator("#error").filter({hasText:msg}).waitFor();
      assert.equal(await invalid.locator("#linked-decision").isVisible(),false);
    }
    const otherLineup=new URL(savedURL);
    otherLineup.searchParams.set("opponent","Calibrated");
    otherLineup.searchParams.set("series_identity","other-lineup");
    otherLineup.searchParams.delete("decision");
    otherLineup.searchParams.delete("choice");
    await invalid.goto(otherLineup.href);
    await invalid.locator("#error").filter({hasText:"Start the viewer with the original lineup and checkpoint options"}).waitFor();
    assert.ok(await invalid.locator("#fight").isDisabled());
    assert.ok(await invalid.locator("#step").isDisabled());
    assert.equal(starts,0);
    const drift=new URL(savedURL);drift.searchParams.set("choice",JSON.stringify([3,"hold",null]));
    await invalid.goto(drift.href);await invalid.locator("#linked-decision").click();
    await invalid.locator("#error").filter({hasText:"differs from the saved series"}).waitFor();
    assert.equal(await invalid.locator("#decisions").evaluate(el=>el.open),false);
    const pastEnd=new URL(savedURL);pastEnd.searchParams.set("decision","512");
    await invalid.goto(pastEnd.href);await invalid.locator("#linked-decision").click();
    await invalid.locator("#error").filter({hasText:"ended before decision 512"}).waitFor();
    assert.match(await invalid.locator("#mode").textContent(),/Final/);
    await invalid.close();
    console.log("Four links reproduced the exact sampled decision from both seats. Verified no automatic launch, stale links, independent retry, cancellation and reload.");
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
