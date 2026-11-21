// scripts/browser_check.py --lineup tiers web/tests/prone-menu.cjs
const assert = require("node:assert/strict");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");
const base = process.argv[2];

async function run() {
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try {
    const page = await browser.newPage({viewport:{width:1280,height:720},reducedMotion:"reduce",hasTouch:true});
    const at = n => page.waitForFunction(i => document.querySelector("#count").textContent === String(i), n);
    const menu = page.locator("#available-actions"), summary = menu.locator("summary");
    const group = name => menu.locator("section").filter({has:page.getByRole("heading",{name,exact:true})});
    const slider = page.locator("#decision-position");
    const traffic = [];
    page.on("request", r => traffic.push(r.url()));

    async function reach(opponent,seed,n) {
      await page.goto(new URL("/?" + new URLSearchParams({opponent,seed}),base).href);
      await page.getByRole("button",{name:"Start & step"}).click();
      await at(1);
      const replay = new URL(await page.locator("#replay").getAttribute("href"),base).href;
      for (let i=1;i<n;i++) assert.ok((await page.request.post(replay.replace(/replay$/,"step"),{data:{after:i}})).ok());
      await page.reload();
      await at(n);
      return replay;
    }
    const replay = await reach("regular","207238711049233",22);
    await page.locator("#present").click();
    await summary.focus();
    await page.keyboard.press("Enter");
    await group("A1").getByText("Recover alone").waitFor();
    assert.doesNotMatch(await group("A1").innerText(),/both actions|one action|may hold/i);
    await page.keyboard.press("Escape");
    await page.locator("#step").click();
    await at(23);

    // Read on native opening in the same task, before its queued toggle event can repair stale markup.
    const before = traffic.length;
    const firstPaint = await menu.evaluate(el => {
      el.querySelector("summary").click();
      return el.querySelector("#action-menu").innerText;
    });
    assert.doesNotMatch(firstPaint,/Recover alone/);
    assert.match(firstPaint,/Crawl/);
    async function verifySerious() {
      const actor = await group("A1").innerText();
      assert.match(actor,/Seriously injured\. May hold or crawl\. Crawl uses both actions\./);
      assert.doesNotMatch(actor,/stand up|blind fire/i);
      assert.doesNotMatch(await group("A2").innerText(),/both actions|Seriously injured/);
    }
    await verifySerious();
    assert.equal(traffic.length,before);
    await page.keyboard.press("Escape");
    await page.locator("#step").click();
    await at(24);
    assert.match(await page.locator("#caption-action").innerText(),/A1 crawls/);
    const partial = await (await page.request.get(replay)).body();
    await page.keyboard.press("Escape");
    await slider.fill("23");
    await summary.click();
    await verifySerious();
    await page.keyboard.press("Escape");
    await page.getByLabel("Open replay").setInputFiles({name:"injury.json",mimeType:"application/json",buffer:partial});
    await at(0);
    await slider.fill("23");
    await summary.click();
    await verifySerious();

    await page.setViewportSize({width:390,height:844});
    await reach("veteran","122887074044867",108);
    await page.locator("#present").tap();
    await summary.tap();
    const pinned = group("A2");
    const text = await pinned.innerText();
    assert.match(text,/Pinned\. Stand up uses one action\. Crawl and blind fire each use both actions\./);
    assert.doesNotMatch(text,/reload|seriously injured/i);
    const shot = pinned.getByRole("button",{name:/Locate on board: Blind fire at B1/});
    await shot.tap();
    assert.match(await page.locator("#board").getAttribute("aria-label"),/Possible blind fire by A2 at B1/);
    await page.locator("#present").tap();
    for (const [sequence,fighter,canCrawl] of [[56,"A2",false],[78,"A1",true]]) {
      await slider.fill(String(sequence));
      await summary.tap();
      const available = await group(fighter).innerText();
      assert.match(available,/Pinned\. Stand up uses one action\./);
      assert.equal(available.includes("Crawl uses both actions."),canCrawl);
      assert.doesNotMatch(available,/blind fire/i);
      await summary.tap();
    }
    console.log("Verified immediate recovery → injury menu update, fighter-specific costs, replay and phone shot locator.");
  } finally { await browser.close(); }
}
run().catch(error => {console.error(error);process.exitCode=1});
