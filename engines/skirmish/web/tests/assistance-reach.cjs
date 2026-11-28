// scripts/browser_check.py --lineup scales web/tests/assistance-reach.cjs [Workshop replay]
// Generate optional fixture: demo.py --lineup scales --play scale_25 --seed 12 --arena workshop-v2-2 --output workshop.json
const assert=require("node:assert/strict");
const fs=require("node:fs/promises");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const [base,workshop]=process.argv.slice(2);
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({hasTouch:true,reducedMotion:"reduce",viewport:{width:390,height:844}});
    const cue=page.locator("#caption-alternatives"),slider=page.locator("#decision-position");
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    async function open(seed,side,n){
      await page.goto(new URL("/?"+new URLSearchParams({opponent:"scale_25",seed,reference_side:side}),base).href);
      await page.getByRole("button",{name:"Start & step"}).click();await at(1);
      const url=new URL(await page.locator("#replay").getAttribute("href"),base).href;
      for(let i=1;i<n-1;i++)assert.ok((await page.request.post(url.replace(/replay$/,"step"),{data:{after:i}})).ok());
      await page.reload();await at(n-1);await page.locator("#step").click();await at(n);return url;
    }
    const replay=await open(32452160275897,1,47),expected="A2 is now in range to help A1 at recovery.";
    assert.equal(await cue.innerText(),expected);
    await page.locator("#present").tap();
    for(const el of [cue,page.locator("#step")]){
      const box=await el.boundingBox();assert.ok(box&&box.y>=0&&box.y+box.height<=845&&box.x>=0&&box.x+box.width<=391);
    }
    await page.locator("#present").tap();
    for(let n=48;n<=57;n++){
      await page.locator("#step").click();await at(n);
      assert.doesNotMatch(await cue.innerText(),/in range to help/);
    }
    const bytes=await(await page.request.get(replay)).body();
    async function importReplay(buffer){
      const response=page.waitForResponse(r=>r.url().endsWith("/api/replays/inspect"));
      await page.getByLabel("Open replay").setInputFiles({name:"aid.json",mimeType:"application/json",buffer});
      assert.ok((await response).ok());await at(0);
    }
    await importReplay(bytes);await slider.fill("46");assert.doesNotMatch(await cue.innerText(),/in range to help/);
    await slider.fill("47");assert.equal(await cue.innerText(),expected);
    for(const damage of ["old rules","missing height","already down","unconfirmed injury","same station"]){
      await page.route("**/api/replays/inspect",async route=>{
        const doc=await(await route.fetch()).json(),before=doc.decisions[45].state,after=doc.decisions[46].state;
        if(damage==="old rules")before.rules_version=after.rules_version=2;
        if(damage==="missing height")delete doc.initial.nodes.find(n=>n.id==="quay").z;
        if(damage==="already down")before.fighters[1].pinned=true;
        if(damage==="unconfirmed injury")delete before.fighters[0].seriously_injured;
        if(damage==="same station")before.fighters[0].node=after.fighters[0].node="west";
        await route.fulfill({json:doc});
      },{times:1});
      await importReplay(bytes);await slider.fill("47");assert.doesNotMatch(await cue.innerText(),/in range to help/,damage);
    }
    await open(6,0,25);assert.equal(await cue.innerText(),"B2 is now in range to help B1 at recovery.");
    if(workshop){
      await importReplay(await fs.readFile(workshop));await slider.fill("11");
      assert.match(await page.locator("#caption-action").innerText(),/B1 moves/);
      assert.doesNotMatch(await cue.innerText(),/in range to help/);
    }
    console.log("Verified newly reachable injured allies, different seats, phone, rewind, archive, and absent or incompatible evidence.");
  }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
