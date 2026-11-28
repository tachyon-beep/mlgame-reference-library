// Add a long named local opponent (e.g. "LongTrainingCheckpoint" repeated 3 times) for the width check.
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const [base]=process.argv.slice(2);
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({viewport:{width:1280,height:720},reducedMotion:"reduce"});
    const next=page.locator("#next-actor"),slider=page.getByRole("slider",{name:/Decision/});
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    async function start(opponent,seed,side=0){
      await page.goto(new URL("/?"+new URLSearchParams({opponent,seed,reference_side:side}),base).href);
      await page.locator("#fight:enabled").waitFor();assert.ok(await next.isHidden());
      await page.getByRole("button",{name:"Start & step"}).click();await at(1);
      return new URL(await page.locator("#replay").getAttribute("href"),base).href;
    }
    async function through(replay,goal){
      for(let i=1;i<goal;i++)assert.ok((await page.request.post(replay.replace(/replay$/,"step"),{data:{after:i}})).ok());
      await page.reload();await at(goal);
    }
    for(const side of [0,1]){
      await start("regular",216985041207786,side);
      const B=side?"Reference":"Regular",A=side?"Regular":"Reference";
      await slider.fill("0");assert.equal(await next.innerText(),"Next · "+B);
      for(let i=1;i<=5;i++){
        await page.locator("#step").click();await at(i);
        if(i===2)assert.equal(await next.innerText(),"Next · "+A);
        if(i===4)assert.equal(await next.innerText(),"Next · "+B+" · B1");
        if(i===5)assert.equal(await next.innerText(),"Next · "+A+" · A1");
      }
    }
    const live=await start("veteran",122887074044867);
    await through(live,108);
    assert.equal(await next.innerText(),"Next · Reference · A2");
    await page.locator("#step").click();await at(109);assert.ok(await next.isHidden());
    const replay=await(await page.request.get(live)).json();
    assert.ok(replay.decisions[108].legal.length>1);
    await page.getByLabel("Open replay").setInputFiles({name:"study.json",mimeType:"application/json",buffer:Buffer.from(JSON.stringify(replay))});
    await at(0);await slider.fill("108");assert.equal(await next.innerText(),"Next · Reference · A2");
    await slider.fill("58");assert.equal(await next.innerText(),"Next recovery · Reference · A1");
    await slider.fill("109");assert.ok(await next.isHidden());
    await through(await start("veteran",0),16);
    assert.equal(await next.innerText(),"Next recovery die choice · Reference · A1");
    const catalog=await(await page.request.get(new URL("/api/policies",base).href)).json();
    const name=catalog.named_opponents?.find(n=>n.length>=60);
    await start(name||"regular",216985041207786);await slider.fill("0");
    assert.equal(await next.innerText(),"Next · "+(name||"Regular"));
    for(const [width,height] of [[1280,720],[390,844]]){
      await page.setViewportSize({width,height});
      assert.ok(await next.evaluate(el=>el.scrollWidth<=el.clientWidth+1));
      await page.locator("#present").click();
      for(const el of [next,page.locator("#step"),page.locator("#present")]){
        const box=await el.boundingBox();assert.ok(box&&box.x>=0&&box.y>=0&&box.x+box.width<=width+1&&box.y+box.height<=height+1);
      }
      assert.ok(await next.evaluate(el=>el.scrollWidth<=el.clientWidth+1));
      await page.keyboard.press("Escape");
    }
    console.log("Verified prospective turn and recovery cues, both deployments, archives, sole pinned fighter and multiple ready fighters. Name length:",(name||"Regular").length);
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
