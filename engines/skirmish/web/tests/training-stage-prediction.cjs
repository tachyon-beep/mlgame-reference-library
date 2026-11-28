// Run with the documented Gym lineup, trained Reference and named Halfway checkpoint.
const assert = require("node:assert/strict");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");

const seed = 3678500000;
const stages = [
  ["initial", "Initial weights", "B2 moves to East loading bay via walk."],
  ["Halfway", "Halfway", "B2 moves to East gantry via ladder."],
  ["trained", "Trained weights", "B2 moves to East gantry via ladder."],
];
const actions = [
  "B1 · Hold position", "B1 · Move to East stairwell (flat route)", "B1 · Aim", "B1 · Shoot A2",
  "B2 · Hold position", "B2 · Move to East gate (flat route)", "B2 · Move to East loading bay (flat route)",
  "B2 · Move to East gantry (ladder)", "B2 · Aim", "B2 · Shoot A2",
];
const at = (page, n) => page.waitForFunction(i => document.querySelector("#decision-number").textContent === i + " / " + i, n);

async function run(base) {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH});
  try {
    const page = await browser.newPage({viewport: {width: 1440, height: 900}, reducedMotion: "reduce"});
    page.setDefaultTimeout(7500);
    await page.goto(base);
    await page.locator("#fight:enabled").waitFor();
    const guide = page.locator("details").filter({has: page.getByText("Compare training stages", {exact: true})});
    const links = guide.getByRole("link");
    const pick = page.getByRole("combobox", {name: "Your prediction", exact: true});
    const result = page.locator("#prediction-result");
    const records = new Set();
    let halfwayURL;
    for (const [id, label, outcome] of stages) {
      if (id === "Halfway") await page.setViewportSize({width: 390, height: 844});
      await guide.locator("summary").waitFor();
      if (!await guide.evaluate(d => d.open)) await guide.locator("summary").click();
      assert.deepEqual(await links.allTextContents(), stages.map(s => s[1]));
      const link = guide.getByRole("link", {name: label, exact: true});
      const url = new URL(await link.getAttribute("href"), base);
      assert.equal(url.searchParams.get("opponent"), id);
      assert.equal(url.searchParams.get("decision"), "21");
      assert.equal(url.searchParams.get("choice"), '[0,"hold",null]');
      if (id === "Halfway") halfwayURL = url.href;
      await link.click();
      await at(page, 21);
      await pick.waitFor();
      assert.equal(await page.locator("#caption-action").innerText(), "A1 holds position.");
      assert.equal(await page.locator("#next-actor").innerText(), "Next · " + label);
      assert.equal(await pick.inputValue(), "");
      assert.deepEqual((await pick.locator("option").allTextContents()).slice(1), actions);
      assert.equal(await result.textContent(), "");
      const replay = new URL(await page.locator("#replay").getAttribute("href"), base);
      assert.ok(!records.has(replay.href), "Stage change starts a fresh match");
      records.add(replay.href);
      const record = await (await page.request.get(replay.href)).json();
      assert.equal(record.seed, seed);
      assert.equal(record.reference_side, 0);
      assert.equal(record.opponent, id);
      assert.equal(record.decisions.length, 21);
      const bay = '[3,"move","b1"]';
      await pick.selectOption(bay);
      if (id === "Halfway") {
        await page.reload();
        await at(page, 21);
        await pick.waitFor();
        assert.equal(await pick.inputValue(), bay);
        assert.equal(await result.textContent(), "");
      }
      await page.locator("#step").click();
      await at(page, 22);
      assert.equal(await page.locator("#caption-action").innerText(), outcome);
      assert.ok(await pick.isHidden());
      const answer = await result.innerText();
      assert.match(answer, /B2/);
      assert.match(answer, id === "initial" ? /matched/i : /differently|policy chose/i);
      if (id === "Halfway") {
        await page.reload();
        await at(page, 22);
        assert.equal(await result.innerText(), answer);
      }
    }
    const cold = await browser.newPage();
    await cold.goto(halfwayURL);
    await cold.getByRole("button", {name: "Play to decision 21"}).click();
    await at(cold, 21);
    const coldPick = cold.getByRole("combobox", {name: "Your prediction", exact: true});
    await coldPick.waitFor();
    assert.equal(await coldPick.inputValue(), "");
    const changed = await browser.newPage();
    let starts = 0;
    changed.on("request", r => { if (new URL(r.url()).pathname === "/api/matches") starts++; });
    await changed.route("**/api/policies", async route => {
      const catalog = await (await route.fetch()).json();
      catalog.series_identity = "different-installed-checkpoints";
      await route.fulfill({json: catalog});
    });
    await changed.goto(halfwayURL);
    await changed.locator("#error").filter({hasText:/installed checkpoints or rules differ/}).waitFor();
    assert.ok(await changed.locator("#fight").isDisabled());
    assert.equal(starts, 0);
    console.log("Verified three fresh stage predictions, phone and desktop, refresh, cold and stale decision links.");
  } finally {
    await browser.close();
  }
}
run(process.argv[2]).catch(error => { console.error(error); process.exitCode = 1; });
