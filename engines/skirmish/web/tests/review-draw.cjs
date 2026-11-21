// python3 scripts/browser_check.py --lineup scales web/tests/review-draw.cjs
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const base=process.argv[2];
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({viewport:{width:390,height:844},hasTouch:true,reducedMotion:"reduce"});
    const review=page.locator("#review-elimination"),result=page.locator("#result"),slider=page.locator("#decision-position");
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    const steps=[];
    page.on("request",r=>{if(r.url().endsWith("/step"))steps.push(r.url())});
    async function finish(opponent,seed,total){
      await page.goto(new URL("/?"+new URLSearchParams({opponent,seed}),base).href);
      await page.getByRole("button",{name:"Start & step"}).click();await at(1);
      const url=new URL(await page.locator("#replay").getAttribute("href"),base).href;
      for(let i=1;i<total-1;i++)assert.ok((await page.request.post(url.replace(/replay$/,"step"),{data:{after:i}})).ok());
      await page.reload();await at(total-1);await page.locator("#present").click();
      assert.ok(await review.isHidden());await page.locator("#step").click();await at(total);
      assert.equal(await result.innerText(),"Draw · round limit");
      return url;
    }
    async function roundTrip(name,index,total){
      assert.equal(await review.innerText(),"Review "+name+"’s removal · #"+index);
      const before=steps.length;
      for(const item of [review,result,page.locator("#next-fight")]){
        if(await item.isHidden())continue;
        const r=await item.boundingBox();
        assert.ok(r&&r.x>=0&&r.y>=0&&r.x+r.width<=391&&r.y+r.height<=845);
      }
      await review.tap();await at(index);
      assert.equal(await review.innerText(),"Return to result");
      assert.match(await page.locator("#caption-action").innerText(),new RegExp(name));
      await review.focus();await page.keyboard.press("Enter");await at(total);
      assert.equal(await result.innerText(),"Draw · round limit");assert.equal(steps.length,before);
    }

    for(const [opponent,seed,total,name,index] of [
      ["scale_0",223232959553753,109,"B2",39],["scale_25",15256443958928,111,"A1",63],
      ["scale_50",271109431921298,100,"B2",42],["scale_0",0,93,"B1",66]
    ]){
      const replay=await finish(opponent,seed,total);
      await roundTrip(name,index,total);
      if(seed===271109431921298){
        const bytes=await(await page.request.get(replay)).body();
        await page.keyboard.press("Escape");
        async function load(){
          await page.getByLabel("Open replay").setInputFiles({name:"draw.json",mimeType:"application/json",buffer:bytes});
          await at(0);await slider.fill(String(total));await page.locator("#present").click();
        }
        await load();await roundTrip(name,index,total);await review.tap();await at(index);
        await page.keyboard.press("Escape");await slider.fill(String(index-1));await page.locator("#present").click();
        assert.ok(await review.isHidden());await page.keyboard.press("Escape");
        for(const damage of ["wrong fighter","already absent","missing roster mate","unconfirmed round"]){
          await page.route("**/api/replays/inspect",async route=>{
            const doc=await(await route.fetch()).json(),d=doc.decisions[index-1];
            if(damage==="wrong fighter")d.event.removed=0;
            if(damage==="already absent")doc.decisions[index-2].state.fighters[3].alive=false;
            if(damage==="missing roster mate")d.state.fighters.pop();
            if(damage==="unconfirmed round")doc.decisions[total-1].state.round=1;
            await route.fulfill({json:doc});
          },{times:1});
          await load();assert.ok(await review.isHidden(),damage);await page.keyboard.press("Escape");
        }
      }
    }
    for(const [seed,total] of [[21,116],[167,125]]){
      await finish("scale_0",seed,total);assert.ok(await review.isHidden());
    }
    console.log("Verified the three live projector draws, latest of two sides’ losses, archive return, rewind, phone, no losses, terminal-only loss, and inconsistent evidence.");
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
