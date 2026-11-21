// scripts/browser_check.py --lineup scales --reference-checkpoint experiments/middle_v5/results/policies.json --reference-key rookie web/tests/player-scoreboard.cjs
// Also exercise --reference-key veteran and the stock scales lineup.
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const base=process.argv[2],seed=15166056097032;
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({hasTouch:true,reducedMotion:"reduce"});
    const note=page.locator("#player-checkpoint"),catalog=await(await page.request.get(new URL("/api/policies",base).href)).json();
    const checkpoint=catalog.reference.checkpoint,key=checkpoint?.key;
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    async function verify(){
      assert.equal(await page.locator("#ref-name").innerText(),"Reference");
      assert.equal(await page.locator("#opp-name").innerText(),"Veteran ×0.5");
      assert.equal(await note.isVisible(),Boolean(key));
      if(key){assert.equal(await note.innerText(),"Model · "+key);assert.equal(await note.getAttribute("title"),key)}
    }
    for(const side of [0,1]){
      await page.goto(new URL("/?"+new URLSearchParams({opponent:"scale_50",seed,reference_side:side}),base).href);
      await page.getByRole("button",{name:"Start & step"}).click();await at(1);
      await verify();
      assert.equal(await page.locator(".scoreboard").evaluate(e=>e.classList.contains("swapped")),Boolean(side));
      for(const [width,height] of [[390,844],[1280,720]]){
        await page.setViewportSize({width,height});await page.locator("#present").tap();await verify();
        if(key){
          const r=await note.boundingBox(),team=await page.locator(".scoreboard .ref").boundingBox();
          assert.ok(r&&r.x>=team.x-1&&r.x+r.width<=team.x+team.width+1&&r.y+r.height<=height&&r.width>0);
          assert.ok((await note.ariaSnapshot()).includes(key));
        }
        await page.keyboard.press("Escape");
      }
      await page.reload();await at(1);await verify();
      await page.locator("#decision-position").fill("0");await verify();
      const url=new URL(await page.locator("#replay").getAttribute("href"),base).href;
      const bytes=await(await page.request.get(url)).body();
      await page.getByLabel("Open replay").setInputFiles({name:"partial.json",mimeType:"application/json",buffer:bytes});
      await page.waitForFunction(()=>document.querySelector("#mode").textContent==="Partial replay");
      assert.ok(await note.isHidden());
      if(key&&side===1){
        // A recently restarted server cannot establish that this new catalog
        // key denotes the model that was verified in the archive.
        await page.route("**/api/policies",async route=>{
          const data=await(await route.fetch()).json();
          data.reference.checkpoint={...data.reference.checkpoint,key:"other-player"};
          await route.fulfill({json:data});
        },{times:1});
        await page.locator("#continue-live").click();await at(1);assert.ok(await note.isHidden());
        await page.reload();await at(1);await verify();
        continue;
      }
      await page.locator("#continue-live").click();await at(1);await verify();
    }
    console.log("Verified player model on both seats, both presenter sizes, refresh, rewind, archive and continuation:",key??"stock");
  }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
