// scripts/browser_check.py --lineup scales web/tests/aim-shot.cjs [v1 replay]
const assert = require("node:assert/strict");
const fs = require("node:fs/promises");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");
const [base,legacy] = process.argv.slice(2);

async function run() {
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try {
    const page = await browser.newPage({viewport:{width:1280,height:720},reducedMotion:"reduce"});
    const at = n => page.waitForFunction(i => document.querySelector("#count").textContent===String(i),n);
    const extra=page.locator("#caption-alternatives"), slider=page.locator("#decision-position");
    const summary=page.locator("#available-actions summary");
    const url = path => new URL(path,base).href;
    const seed="147782336070936";
    await page.goto(url("/?"+new URLSearchParams({opponent:"scale_100",seed,reference_side:0})));
    await page.getByRole("button",{name:"Start & step"}).click();await at(1);
    const replay=url(await page.locator("#replay").getAttribute("href"));
    const started=await (await page.request.get(replay)).json();
    await page.locator("#present").click();
    await summary.click();
    assert.equal(await page.locator("#action-menu").getByRole("button",{name:/shoot/i}).count(),0);
    await page.keyboard.press("Escape");
    const noShot = who => "No legal shot for "+who+" this activation.";
    assert.equal(await extra.innerText(),noShot("A2"));
    assert.equal(started.decisions.length,1);
    assert.deepEqual(await (await page.request.get(replay)).json(),started);
    await page.locator("#step").click();await at(2);
    assert.match(await page.locator("#caption-action").innerText(),/A2 moves/);
    for(let i=2;i<78;i++)assert.ok((await page.request.post(replay.replace(/replay$/,"step"),{data:{after:i}})).ok());
    await page.reload();await at(78);
    await page.locator("#present").click();
    await summary.click();
    await page.locator("#action-menu").getByRole("button",{name:/Shoot B1/}).waitFor();
    await page.keyboard.press("Escape");
    const canShoot="A1 can shoot B1 with the remaining action.";
    assert.equal(await extra.innerText(),canShoot);
    await page.setViewportSize({width:390,height:844});
    const rect=await extra.boundingBox();
    assert.ok(rect&&rect.x>=0&&rect.x+rect.width<=391&&rect.y+rect.height<=845);
    await page.locator("#step").click();await at(79);
    assert.equal(await page.locator("#caption-action").innerText(),"A1 fires an aimed shot at B1: pinned, no wound.");
    const recorded=await (await page.request.get(replay)).body();
    await page.locator("#present").click();
    const frames=[[78,canShoot],[20,noShot("A1")],[13,noShot("B2")],[10,noShot("B1")],[1,noShot("A2")]];
    async function scrub() {
      for(const [index,text] of frames) {await slider.fill(String(index));assert.equal(await extra.innerText(),text);}
    }
    await scrub();
    async function open(raw) {
      const ok=page.waitForResponse(r=>r.url().endsWith("/api/replays/inspect"));
      await page.getByLabel("Open replay").setInputFiles({name:"aim.json",mimeType:"application/json",buffer:raw});
      assert.ok((await ok).ok());await at(0);
    }
    await open(recorded);await scrub();
    await page.route("**/api/replays/inspect",async route=>{
      const response=await route.fetch(),data=await response.json();
      delete data.decisions[1].legal;                           // unknown at #1
      data.decisions[13].legal=[{fighter:0,kind:"hold",target:null}]; // wrong actor at #13
      await route.fulfill({json:data});
    },{times:1});
    await open(recorded);
    for(const n of [1,13]) {await slider.fill(String(n));assert.equal(await extra.innerText(),"");}
    if(legacy){
      const raw=await fs.readFile(legacy);await open(raw);
      for(const n of [1,5,10]) {await slider.fill(String(n));assert.doesNotMatch(await extra.innerText(),/legal shot|remaining action/);}
    }
    console.log("Verified first-action Aim with and without a legal shot, both teams, live head and replay, phone, wrong/missing menu and legacy.");
  } finally {await browser.close();}
}
run().catch(error=>{console.error(error);process.exitCode=1});
