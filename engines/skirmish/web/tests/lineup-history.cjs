// Supply three live URLs: a custom pair, the same opponent with a replaced Reference, and the default tiers.
const assert=require("node:assert/strict");
const {readFile}=require("node:fs/promises");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const [first,replaced,tiers]=process.argv.slice(2);
if(!tiers)throw Error("Pass the original, replacement and published-lineup server URLs.");

async function check(){
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage();
    const get=async url=>(await page.request.get(url)).json();
    const catalogs=await Promise.all([first,replaced,tiers].map(url=>get(url+"/api/policies")));
    const [a,b]=catalogs,guest=a.local_opponent;
    assert.equal(guest,b.local_opponent);
    assert.notEqual(a.reference.checkpoint.model_sha256,b.reference.checkpoint.model_sha256);
    const opponent=a.opponents.find(row=>row.id===guest).checkpoint;

    await page.goto(first+"/series.html");
    await page.selectOption("#opponent-one","regular");
    await page.selectOption("#opponent-two",guest);
    await page.fill("#first-seed","42");await page.fill("#seed-count","1");await page.click("#run");
    const card=page.locator(".game-result").nth(3);await card.waitFor();
    const [exported]=await Promise.all([page.waitForEvent("download"),page.getByRole("button",{name:"Download results"}).click()]);
    const results=JSON.parse(await readFile(await exported.path(),"utf8"));
    assert.deepEqual(results.opponents,["regular",guest]);assert.equal(results.completed_games,4);
    for(const id of ["reference",guest]){
      const p=results.policies[id],source=id==="reference"?a.reference.checkpoint:opponent;
      assert.equal(p.model_sha256,source.model_sha256);assert.equal(p.checkpoint_sha256,source.file_sha256);
      assert.equal(p.file,source.file);assert.equal(p.key,source.key);
    }
    if(process.env.SERIES_EXPORT_PATH)await exported.saveAs(process.env.SERIES_EXPORT_PATH);
    const path=await card.getAttribute("href");
    assert.equal(new URL(path,first).searchParams.get("series_identity"),a.series_identity);
    await page.goto(new URL(path,first).href);
    const launched=page.waitForResponse(r=>r.url().endsWith("/api/matches")&&r.request().method()==="POST");
    await page.click("#step");const answer=await launched;
    assert.equal(answer.request().postDataJSON().series_identity,a.series_identity);
    await page.locator("#replay").waitFor();
    for(let i=1;i<5;i++){
      await page.click("#step");await page.waitForFunction(pos=>document.querySelector("#decision-position").value===String(pos),i+1);
    }
    const replay=await get(new URL(await page.locator("#replay").getAttribute("href"),first).href);
    assert.equal(replay.reference_side,1);
    for(const [n,base] of [first,replaced,tiers].entries()){
      await page.goto(base);
      await page.waitForFunction(()=>!document.querySelector("#opponent").disabled);
      await page.locator("#replay-file").setInputFiles({name:"recorded.json",mimeType:"application/json",buffer:Buffer.from(JSON.stringify(replay))});
      await page.locator("#recorded-models").waitFor();
      assert.equal(await page.locator("#setup-heading").textContent(),"Next match setup");
      assert.equal(await page.locator(".benchmark").isVisible(),false);
      assert.equal(await page.locator("#reference-checkpoint").isVisible(),false);
      for(const [role,seat,hash] of [["reference","east",a.reference.checkpoint.model_sha256],["opponent","west",opponent.model_sha256]]){
        const line=page.locator("#recorded-"+role);
        assert.ok((await line.getAttribute("title")).includes(hash));
        assert.ok((await line.textContent()).includes(seat));
      }
      assert.equal(await page.locator("#continue-live").isVisible(),n===0);
      if(n===0){
        await page.click("#continue-live");await page.locator("#recorded-models").waitFor({state:"hidden"});
        assert.equal(await page.locator("#setup-heading").textContent(),"Match setup");
        assert.equal(await page.locator(".benchmark").isVisible(),true);
      }
    }
    await page.goto(new URL(path,replaced).href);
    await page.locator("#error").filter({hasText:"differ"}).waitFor();
    assert.equal(await page.locator("#fight").isDisabled(),true);assert.equal(await page.locator("#step").isDisabled(),true);
    // Replacing only the server after preview but immediately before launching must also fail.
    await page.goto(new URL(path,first).href);await page.locator("#fight:enabled").waitFor();
    await page.route("**/api/matches",async route=>{
      const response=await route.fetch({url:replaced+"/api/matches"});
      assert.equal(response.status(),409);await route.fulfill({response});
    },{times:1});
    await page.click("#fight");await page.locator("#error").filter({hasText:"different lineup"}).waitFor();
    assert.equal(await page.locator("#fresh-setup").isVisible(),true);assert.equal(await page.locator("#replay").isVisible(),false);
    const manual=new URL(path,replaced);manual.searchParams.delete("series_identity");
    await page.goto(manual.href);await page.locator("#seed-help").filter({hasText:"currently installed lineup"}).waitFor();
    const normal=page.waitForResponse(r=>r.url().endsWith("/api/matches")&&r.request().method()==="POST");
    await page.click("#step");const ordinary=await normal;
    assert.ok(ordinary.ok());assert.equal(ordinary.request().postDataJSON().series_identity,b.series_identity);
    await page.goto(manual.href);
    await page.waitForSelector("#fight:enabled");
    await page.route("**/api/matches",async route=>{
      const reply=await route.fetch({url:first+"/api/matches"});
      await route.fulfill({response:reply});
    },{times:1});
    await page.click("#fight");
    await page.locator("#error").filter({hasText:"lineup changed after setup opened"}).waitFor();
    assert.equal(await page.locator("#replay").isVisible(),false);
    console.log("Historical replay identified both original seats across three lineups. Exact links rejected replaced Reference before and during launch. Unsigned setup links still run.");
  }finally{await browser.close()}
}
check().catch(error=>{console.error(error);process.exitCode=1;});
