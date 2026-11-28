// scripts/browser_check.py --lineup scales web/tests/next-fight.cjs
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const base=process.argv[2],url=p=>new URL(p,base).href;
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({reducedMotion:"reduce",viewport:{width:1280,height:720}});
    const button=page.locator("#next-fight"),pause=page.locator("#pause"),result=page.locator("#result");
    const catalog=await(await page.request.get(url("/api/policies"))).json();
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    async function finish(id,side,total){
      const params=new URLSearchParams({opponent:id,seed:11,reference_side:side,series_identity:catalog.series_identity});
      if(id==="scale_100"){params.set("decision","2");params.set("choice",JSON.stringify([2,"move","east"]))}
      await page.goto(url("/?"+params));await page.locator("#fight:enabled").waitFor();assert.ok(await button.isHidden());
      await page.getByRole("button",{name:"Start & step"}).click();await at(1);
      const replay=url(await page.locator("#replay").getAttribute("href"));
      for(let i=1;i<total-1;i++)assert.ok((await page.request.post(replay.replace(/replay$/,"step"),{data:{after:i}})).ok());
      await page.reload();await at(total-1);await page.locator("#present").click();assert.ok(await button.isHidden());
      await page.locator("#step").click();await at(total);assert.ok(await button.isVisible());
      return replay;
    }
    async function nextFight(previous,expected,side){
      assert.equal(await button.innerText(),"New live fight vs "+catalog.opponents.find(o=>o.id===expected).label);
      const prevSeedText=await page.locator("#seed").textContent(),oldURL=page.url();
      const oldResult=await result.innerText();assert.ok(oldResult);
      const payloads=[];
      await page.route(url("/api/matches"),async route=>{
        payloads.push(route.request().postDataJSON());
        if(payloads.length===1)await route.fulfill({status:503,json:{error:"Fixture temporarily unavailable"}});
        else await route.continue();
      });
      await button.focus();await page.keyboard.press("Enter");
      await page.waitForFunction(()=>document.querySelector("#presenter-error").textContent.includes("temporarily unavailable"));
      assert.equal(await result.innerText(),oldResult);assert.equal(page.url(),oldURL);
      assert.equal(await page.locator("#seed").textContent(),prevSeedText);
      assert.equal(url(await page.locator("#replay").getAttribute("href")),previous);
      assert.ok(await button.evaluate(el=>el===document.activeElement));
      const started=page.waitForResponse(r=>r.url()===url("/api/matches")&&r.status()===201);
      await button.evaluate(b=>{b.click();b.click()});
      const match=await(await started).json();await button.waitFor({state:"hidden"});
      assert.equal(payloads.length,2);assert.deepEqual(payloads[0],payloads[1]);
      const expectedRequest={opponent:expected,reference_side:side,series_identity:catalog.series_identity,
        policies:{reference:catalog.policy_provenance.reference,[expected]:catalog.policy_provenance[expected]}};
      assert.deepEqual(payloads[1],expectedRequest);
      assert.ok(!previous.includes(match.id));assert.ok(Number.isSafeInteger(match.seed));
      assert.equal(match.reference_side,side);assert.equal(match.opponent,expected);assert.ok(await page.locator("body.presenting").count());
      assert.equal(await pause.innerText(),"Pause");await pause.click();assert.equal(await page.locator("#seed-input").inputValue(),"");
      assert.equal(await page.locator("#opponent").inputValue(),expected);
      assert.equal(await page.locator("#seed").textContent(),"Seed "+match.seed);
      assert.equal(await page.locator("#deploy-note").isVisible(),side===1);
      const query=new URL(page.url()).searchParams;assert.equal(query.get("opponent"),expected);assert.equal(query.get("reference_side"),String(side));
      for(const key of ["seed","choice","event","decision","series_identity"])assert.ok(!query.has(key));
      await page.unroute(url("/api/matches"));
      await page.reload();await page.waitForFunction(s=>document.querySelector("#seed").textContent==="Seed "+s,match.seed);
      assert.equal(url(await page.locator("#replay").getAttribute("href")),url("/api/matches/"+match.id+"/replay"));
    }
    const west=await finish("scale_100",0,100);
    const archive=await(await page.request.get(west)).body();
    await nextFight(west,"scale_0",0);
    await page.getByLabel("Open replay").setInputFiles({name:"finished.json",mimeType:"application/json",buffer:archive});
    await page.waitForFunction(()=>document.querySelector("#mode").textContent==="Saved replay");
    await page.locator("#decision-position").fill("100");await page.locator("#present").click();assert.ok(await button.isHidden());
    await page.setViewportSize({width:390,height:844});
    const east=await finish("scale_25",1,105);
    const box=await button.boundingBox();assert.ok(box&&box.x>=0&&box.y>=0&&box.x+box.width<=390&&box.y+box.height<=845);
    await nextFight(east,"scale_50",1);
    // A one-opponent catalog still offers a fresh game against its single installed opponent.
    await page.route(url("/api/policies"),async route=>{
      const response=await route.fetch(),one=await response.json();one.opponents=one.opponents.filter(x=>x.id==="scale_50");
      await route.fulfill({json:one});
    });
    const only=await finish("scale_50",1,109);
    assert.equal(await button.innerText(),"New live fight vs Veteran ×0.5");
    // The server guard must reject the request if its installed identity has changed.
    await page.route(url("/api/matches"),async route=>{
      const request=route.request().postDataJSON();assert.equal(request.series_identity,catalog.series_identity);
      const response=await route.fetch({postData:{...request,series_identity:"changed-installation"}});
      assert.equal(response.status(),409);await route.fulfill({response});
    });
    await button.click();await page.waitForFunction(()=>document.querySelector("#next-fight").disabled&&
      !document.querySelector("#presenter-error").hidden);
    assert.ok(await result.isVisible());assert.equal(url(await page.locator("#replay").getAttribute("href")),only);
    console.log("Checked live-only explicit next fight, catalog wrap and single opponent, fresh seeded server requests, both seats, archive, shared links, HTTP rejection and guarded retry.");
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
