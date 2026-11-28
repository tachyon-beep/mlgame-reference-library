// scripts/browser_check.py --lineup scales web/tests/recovery-caption.cjs
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const base=process.argv[2];
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({reducedMotion:"reduce",viewport:{width:1280,height:720}});
    const dice=page.locator("#caption-dice"),slider=page.getByRole("slider",{name:/Decision/});
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    async function through(seed,n,opponent="scale_100"){
      await page.goto(new URL("/?"+new URLSearchParams({opponent,seed}),base).href);
      await page.getByRole("button",{name:"Start & step"}).click();await at(1);
      const url=new URL(await page.locator("#replay").getAttribute("href"),base).href;
      for(let i=1;i<n;i++)assert.ok((await page.request.post(url.replace(/replay$/,"step"),{data:{after:i}})).ok());
      await page.reload();await at(n);return url;
    }
    const staged=await through(218587824812614,38,"scale_50");
    await page.locator("#present").click();
    assert.equal(await page.locator("#caption-action").innerText(),"B1 fires at A2: miss.");
    await page.locator("#available-actions summary").click();
    assert.deepEqual(await page.locator("#action-menu li").allInnerTexts(),["Recover alone"]);
    await page.keyboard.press("Escape");
    await page.locator("#step").click();await at(39);
    assert.equal(await page.locator("#caption-action").innerText(),"A2 recovery: out of action.");
    assert.equal(await dice.innerText(),"Required recovery roll · 6.");
    await page.keyboard.press("Escape");
    const required=await(await page.request.get(staged)).body();
    await page.getByLabel("Open replay").setInputFiles({name:"required.json",mimeType:"application/json",buffer:required});
    await at(0);await slider.fill("39");assert.equal(await dice.innerText(),"Required recovery roll · 6.");
    await slider.fill("38");assert.doesNotMatch(await dice.innerText(),/required/i);
    await page.route("**/api/replays/inspect",async route=>{
      const response=await route.fetch(),data=await response.json();
      delete data.decisions[38].legal;
      await route.fulfill({json:data});
    },{times:1});
    await page.getByLabel("Open replay").setInputFiles({name:"legacy.json",mimeType:"application/json",buffer:required});
    await at(0);await slider.fill("39");assert.equal(await dice.innerText(),"Recovery die 6.");
    // This solo recovery produced the same die and outcome, but A2 was available to help.
    await through(3,31);assert.equal(await dice.innerText(),"Recovery die 6.");
    const replay=await through(6,33);
    assert.equal(await dice.innerText(),"");
    const pending="Recovery options 2 (flesh wound) or 6 (out of action).",kept="Kept 2 (flesh wound) over 6 (out of action).";
    await page.locator("#step").click();await at(34);assert.equal(await dice.innerText(),pending);
    for(const [width,height] of [[1280,720],[390,844]]){
      await page.setViewportSize({width,height});await page.locator("#present").click();
      for(const el of [dice,page.locator("#step")]){
        const box=await el.boundingBox();assert.ok(box&&box.x>=0&&box.y>=0&&box.x+box.width<=width+1&&box.y+box.height<=height+1);
      }
      await page.keyboard.press("Escape");
    }
    await page.locator("#step").click();await at(35);assert.equal(await dice.innerText(),kept);
    const bytes=await(await page.request.get(replay)).body();
    await page.getByLabel("Open replay").setInputFiles({name:"rolls.json",mimeType:"application/json",buffer:bytes});
    await at(0);await slider.fill("35");assert.equal(await dice.innerText(),kept);
    await slider.fill("34");assert.equal(await dice.innerText(),pending);
    await slider.fill("33");assert.equal(await dice.innerText(),"");
    await through(35,56);assert.equal(await dice.innerText(),"Recovery dice 5 and 4 both mean serious injury.");
    await through(48,73);assert.equal(await dice.innerText(),"Recovery dice 2 and 2 both mean flesh wound. A1 lost their last Toughness point (1 → 0).");
    const second=await through(86,72);assert.equal(await dice.innerText(),"Kept 4 (serious injury) over 1 (flesh wound).");
    await page.route(second.replace(/\/replay$/,""),async route=>{
      const response=await route.fetch(),data=await response.json();delete data.decisions[71].event.injuries;
      await route.fulfill({json:data});
    });
    await page.reload();await at(72);assert.equal(await dice.innerText(),"");
    console.log("Verified public, kept, equal-symbol and exhausting recovery dice, no pre-roll or pre-choice disclosure, historical suppression and both projector sizes.");
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
