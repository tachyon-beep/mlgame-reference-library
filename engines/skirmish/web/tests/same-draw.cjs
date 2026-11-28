// Use --lineup scales with --add-opponent linear-half <scale policies> 0.5 and --add-opponent gym-half <Gym ×0.5 checkpoint>.
const assert=require("node:assert/strict");
const fs=require("node:fs/promises");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const [base,legacy]=process.argv.slice(2),url=p=>new URL(p,base).href;
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({reducedMotion:"reduce",viewport:{width:390,height:844}});
    const compare=page.getByLabel("Compare policies here"),note=page.locator(".same-draw"),table=page.locator(".policy-table");
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    const hits=[];page.on("request",r=>{if(r.url().includes("/compare?"))hits.push(r)});
    async function start(opponent,seed,n=1){
      const before=hits.length;
      await page.goto(url("/?"+new URLSearchParams({opponent,seed})));
      await page.getByRole("button",{name:"Start & step"}).click();await at(1);
      for(let i=2;i<=n;i++){await page.locator("#step").click();await at(i)}
      await page.locator("#decisions > summary").click();assert.equal(await note.count(),0);
      assert.equal(hits.length,before);
      return url(await page.locator("#replay").getAttribute("href"));
    }
    async function compareTo(policy){
      const n=hits.length,answer=page.waitForResponse(r=>r.url().includes("/compare?"));
      await compare.selectOption(policy);const resp=await answer;assert.ok(resp.ok());
      await table.waitFor();assert.equal(hits.length,n+1);
      return (await resp.json()).same_draw;
    }
    async function markedActions(played,wouldPlay){
      const playedCell=table.locator("tbody td:nth-child(2)").filter({hasText:"Played"});
      const otherCell=table.locator("tbody td:nth-child(3)").filter({hasText:"Would play"});
      assert.equal(await playedCell.count(),1);
      assert.equal(await otherCell.count(),wouldPlay?1:0);
      assert.equal(await playedCell.locator("..").locator("td").first().innerText(),played);
      if(wouldPlay)assert.equal(await otherCell.locator("..").locator("td").first().innerText(),wouldPlay);
    }
    const words={dock:"Move to East quay (flat route)",stair:"Move to East stairwell (flat route)",hold:"Hold position"};
    const cases=[
      [11,"linear-half","gym-half",0.20367044742105156,"dock","dock"],
      [11,"gym-half","linear-half",0.3723327798432471,"stair","stair"],
      [1024,"linear-half","gym-half",0.10204894199809655,"dock","hold"],
      [1024,"gym-half","linear-half",0.12060069534742024,"hold","dock"]
    ];
    for(const [seed,original,other,u,played,computed] of cases){
      const replay=await start(original,seed),draw=await compareTo(other);
      assert.equal(draw.status,"sampled");assert.equal(draw.uniform,u);
      assert.equal(await note.innerText(),original+" played B1 · "+words[played]+". For this decision, "+other+" would play B1 · "+words[computed]+" using the same random draw (≈"+u.toFixed(6)+").");
      assert.equal(await note.getAttribute("title"),"Exact random draw "+u);
      await markedActions("B1 · "+words[played],"B1 · "+words[computed]);
      assert.ok(await note.evaluate(e=>e.scrollWidth<=e.clientWidth+1));await at(1);
      if(seed===11&&original==="linear-half"){
        const bytes=await(await page.request.get(replay)).body();
        await page.getByLabel("Open replay").setInputFiles({name:"mixed.json",mimeType:"application/json",buffer:bytes});await at(0);
        await page.locator("#decision-position").fill("1");await page.locator("#decisions > summary").click();
        const archived=await compareTo(other);assert.deepEqual(archived,draw);assert.equal(hits.at(-1).method(),"POST");
        assert.ok((await note.innerText()).startsWith("Recorded linear-half played B1"));
        assert.ok((await note.innerText()).includes("Installed gym-half would play B1"));
        await markedActions("B1 · "+words[played],"B1 · "+words[computed]);
      }
    }
    await start("scale_0",238239089369786,4);await compareTo("scale_100");
    for(const [width,height] of [[390,844],[1280,720]]){
      await page.setViewportSize({width,height});
      await markedActions("B1 · Move to East gantry (ladder)","B1 · Move to East barricade (flat route)");
      assert.match(await table.getByRole("row",{name:/East gantry/}).innerText(),/20\.0%\s+Played/i);
      assert.match(await table.getByRole("row",{name:/East barricade/}).innerText(),/81\.4%\s+Would play/i);
      assert.ok(await table.evaluate(e=>e.getBoundingClientRect().right<=innerWidth));
    }
    await start("scale_100",11,2);assert.equal((await compareTo("scale_0")).status,"sampled");
    await compare.selectOption("");
    await page.route("**/compare?*",async route=>{
      const data=await(await route.fetch()).json();delete data.same_draw;await route.fulfill({json:data});
    },{times:1});
    await compareTo("scale_0");assert.equal(await note.count(),0);assert.ok(await table.isVisible());
    await markedActions("B1 · Move to East barricade (flat route)",null);
    // Exercise display rounding for the largest representable uniform below 1.
    await compare.selectOption("");
    await page.route("**/compare?*",async route=>{
      const data=await(await route.fetch()).json();data.same_draw.uniform=0.9999999999999999;await route.fulfill({json:data});
    },{times:1});
    await compareTo("scale_0");assert.match(await note.innerText(),/≈1\.000000, below 1/);
    assert.equal(await note.getAttribute("title"),"Exact random draw 0.9999999999999999");
    await compare.selectOption("");let release,seen;
    const gate=new Promise(r=>{release=r}),started=new Promise(r=>{seen=r});
    await page.route("**/compare?*",async route=>{
      const response=await route.fetch();seen();await gate;await route.fulfill({response}).catch(()=>{});
    },{times:1});
    await compare.selectOption("scale_0");await started;
    await page.locator("#decision-position").fill("1");await compareTo("scale_75");release();
    assert.ok((await note.innerText()).includes("Veteran ×0.75 would play"));await at(1);
    await start("scale_100",1,6);const forced=await compareTo("scale_0");
    assert.equal(forced.status,"forced");assert.equal(forced.uniform,null);
    await markedActions("B2 · Hold position","B2 · Hold position");
    assert.match(await note.innerText(),/B2 · Hold position.*B2 · Hold position.*No random draw was needed/);
    if(legacy){
      await page.getByLabel("Open replay").setInputFiles({name:"old.json",mimeType:"application/json",buffer:await fs.readFile(legacy)});await at(0);
      await page.locator("#decision-position").fill("1");await page.locator("#decisions > summary").click();
      assert.ok(await compare.isHidden());assert.equal(await note.count(),0);
    }
    console.log("Verified both native uniforms at seeds 11 and 1024, historical/conditional labels, forced/no-data, archive, one compare request, and stale scrub response.");
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
