// scripts/browser_check.py --lineup scales web/tests/last-toughness.cjs
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const base=process.argv[2];
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({reducedMotion:"reduce",hasTouch:true,viewport:{width:1280,height:720}});
    const dice=page.locator("#caption-dice"),slider=page.getByRole("slider",{name:/Decision/});
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    const noExplanation=async()=>assert.doesNotMatch(await dice.innerText(),/Toughness/);
    async function through(seed,n,opponent="scale_100",side=0){
      await page.goto(new URL("/?"+new URLSearchParams({opponent,seed,reference_side:side}),base).href);
      await page.getByRole("button",{name:"Start & step"}).click();await at(1);
      const url=new URL(await page.locator("#replay").getAttribute("href"),base).href;
      for(let i=1;i<n-1;i++)assert.ok((await page.request.post(url.replace(/replay$/,"step"),{data:{after:i}})).ok());
      await page.reload();await at(n-1);await page.locator("#step").click();await at(n);return url;
    }
    const replay=await through(29733646757638,49);
    const expected="A1 lost their last Toughness point (1 → 0).";
    assert.match(await dice.innerText(),/Hit roll 4.*Wound roll 3 .* · Injury die 1\./);
    assert.ok((await dice.innerText()).includes(expected));
    assert.match(await dice.innerText(),/Ammo check 1/);
    for(const [width,height] of [[1280,720],[390,844]]){
      await page.setViewportSize({width,height});await page.locator("#present").click();
      for(const el of [dice,page.locator("#step")]){
        const box=await el.boundingBox();assert.ok(box&&box.x>=0&&box.y>=0&&box.x+box.width<=width+1&&box.y+box.height<=height+1);
      }
      await page.keyboard.press("Escape");
    }
    const bytes=await(await page.request.get(replay)).body();
    await page.getByLabel("Open replay").setInputFiles({name:"injury.json",mimeType:"application/json",buffer:bytes});
    await at(0);await slider.fill("49");assert.ok((await dice.innerText()).includes(expected));
    for(const n of [29,32,39,47]){await slider.fill(String(n));await noExplanation()}
    await through(0,62);await noExplanation();await slider.fill("39");await noExplanation();
    const recovery=await through(1,83);assert.equal(await dice.innerText(),"Required recovery roll · 2. A2 lost their last Toughness point (1 → 0).");
    await page.route(recovery.replace(/\/replay$/,""),async route=>{
      const response=await route.fetch(),data=await response.json();
      delete data.decisions[82].event.injuries[0].toughness_before;
      await route.fulfill({json:data});
    });
    await page.reload();await at(83);await noExplanation();
    const blindShot=await through(126993041228380,78);
    assert.equal(await dice.innerText(),"Hit roll 5 (needs 5+) · Wound roll 6 (needs 4+) · Injury die 5.");
    await slider.fill("17");assert.match(await dice.innerText(),/Injury die 1\./);
    await slider.fill("33");assert.doesNotMatch(await dice.innerText(),/Injury die/);
    await slider.fill("77");assert.equal(await dice.innerText(),"Required recovery roll · 6.");
    await page.route(blindShot.replace(/\/replay$/,""),async route=>{
      const response=await route.fetch(),data=await response.json();
      delete data.decisions[77].event.injuries;
      await route.fulfill({json:data});
    });
    await page.reload();await at(78);
    assert.equal(await dice.innerText(),"Hit roll 5 (needs 5+) · Wound roll 6 (needs 4+).");
    const last=await through(223232959553753,65,"scale_0");
    const veteran="Veteran ×0’s last fighter, B1, has 1 Toughness. One more flesh wound takes B1 out.";
    assert.ok((await dice.innerText()).includes(veteran),await dice.innerText());
    await page.setViewportSize({width:390,height:844});await page.locator("#present").tap();
    for(const el of [dice,page.locator("#step")]){
      const box=await el.boundingBox();assert.ok(box&&box.y>=0&&box.y+box.height<=845&&box.x>=0&&box.x+box.width<=391);
    }
    await page.keyboard.press("Escape");
    const partial=await(await page.request.get(last)).body();
    await page.getByLabel("Open replay").setInputFiles({name:"last-fighter.json",mimeType:"application/json",buffer:partial});
    await at(0);await slider.fill("65");assert.ok((await dice.innerText()).includes(veteran));
    await slider.fill("50");assert.doesNotMatch(await dice.innerText(),/One more flesh wound/);
    await through(196034496147884,86,"scale_75");
    assert.match(await dice.innerText(),/Recovery|recovery/);
    assert.match(await dice.innerText(),/Reference’s last fighter, A2, has 1 Toughness/);
    await through(105,99,"scale_0",1);
    assert.match(await dice.innerText(),/Reference’s last fighter, B1, has 1 Toughness/);
    await through(7,64,"scale_0",1);assert.doesNotMatch(await dice.innerText(),/One more flesh wound/);
    console.log("Verified last Toughness point for shot and recovery, suppressed for nonfatal, direct and incomplete records, including imported playhead and both presenter sizes.");
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
