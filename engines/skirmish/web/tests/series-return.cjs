// python3 scripts/browser_check.py --lineup scales web/tests/series-return.cjs
const assert = require("node:assert/strict");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");

async function run() {
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try {
    const page = await browser.newPage({reducedMotion:"reduce"});
    page.setDefaultTimeout(5000);
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));
    const url = new URL("/?opponent=scale_0&seed=181088294604684&reference_side=0", process.argv[2]);
    const slider = page.locator("#decision-position");
    const trail = page.getByLabel("Movement trail");
    const prediction = page.getByLabel("Predict next action");
    const replay = page.locator("#replay");
    async function at(mode, cursor) {
      await page.waitForFunction(([mode, cursor]) =>
        document.getElementById("mode").textContent === mode &&
        document.getElementById("count").textContent === String(cursor), [mode, cursor], {timeout:5000});
    }
    async function showChoices() {
      const details = page.locator("#available-actions");
      if (!await details.evaluate(element => element.open)) await details.locator("summary").click();
    }
    async function completeSeries() {
      await page.getByRole("link", {name:"Match series"}).click();
      await page.locator("#run:enabled, #reset:visible").first().waitFor();
      const reset = page.getByRole("button", {name:"New setup"});
      if (await reset.isVisible()) await reset.click();
      await page.getByLabel("Number of seeds").fill("1");
      await page.getByLabel("Starting seed").fill("418");
      await page.getByRole("button", {name:"Run series"}).click();
      await page.getByRole("button", {name:"Complete"}).waitFor();
    }
    for (const back of [false, true]) {
      for (const cursor of [2, 1]) {
        await page.goto(url.href);
        await page.getByRole("button", {name:"Start & step"}).click();
        await at("Paused", 1);
        await page.locator("#step").click();
        await at("Paused", 2);
        await showChoices();
        const [pick] = await prediction.selectOption({index:1});
        await trail.selectOption({label:"A2"});
        const fighter = await trail.inputValue();
        if (cursor === 1) {
          await slider.fill("1");
          await at("Review", 1);
        }
        const trailText = await page.locator("#trail-text").innerText();
        const href = await replay.getAttribute("href");
        const replayURL = new URL(href, url).href;
        const before = await (await page.request.get(replayURL)).body();
        await completeSeries();
        if (back) await page.goBack();
        else await page.getByRole("link", {name:"Live arena"}).click();
        await at(cursor === 2 ? "Paused" : "Review", cursor);
        assert.equal(await slider.getAttribute("max"), "2");
        assert.equal(await trail.inputValue(), fighter);
        assert.equal(await page.locator("#trail-text").innerText(), trailText);
        assert.equal(new URL(await replay.getAttribute("href"), page.url()).href, replayURL);
        assert.deepEqual(await (await page.request.get(replayURL)).body(), before);
        if (cursor === 1) {
          await slider.fill("2");
          await at("Paused", 2);
        }
        await showChoices();
        assert.equal(await prediction.inputValue(), pick);
        await page.locator("#step").click();
        await at("Paused", 3);
        assert.match(await page.locator("#prediction-result").innerText(), /^You predicted /);
      }
    }
    // An explicit same-tab fixture remains a new game, even with a suspended fight.
    await completeSeries();
    const fixture = page.locator(".game-result").first();
    const selected = new URL(await fixture.getAttribute("href"), page.url());
    await fixture.evaluate(link => link.target = "_self");
    await fixture.click();
    await page.locator("#fight:enabled").waitFor();
    await at("Arena preview", 0);
    assert.equal(await page.locator("#seed-input").inputValue(), selected.searchParams.get("seed"));
    assert.equal(await page.locator("#opponent").inputValue(), selected.searchParams.get("opponent"));
    assert.equal(await trail.inputValue(), "");
    assert.deepEqual(errors, []);
    console.log("Live arena and Back restored the exact match, review cursor, trail and pending prediction in four returns. A same-tab fixture started fresh.");
  } finally {
    await browser.close();
  }
}
run().catch(error => { console.error(error); process.exitCode = 1; });
