// scripts/browser_check.py --lineup scales web/tests/presenter-trail.cjs [screenshot prefix]
const assert = require("node:assert/strict");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");
const [base,imagePrefix] = process.argv.slice(2);

async function run() {
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({viewport:{width:1280,height:720},reducedMotion:"reduce",hasTouch:true});
    const picker=page.getByLabel("Movement trail"),trail=page.locator("#trail-summary");
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    const slider=page.locator("#decision-position");
    for(const [policy,width,height,route] of [
      ["Veteran ×0",1280,720,/Last move #1 · East gate → East quay \(flat\)/],
      ["Veteran ×1",390,844,/Last move #2 · East quay → East barricade \(flat\)/]
    ]){
      await page.goto(base);await page.setViewportSize({width,height});
      await page.locator("#veteran-openings summary").click();
      await page.getByRole("link",{name:policy,exact:true}).click();await at(1);
      await picker.selectOption({label:"B1"});
      for(let i=2;i<=9;i++){await page.locator("#step").click();await at(i);}
      assert.match(await trail.innerText(),route);
      assert.match(await trail.innerText(),/flat [1-2]/);
      await page.locator("#present").click();
      if(imagePrefix)await page.screenshot({path:imagePrefix+"-"+width+".png"});
      assert.ok(await trail.isVisible(),"Selected B1's last route should be visible several other actions later");
      assert.match(await trail.innerText(),route);
      assert.match(await trail.innerText(),/flat [1-2]/,"Presenter includes route totals");
      assert.match(await page.locator("#caption-action").innerText(),/A1 moves to West platform via stairs/);
      for(const el of [trail,picker,page.locator("#step")]){
        const rect=await el.boundingBox();assert.ok(rect&&rect.y>=0&&rect.y+rect.height<=height+1&&rect.x>=0&&rect.x+rect.width<=width+1);
      }
      await picker.selectOption("");assert.ok(await trail.isHidden());
      await picker.selectOption({label:"B1"});
      await page.locator("#present").click();
      await slider.fill("1");await page.locator("#present").click();
      assert.match(await trail.innerText(),/Last move #1 · East gate → East quay/);
      await page.locator("#present").click();await slider.fill("0");await page.locator("#present").click();
      assert.match(await trail.innerText(),/B1 at East gate · No moves yet/);
    }
    await page.goto(new URL("/?opponent=scale_100&seed=214509448395904",base).href);
    await page.getByRole("button",{name:"Start & step"}).click();await at(1);
    await picker.selectOption({label:"B1"});await page.locator("#present").click();
    for(let i=2;i<=5;i++){await page.locator("#step").click();await at(i);}
    assert.match(await trail.innerText(),/Last move #2 · East stairwell → East platform \(stairs\)/);
    assert.match(await page.locator("#caption-action").innerText(),/B2 takes aim/);
    await page.goto(new URL("/?opponent=scale_100&seed=4",base).href);
    await page.getByRole("button",{name:"Start & step"}).click();await at(1);
    const replay=new URL(await page.locator("#replay").getAttribute("href"),base).href;
    for(let i=1;i<72;i++)assert.ok((await page.request.post(replay.replace(/replay$/,"step"),{data:{after:i}})).ok());
    await page.reload();await at(72);
    await picker.selectOption({label:"B1"});await page.locator("#present").click();
    assert.match(await trail.innerText(),/B1 out of action · flat 3 · stairs 1 \| Last (?:move|crawl)/);
    // A1 has crossed the gate/stairwell edge three times, including a return.
    await picker.selectOption({label:"A1"});
    assert.match(await trail.innerText(),/A1 pinned · flat 7 · stairs 1 · ladder 1 \| Last crawl #61/);
    const fits=await trail.evaluate(el=>el.scrollWidth<=el.clientWidth+1&&el.scrollHeight<=el.clientHeight+1);
    assert.ok(fits,"The full route summary wraps inside the 390px presenter");
    await picker.selectOption({label:"B1"});
    await page.locator("#present").click();await slider.fill("71");
    assert.doesNotMatch(await trail.innerText(),/out of action/);
    await picker.selectOption({label:"A2"});
    for(const [decision,label] of [[55,"A2 out of action"],[54,"A2 seriously injured"],[52,"A2"]]){
      await slider.fill(String(decision));
      assert.equal((await trail.innerText()).split(" · ")[0],label);
    }
    console.log("Both live prediction presets retain their selected fighter’s last route in Presenter; Off, rewind and removal verified on phone and desktop.");
  }finally{await browser.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1});
