// scripts/browser_check.py --lineup tiers web/tests/review-elimination.cjs
const assert = require("node:assert/strict");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");
const base = process.argv[2];

async function run() {
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try {
    const page = await browser.newPage({viewport:{width:1280,height:720},hasTouch:true,reducedMotion:"reduce"});
    const review = page.locator("#review-elimination"), result = page.locator("#result");
    const save = page.locator("#replay"), downloads = [];
    page.on("download",download => downloads.push(download));
    const requests = [];
    page.on("request",r => requests.push(r.url()));
    const at = n => page.waitForFunction(i => document.querySelector("#count").textContent === String(i),n);

    async function finish(seed,side,total) {
      await page.goto(new URL("/?"+new URLSearchParams({opponent:"veteran",seed,reference_side:side}),base).href);
      await page.getByRole("button",{name:"Start & step"}).click();
      await at(1);
      const replay = new URL(await page.locator("#replay").getAttribute("href"),base).href;
      for (let i=1;i<total-1;i++) assert.ok((await page.request.post(replay.replace(/replay$/,"step"),{data:{after:i}})).ok());
      await page.reload();
      await at(total-1);
      await page.locator("#present").click();
      assert.ok(await review.isHidden());
      assert.ok(await save.isHidden());
      await page.locator("#step").click();
      await at(total);
      return replay;
    }
    const replay = await finish("84598063490963",1,80);
    const archive = await (await page.request.get(replay)).body();
    async function checkReview() {
      assert.equal(await result.innerText(),"Veteran wins");
      await review.waitFor({timeout:4000});
      assert.equal(await review.innerText(),"Review B1’s removal · #78");
      const before = requests.length;
      await review.focus();
      await page.keyboard.press("Enter");
      await at(78);
      assert.ok(await save.isHidden());
      assert.ok(await result.isHidden());
      assert.match(await page.locator("#round-stakes").innerText(),/Reference has no fighters on the board\. The result is decided at round end\./);
      assert.match(await page.locator("#caption").innerText(),/B1 lost their last Toughness point/);
      assert.equal(await review.innerText(),"Return to result");
      assert.ok(await review.evaluate(el=>el===document.activeElement));
      await review.click();
      await at(80);
      assert.match(await page.locator("#caption").innerText(),/A2 holds position/);
      assert.equal(await result.innerText(),"Veteran wins");
      assert.ok(await page.locator("#round-stakes").isHidden());
      assert.ok(await page.locator("body.presenting").isVisible());
      assert.equal(requests.length,before);
    }
    await checkReview();
    assert.ok(await save.isVisible(),"Presenter should offer Save replay at the live result");
    assert.ok(await page.locator('label[for="replay-file"]').isHidden());
    assert.ok(await page.locator("#decision-link").isHidden());
    await page.setViewportSize({width:390,height:844});
    await checkReview();
    for (const el of [review,result,page.locator("#next-fight"),page.locator("#caption"),save]) {
      const rect = await el.boundingBox();
      assert.ok(rect && rect.y>=0 && rect.y+rect.height<=845 && rect.x>=0 && rect.x+rect.width<=391);
    }
    assert.deepEqual(await (await page.request.get(replay)).body(),archive);
    assert.equal(downloads.length,0,"Finishing or reviewing a fight must not start a download");
    const downloaded = page.waitForEvent("download");
    await save.tap();
    const stream = await (await downloaded).createReadStream();
    const chunks = [];
    for await (const chunk of stream) chunks.push(chunk);
    assert.deepEqual(Buffer.concat(chunks),archive);
    assert.ok(await page.locator("body.presenting").isVisible());
    assert.equal(downloads.length,1);
    const started = page.waitForResponse(r=>r.url()===new URL("/api/matches",base).href && r.status()===201);
    await page.locator("#next-fight").tap();
    const fresh = await (await started).json();
    assert.equal(fresh.opponent,"rookie");assert.equal(fresh.reference_side,1);
    assert.notEqual(String(fresh.seed),"84598063490963");
    await review.waitFor({state:"hidden"});
    assert.ok(await save.isHidden());
    await page.locator("#present").tap();
    await page.getByLabel("Open replay").setInputFiles({name:"finished.json",mimeType:"application/json",buffer:archive});
    await page.waitForFunction(()=>document.querySelector("#mode").textContent==="Saved replay");
    await page.locator("#decision-position").fill("80");
    await page.locator("#present").click();
    await checkReview();
    assert.ok(await save.isHidden(),"An imported recording has no live replay download");
    await page.locator("#present").click();
    // A legacy response with no recorded removal cannot identify the relevant decision reliably.
    await page.route("**/api/replays/inspect",async route=>{
      const response=await route.fetch(),data=await response.json();
      delete data.decisions[77].event.removed;
      await route.fulfill({json:data});
    },{times:1});
    await page.getByLabel("Open replay").setInputFiles({name:"older.json",mimeType:"application/json",buffer:archive});
    await at(0);
    await page.locator("#decision-position").fill("80");
    await page.locator("#present").click();
    assert.ok(await review.isHidden());
    await finish(0,0,62);assert.ok(await review.isHidden());assert.match(await page.locator("#caption").innerText(),/out of action/);
    await finish(2,0,85);assert.equal(await review.innerText(),"Review A1’s removal · #49");assert.match(await result.innerText(),/Draw/);
    console.log("Verified review, explicit Presenter replay download, mobile controls, new fights, imported recordings and draws.");
  } finally { await browser.close(); }
}
run().catch(error=>{console.error(error);process.exitCode=1});
