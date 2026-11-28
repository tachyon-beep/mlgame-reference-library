// Run with a custom --reference-checkpoint using scripts/browser_check.py.
const assert = require("node:assert/strict");
const {exhibitionRow, checkMeasured} = require("./exhibition-benchmark.cjs");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");

async function check(base) {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH});
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on("pageerror", e => errors.push(e.message));
    await page.goto(base);
    const catalog = await (await page.request.get(base + "/api/policies")).json();
    const reference = catalog.reference.checkpoint;
    assert.ok(reference);
    const provenance = page.locator("#reference-checkpoint");
    await provenance.waitFor({state: "visible"});
    const measuredOpening=catalog.lineup==="scales"&&reference.key==="516101:trained"&&
      catalog.series_identity==="080405eccd88954c34ec651afd47902b201f98f74cefd7b8619d410b9fda0b2a";
    assert.equal(await page.locator("#veteran-openings").isVisible(),measuredOpening);
    assert.ok((await provenance.textContent()).includes(reference.key));
    assert.ok((await provenance.textContent()).includes(reference.model_sha256.slice(0, 12)));
    for(const opponent of catalog.opponents){
      await page.selectOption("#opponent", opponent.id);
      const measured = exhibitionRow(catalog, opponent.id);
      if (measured) {
        await checkMeasured(page, measured);
        continue;
      }
      assert.equal(await page.locator("#rate").textContent(), "—");
      assert.equal(await page.locator("#wins").textContent(), "— W");
      assert.match(await page.locator("#sample").textContent(), /this pairing/);
    }
    await page.goto(base + "/series.html");
    await provenance.waitFor({state: "visible"});
    assert.ok((await provenance.getAttribute("title")).includes(reference.file_sha256));
    await page.getByLabel("Number of seeds").fill("1");
    await page.getByLabel("Starting seed").fill("42");
    await page.locator("#run").click();
    await page.waitForFunction(() => document.querySelectorAll("#fixtures .game-result").length === 4);
    for(const card of await page.locator(".summary-card").all()){
      assert.equal(await card.locator(".summary-total").textContent(), "2 games");
    }
    assert.deepEqual(errors,[]);
    console.log("Custom Reference provenance, pairing-specific benchmark and both-seat series passed.");
  } finally {
    await browser.close();
  }
}
check(process.argv[2]).catch(error=>{console.error(error);process.exitCode=1});
