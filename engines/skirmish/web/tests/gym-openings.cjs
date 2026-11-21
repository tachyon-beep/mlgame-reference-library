// scripts/browser_check.py --lineup gym web/tests/gym-openings.cjs
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const base=process.argv[2],url=p=>new URL(p,base).href;
const stock="66bd43469221111d4189e47a47a2059a39fad0e74673cce7177aef07b7b15186";
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({viewport:{width:1280,height:720},hasTouch:true,reducedMotion:"reduce"});
    const catalog=await(await page.request.get(url("/api/policies"))).json();
    const starts=[];page.on("request",r=>{if(r.url()===url("/api/matches"))starts.push(r.postDataJSON())});
    await page.goto(base);await page.locator("#fight:enabled").waitFor();
    const picker=page.getByLabel("Opponent policy"),menu=page.locator("#veteran-openings");
    if(catalog.series_identity!==stock){
      assert.ok(await menu.isHidden());assert.equal(await menu.locator("a").count(),0);
      await page.goto(url("/?"+new URLSearchParams({opponent:"trained",seed:269000061,reference_side:0,decision:1,choice:'[3,"move","dock"]',series_identity:stock})));
      await page.waitForFunction(()=>document.querySelector("#error").textContent.includes("installed checkpoints"));
      assert.ok(await page.locator("#fight").isDisabled());assert.equal(starts.length,0);
      console.log("Non-stock Gym catalog hides examples and rejects stock shared links.");return;
    }
    await picker.focus();await page.keyboard.press("Tab");
    assert.ok(await menu.locator("summary").evaluate(el=>el===document.activeElement));
    await page.keyboard.press("Enter");
    const links=menu.locator("a"),hrefs=await links.evaluateAll(a=>a.map(el=>el.href));
    assert.deepEqual(await links.allTextContents(),["Before training","After 3,072 games"]);
    assert.equal(starts.length,0);
    let initial,previous;
    for(const [i,opponent] of ["initial","trained"].entries()){
      const choice=i?[3,"move","dock"]:[3,"hold",null],q=new URL(hrefs[i]).searchParams;
      assert.equal(q.get("series_identity"),stock);assert.equal(q.get("opponent"),opponent);
      assert.equal(q.get("seed"),"269000061");assert.equal(q.get("reference_side"),"0");
      assert.equal(q.get("decision"),"1");assert.deepEqual(JSON.parse(q.get("choice")),choice);
      if(i){
        await page.setViewportSize({width:390,height:844});await links.nth(i).tap();
      }else{
        await page.keyboard.press("Tab");assert.ok(await links.nth(i).evaluate(el=>el===document.activeElement));
        await page.keyboard.press("Enter");
      }
      await page.waitForFunction(h=>location.href===h&&document.querySelector("#mode").textContent==="Paused",hrefs[i]);
      assert.equal(await page.locator("#count").innerText(),"1");
      assert.equal(await page.locator("#caption-action").innerText(),i?"B2 moves to East quay via walk.":"B2 holds position.");
      const save=url(await page.locator("#replay").getAttribute("href"));assert.notEqual(save,previous);previous=save;
      const recorded=await(await page.request.get(save)).json();
      assert.equal(recorded.format,3);assert.equal(recorded.reference_side,0);assert.equal(recorded.decisions.length,1);
      assert.equal(starts.length,i+1);assert.equal(starts[i].opponent,opponent);
      assert.equal(starts[i].series_identity,stock);
      const first={state:recorded.initial,legal:recorded.decisions[0].legal};
      if(i)assert.deepEqual(first,initial);else initial=first;
      assert.ok(await menu.isVisible());assert.equal(await page.locator("#decisions").getAttribute("open"),"");
    }
    const copied=await browser.newPage();await copied.goto(hrefs[0]);
    await copied.getByRole("button",{name:"Play to decision 1"}).waitFor();
    assert.equal(await copied.locator("#count").innerText(),"0");await copied.close();
    await page.goto(base);await page.locator("#fight:enabled").waitFor();await menu.locator("summary").click();
    await page.route(url("/api/policies"),async route=>{
      const data=await(await route.fetch()).json();data.series_identity="different-installed-checkpoints";await route.fulfill({json:data});
    },{times:1});
    await links.first().click();await page.waitForFunction(()=>document.querySelector("#error").textContent.includes("changed"));
    assert.equal(starts.length,2);assert.ok(await page.locator("#fight").isDisabled());assert.ok(await menu.isHidden());
    console.log("Verified one-click stock Gym before/after from same position, keyboard/phone, honest shared links and stale-catalog guard.");
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
