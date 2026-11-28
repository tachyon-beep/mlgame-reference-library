// Run with scripts/browser_check.py --lineup gym web/tests/gym.cjs <replay path>.
// Repeat with --lineup tiers and the same path to check a cross-lineup import.
const assert=require("node:assert/strict");
const fs=require("node:fs");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const [base,archive,dependencyCheck]=process.argv.slice(2);
if(!archive)throw new Error("Provide a temporary replay path for the two lineup checks.");
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({viewport:{width:1250,height:920},reducedMotion:"reduce"});
    const errors=[];page.on("pageerror",e=>errors.push(e.message));
    const url=path=>new URL(path,base).href;
    const cat=await(await page.request.get(url("/api/policies"))).json();
    const stage=id=>cat.opponents.find(o=>o.id===id);
    const seed=269000061;
    await page.goto(url("/?opponent=trained&seed="+seed));await page.waitForSelector("#fight:enabled");
    const gym=cat.lineup==="gym";
    const at=async(mode,n)=>page.waitForFunction(([s,i])=>document.querySelector("#mode").textContent===s&&Number(document.querySelector("#count").textContent)===i,[mode,n]);
    if(gym){
      assert.equal(cat.study.replica_seed,516101);
      assert.match(await page.locator("#learner-provenance").textContent(),/Gymnasium learner after 3,072 training games/);
      assert.equal(await page.getByLabel("Opponent policy").inputValue(),"trained");
      async function benchmark(id){
        await page.getByLabel("Opponent policy").selectOption(id);
        const row=stage(id);
        assert.equal(row.games,384);
        assert.match(await page.locator("#sample").textContent(),/384 held-out games on 16 layouts/);
        const counts=await page.locator(".records span").allTextContents();
        assert.deepEqual(counts,[row.losses+" W",row.draws+" D",row.wins+" L"]);
        assert.match(await page.locator("#learner-provenance").textContent(),/replica 516101/);
      }
      await benchmark("initial");assert.match(await page.locator("#learner-provenance").textContent(),/before training/);
      await benchmark("trained");await page.locator("#fight").click();await page.getByRole("button",{name:"Pause",exact:true}).click();
      await page.getByLabel("Movement trail").selectOption({label:"B2"});
      const reply=page.waitForResponse(r=>r.url().endsWith("/step"));await page.locator("#step").click();await at("Paused",1);
      const decision=await(await reply).json();assert.equal(decision.event.team,1);
      await page.locator("#decisions summary").click();
      assert.match(await page.locator(".choice-heading").textContent(),new RegExp(stage("trained").label));
      assert.equal(await page.locator(".choices-list li").count(),decision.legal.length);
      const chance=decision.choices.filter(c=>c.probability>0);
      assert.ok(chance.length>1);assert.ok(Math.abs(chance.reduce((sum,c)=>sum+c.probability,0)-1)<1e-9);
      const compare=page.waitForResponse(r=>r.url().includes("/compare?policy=initial"));
      await page.getByLabel("Compare policies here").selectOption("initial");
      const alternate=await(await compare).json();
      await page.locator(".policy-table").waitFor();
      assert.deepEqual(await page.locator(".policy-table thead th").allTextContents(),["Action",stage("trained").label,stage("initial").label]);
      assert.equal(await page.locator(".policy-table .selected-action").count(),1);
      assert.ok(alternate.choices.some((item,i)=>Math.abs(item.probability-decision.choices[i].probability)>1e-6));
      assert.equal(await page.locator("#count").textContent(),"1");
      if(process.env.GYM_SCREENSHOT)await page.screenshot({path:process.env.GYM_SCREENSHOT,fullPage:true});
      await page.locator("#step").click();await at("Paused",2);
      assert.match(await page.locator("#trail-summary").textContent(),/B2 · flat 1/);
      const downloaded=page.waitForEvent("download");await page.getByRole("link",{name:/Save replay/}).click();
      await(await downloaded).saveAs(archive);
    }else{
      assert.doesNotMatch(await page.locator("#learner-provenance").innerText(),/Gymnasium learner/);
      assert.ok(stage("rookie")&&stage("veteran"));
    }
    const doc=JSON.parse(fs.readFileSync(archive));assert.equal(doc.format,3);assert.equal(doc.opponent,"trained");
    await page.getByLabel("Open replay").setInputFiles(archive);
    if(dependencyCheck==="without-numpy"){
      await page.getByRole("status").filter({hasText:/NumPy/i}).waitFor();
      assert.ok(await page.locator("#fight").isEnabled());assert.deepEqual(errors,[]);
      console.log("Viewer displayed the optional NumPy dependency for an incoming network replay and left Fight available.");
      return;
    }
    await at("Partial replay",0);
    assert.equal(await page.locator("#opp-name").textContent(),gym?stage("trained").label:"Trained weights");
    await page.getByRole("slider",{name:/Decision/}).fill("1");await at("Partial replay",1);
    await page.locator("#decisions summary").click();
    assert.equal(await page.locator(".choices-list li").count(),doc.decisions[0].legal.length);
    const comparison=page.getByLabel("Compare policies here");
    assert.ok(await comparison.isVisible());
    const installed=gym?"initial":"rookie";
    await comparison.selectOption(installed);await page.locator(".policy-table").waitFor();
    assert.match(await page.locator(".policy-table th").nth(1).textContent(),/^Recorded /);
    assert.equal(await page.locator(".policy-table th").nth(2).textContent(),"Installed "+stage(installed).label);
    if(gym){
      await page.getByRole("link",{name:"Match series"}).click();
      await page.waitForSelector("#run:enabled");assert.match(await page.locator(".series-intro").textContent(),/3,072 training games/);
      await page.getByLabel("Starting seed").fill(String(seed));await page.getByLabel("Number of seeds").fill("1");
      const fixtureReply=page.waitForResponse(r=>r.url().endsWith("/api/series/fixture"));
      await page.getByRole("button",{name:"Run series"}).click();
      const fixture=await(await fixtureReply).json();await page.getByRole("button",{name:"Complete"}).waitFor();
      const links=page.locator(".game-result");assert.equal(await links.count(),4);
      for(const [i,game] of fixture.games.entries()){
        const params=new URL(await links.nth(i).getAttribute("href"),base).searchParams;
        assert.equal(params.get("opponent"),game.opponent);assert.equal(params.get("seed"),String(seed));assert.equal(params.get("reference_side"),String(game.reference_side));
      }
      const idx=fixture.games.findIndex(g=>g.opponent==="initial"&&g.reference_side===1);
      const launched=page.waitForEvent("popup");await links.nth(idx).click();
      const live=await launched;await live.getByRole("button",{name:"Fight",exact:true}).click();await live.getByRole("button",{name:"Pause",exact:true}).click();
      assert.equal(await live.locator("#opp-name").textContent(),stage("initial").label);assert.ok(await live.locator("#deploy-note").isVisible());
      const href=await live.locator("#replay").getAttribute("href"),route=href.replace(/\/replay$/,"");
      let done,count=0;
      do{const r=await(await live.request.post(url(route+"/step"),{data:{after:count++}})).json();done=r.state}while(!done.done);
      const game=fixture.games[idx];
      assert.equal(count,game.decisions);assert.equal(done.round,game.rounds);
      assert.equal(done.winner===null?null:done.winner===1?"reference":"opponent",game.winner);
    }
    assert.deepEqual(errors,[]);
    console.log(gym?"Gym viewer passed: per-replica benchmark, trained-vs-initial decision, portable replay, trails, four seat links and exact learning-control rerun.":"Tiers viewer verified a real format-3 Gym learner replay with a readable guest label and policy probabilities.");
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
