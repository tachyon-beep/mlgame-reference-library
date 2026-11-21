// python3 scripts/browser_check.py --lineup scales web/tests/round-priority.cjs
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const base=process.argv[2];
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({viewport:{width:390,height:844},hasTouch:true,reducedMotion:"reduce"});
    const next=page.locator("#next-actor"),slider=page.locator("#decision-position");
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    async function play(opponent,seed,reference_side,n){
      await page.goto(new URL("/?"+new URLSearchParams({opponent,seed,reference_side}),base).href);
      await page.getByRole("button",{name:"Start & step"}).click();await at(1);
      const url=new URL(await page.locator("#replay").getAttribute("href"),base).href;
      for(let i=1;i<n-1;i++)assert.ok((await page.request.post(url.replace(/replay$/,"step"),{data:{after:i}})).ok());
      await page.reload();await at(n-1);await page.locator("#step").click();await at(n);
      return url;
    }
    const replay=await play("scale_0",223232959553753,0,65);
    const ordinary="Round 11 · Reference wins priority 5–1";
    assert.equal(await next.innerText(),ordinary);
    await page.locator("#present").tap();
    for(const el of [next,page.locator("#caption"),page.locator("#step")]){
      const r=await el.boundingBox();assert.ok(r&&r.x>=0&&r.x+r.width<=391&&r.y>=0&&r.y+r.height<=845);
    }
    await page.keyboard.press("Escape");await page.locator("#step").click();await at(66);
    assert.equal(await next.innerText(),"Next · Reference · A2");
    await slider.fill("65");assert.equal(await next.innerText(),ordinary);
    const bytes=await(await page.request.get(replay)).body();
    await page.getByLabel("Open replay").setInputFiles({name:"priority.json",mimeType:"application/json",buffer:bytes});
    await at(0);await slider.fill("65");assert.equal(await next.innerText(),ordinary);
    const tie=await play("scale_25",64205230040840,0,15);
    assert.equal(await next.innerText(),"Round 3 · 4–4 tie passes priority to Veteran ×0.25");
    // Degrade the rendered historical record while leaving the actual game intact.
    for(const damage of ["missing","range","disagree","previous","tie winner"]){
      await page.route(tie.replace(/\/replay$/,""),async route=>{
        const response=await route.fetch(),doc=await response.json(),d=doc.decisions[14];
        if(damage==="missing")delete d.event.priority_rolls;
        if(damage==="range")d.state.priority_rolls=d.event.priority_rolls=[[7,7]];
        if(damage==="disagree")d.event.priority_rolls=[[3,4]];
        if(damage==="previous")delete doc.decisions[13].state.priority;
        if(damage==="tie winner")doc.decisions[13].state.priority=d.state.priority;
        await route.fulfill({json:doc});
      },{times:1});
      await page.reload();await at(15);assert.equal(await next.innerText(),"Next · Veteran ×0.25",damage);
    }
    await play("scale_0",4,1,100);
    assert.match(await page.locator("#caption-action").innerText(),/recovery/);
    assert.equal(await next.innerText(),"Round 16 · Reference wins priority 4–3 · B1");
    console.log("Verified priority rolls and tie transfer on live, imported and rewound games, solitary next fighter, seat swap, recovery and legacy fallbacks.");
  }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
