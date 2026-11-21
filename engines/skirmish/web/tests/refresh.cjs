// node web/tests/refresh.cjs http://127.0.0.1:8000
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const {gunzipSync}=require("node:zlib");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const origin=process.argv[2],key="underhive.live-match";
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const context=await browser.newContext({reducedMotion:"reduce"});
    const page=await context.newPage(), errors=[];
    page.on("pageerror",e=>errors.push(e.message));
    const url=p=>new URL(p,origin).href;
    const catalog=await (await page.request.get(url("/api/policies"))).json();
    const fixturePath="/?"+new URLSearchParams({opponent:"veteran",seed:418,reference_side:1,series_identity:catalog.series_identity});
    const link=url(fixturePath);
    const saved=()=>page.evaluate(k=>sessionStorage.getItem(k),key);
    const at=(status,n)=>page.waitForFunction(([s,i])=>document.querySelector("#mode").textContent===s&&Number(document.querySelector("#count").textContent)===i,[status,n]);
    async function start(){
      await page.locator("#fight:enabled").click();await page.getByRole("button",{name:"Pause",exact:true}).click();
      await at("Paused",0);return saved();
    }
    async function step(n){await page.getByRole("button",{name:"Step",exact:true}).click();await at("Paused",n)}
    await page.goto(link);const id=await start();
    assert.ok(id);assert.deepEqual(await page.evaluate(()=>Object.keys(sessionStorage)),[key]);
    await step(1);await step(2);
    await page.getByRole("slider",{name:/Decision/}).fill("1");await at("Review",1);
    await page.reload();await at("Paused",2);assert.equal(await saved(),id);
    assert.equal(await page.locator("#seed").textContent(),"Seed 418");
    assert.equal(await page.locator("#opp-name").textContent(),"Veteran");
    assert.ok(await page.locator("#deploy-note").isVisible());
    assert.equal(await page.locator("#log li").count(),2);
    await page.locator("#decisions summary").click();assert.equal(await page.locator(".selected-action").count(),1);
    assert.ok(await page.getByLabel("Compare policies here").isEnabled());
    // The server finishes decision 3 before the old tab receives the response.
    let committed,release;
    const done=new Promise(resolve=>committed=resolve),held=new Promise(resolve=>release=resolve);
    await page.route("**/api/matches/"+id+"/step",async route=>{
      const response=await route.fetch();committed();await held;
      try{await route.fulfill({response})}catch(e){if(!/aborted|closed/i.test(String(e)))throw e}
    },{times:1});
    await page.locator("#step").click();await done;
    await page.reload({waitUntil:"domcontentloaded"});release();await at("Paused",3);
    await step(4);
    assert.equal((await(await page.request.get(url("/api/matches/"+id))).json()).decisions.length,4);
    // A delayed restore must yield to a new live match started in the reloaded tab.
    let seen,wake;
    const request=new Promise(resolve=>seen=resolve), gate=new Promise(resolve=>wake=resolve);
    await page.route("**/api/matches/"+id,async route=>{
      const response=await route.fetch();seen();await gate;await route.fulfill({response});
    },{times:1});
    await page.reload({waitUntil:"domcontentloaded"});await request;const second=await start();
    wake();await step(1);assert.notEqual(second,id);assert.equal(await saved(),second);
    // Real series navigation. Its named seed/seat wins even when revisiting exactly the former URL.
    await page.getByRole("link",{name:"Match series"}).click();
    await page.getByLabel("Number of seeds").fill("1");await page.getByLabel("Starting seed").fill("418");
    await page.getByRole("button",{name:"Run series"}).click();await page.getByRole("button",{name:"Complete"}).waitFor();
    const sameLink=page.locator('.game-result[href="'+fixturePath+'"]');
    const popup=context.waitForEvent("page");await sameLink.click();
    const separate=await popup;await separate.waitForSelector("#fight:enabled");
    assert.equal(await separate.locator("#mode").textContent(),"Arena preview");await separate.close();
    await sameLink.evaluate(a=>a.target="_self");await sameLink.click();await page.waitForSelector("#fight:enabled");
    assert.equal(page.url(),link);await at("Arena preview",0);assert.equal(await saved(),null);
    assert.equal(await page.locator("#seed-input").inputValue(),"418");assert.equal(await page.locator("#opponent").inputValue(),"veteran");
    await page.reload();await page.waitForSelector("#fight:enabled");await at("Arena preview",0);
    // Evict the old live match from the server's LRU and confirm the next Fight is usable.
    const expired=await start();
    for(let i=0;i<32;i++)assert.ok((await page.request.post(url("/api/matches"),{data:{opponent:"rookie",seed:i}})).ok());
    assert.equal((await page.request.get(url("/api/matches/"+expired))).status(),404);
    await page.reload();await page.getByRole("status").filter({hasText:"previous match has expired"}).waitFor();
    await at("Arena preview",0);assert.equal(await saved(),null);
    const finalId=await start();let final,count=0;
    do{
      const response=await page.request.post(url("/api/matches/"+finalId+"/step"),{data:{after:count++}});
      assert.ok(response.ok());final=(await response.json()).state;
    }while(!final.done);
    await page.reload();await at("Final",count);assert.ok(await page.locator("#result").isVisible());
    assert.equal(await page.getByRole("slider",{name:/Decision/}).getAttribute("max"),String(count));
    const legacy=gunzipSync(fs.readFileSync(path.join(__dirname,"../../testdata/v2-veteran-79.json.gz")));
    await page.getByLabel("Open replay").setInputFiles({name:"v2.json",mimeType:"application/json",buffer:legacy});
    await at("Saved replay",0);assert.equal(await saved(),null);
    await page.reload();await page.waitForSelector("#fight:enabled");await at("Arena preview",0);
    assert.deepEqual(errors,[]);
    console.log("Tab reload checks passed: ongoing, pending step, stale restore, same seed/seat link, evicted, final, and transient legacy replay.");
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
