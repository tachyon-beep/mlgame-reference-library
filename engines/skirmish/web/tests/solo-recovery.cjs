// scripts/browser_check.py --lineup tiers web/tests/solo-recovery.cjs
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const base=process.argv[2];
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({viewport:{width:1280,height:720},reducedMotion:"reduce"});
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    const dice=page.locator("#caption-dice"),slider=page.getByRole("slider",{name:/Decision/});
    async function reach(seed,n){
      await page.goto(new URL("/?"+new URLSearchParams({opponent:"veteran",seed,reference_side:0}),base).href);
      await page.getByRole("button",{name:"Start & step"}).click();await at(1);
      const replay=new URL(await page.locator("#replay").getAttribute("href"),base).href;
      for(let i=1;i<n;i++)assert.ok((await page.request.post(replay.replace(/replay$/,"step"),{data:{after:i}})).ok());
      await page.reload();await at(n);return replay;
    }
    const replay=await reach(230765559408366,64);
    assert.match(await page.locator("#next-actor").innerText(),/Next recovery/);assert.equal(await dice.innerText(),"");
    await page.locator("#present").click();await page.locator("#step").click();await at(65);
    assert.equal(await dice.innerText(),"Required recovery roll · 6.");assert.equal(await page.locator("#result").innerText(),"Veteran wins");
    const bytes=await(await page.request.get(replay)).body(),raw=JSON.parse(bytes);
    assert.deepEqual(raw.decisions[64].event.injuries[0].rolls,[6]);assert.equal(raw.decisions[64].event.injuries[0].helper,null);
    await page.keyboard.press("Escape");
    await page.route(replay.replace(/\/replay$/,""),async route=>{
      const response=await route.fetch(),record=await response.json();record.decisions[64].event.injuries[0].rolls=[];
      await route.fulfill({json:record});
    },{times:1});
    await page.reload();await at(65);assert.equal(await dice.innerText(),"");
    await page.getByLabel("Open replay").setInputFiles({name:"same-fight.json",mimeType:"application/json",buffer:bytes});await at(0);
    for(const [n,text] of [[58,"Required recovery roll · 3."],[61,"Required recovery roll · 3."],[64,""],[65,"Required recovery roll · 6."]]){
      await slider.fill(String(n));assert.equal(await dice.innerText(),text);
    }
    await page.setViewportSize({width:390,height:844});await page.locator("#present").click();assert.ok(await dice.isVisible());
    const box=await dice.boundingBox();assert.ok(box&&box.x>=0&&box.y>=0&&box.x+box.width<=390&&box.y+box.height<=845);
    await page.keyboard.press("Escape");await reach(6,34);assert.equal(await dice.innerText(),"Recovery options 2 (flesh wound) or 6 (out of action).");
    console.log("Confirmed solo recovery rolls 3, 3 and terminal 6 in live and imported play; no roll before recovery, when missing, or in place of an assisted offer.");
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
