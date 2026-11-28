// Run with scripts/browser_check.py --lineup midpoints web/tests/midpoints.cjs.
const assert = require("node:assert/strict");
const {readFile} = require("node:fs/promises");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");

async function rehearse(base) {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH});
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));
    const study = require("../../experiments/midpoint_v5/results/summary.json");
    await page.goto(base);
    await page.waitForSelector("#opponent:enabled");
    const options = page.locator("#opponent option");
    assert.deepEqual(await options.evaluateAll(list => list.map(item => item.value)), study.order);
    for (const opponent of study.order) {
      await page.selectOption("#opponent", opponent);
      const result = study.workshop.pooled[opponent];
      assert.equal(await page.locator("#wins").textContent(), result.wins + " W");
      assert.equal(await page.locator("#losses").textContent(), result.losses + " L");
      assert.equal(await page.locator("#draws").textContent(), result.draws + " D");
      assert.match(await page.locator("#sample").textContent(), /768 held-out games on 24 Workshop v2 layouts/);
    }
    await page.selectOption("#opponent", "upper_midpoint");
    assert.match(await page.locator("#learner-provenance").textContent(), /Regular and Veteran/);

    await page.goto(new URL("/series.html", base).href);
    await page.selectOption("#opponent-one", "lower_midpoint");
    await page.selectOption("#opponent-two", "upper_midpoint");
    await page.fill("#first-seed", "876430121");
    await page.fill("#seed-count", "1");
    await page.click("#run");
    const links = page.locator(".game-result");
    await links.nth(3).waitFor();
    const href = await links.nth(3).getAttribute("href");
    const [download] = await Promise.all([page.waitForEvent("download"),
      page.getByRole("button", {name: "Download results"}).click()]);
    const saved = JSON.parse(await readFile(await download.path(), "utf8"));
    assert.equal(saved.lineup, "midpoints");
    for (const key of ["upper_midpoint", "lower_midpoint"]) {
      assert.equal(saved.policies[key].checkpoint_sha256, study.midpoints_sha256);
    }
    assert.equal(saved.policies.reference.checkpoint_sha256, study.source_pack_sha256);
    assert.equal(saved.completed_games, 4);
    await page.goto(new URL(href, base).href);
    await page.getByRole("button", {name: "Start & step", exact: true}).click();
    await page.waitForFunction(() => document.querySelector("#count").textContent === "1");
    assert.equal(await page.locator("#opponent").inputValue(), "upper_midpoint");
    assert.deepEqual(errors, []);
    console.log("Verified five held-out records, midpoint provenance, four live games, export and exact restart.");
  } finally {
    await browser.close();
  }
}
rehearse(process.argv[2]).catch(error => { console.error(error); process.exitCode = 1; });
