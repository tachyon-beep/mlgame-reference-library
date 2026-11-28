// Launch the documented three-stage Gym lineup with one additional unmeasured named opponent.
const assert = require("node:assert/strict");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");
const {stages, model_sha256} = require("../../experiments/external_gym/training_stages/results/evaluation/summary.json");

async function run(base) {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH});
  try {
    const page = await browser.newPage();
    await page.goto(base);
    await page.waitForSelector("#fight:enabled");
    const opponent = page.getByLabel("Opponent policy");
    const referenceSide = page.getByLabel("Reference deployment for next fight");
    const expected = [
      ["initial", "initial", "0"],
      ["Halfway", "midpoint", "1,536"],
      ["trained", "final", "3,072"],
    ];
    const ids = await opponent.locator("option").evaluateAll(options => options.map(option => option.value));
    const extras = ids.filter(id => !expected.some(([known]) => id === known));
    assert.equal(extras.length, 1, "Run with exactly one additional unmeasured opponent");
    const ordered = [...expected.map(([id]) => id), ...extras];
    assert.deepEqual(ids, ordered);
    for (const side of ["0", "1"]) {
      await referenceSide.selectOption(side);
      for (const [id, stage, age] of expected) {
        await opponent.selectOption(id);
        const row = stages[stage];
        assert.equal(await page.locator("#rate").innerText(), Math.round(100 * row.wins / row.games) + "%");
        assert.deepEqual(await page.locator(".records span").allInnerTexts(),
          [row.wins + " W", row.draws + " D", row.losses + " L"]);
        assert.equal(await page.locator("#sample").innerText(),
          "in 4,096 held-out games · Fixed demo arena · 2,048 seeds, both deployments");
        const provenance = page.locator("#learner-provenance");
        assert.ok(await provenance.isVisible());
        const text = await provenance.innerText();
        assert.ok(text.includes("replica 516101 after " + age + " training games"), text);
        if (stage === "midpoint") {
          assert.ok(text.includes("midpoint.json · 516101:trained · model " + model_sha256.midpoint.slice(0, 12)), text);
          assert.ok((await provenance.getAttribute("title")).includes(model_sha256.midpoint));
        }
      }
      await opponent.selectOption(extras[0]);
      assert.equal(await page.locator("#rate").innerText(), "—");
      assert.deepEqual(await page.locator(".records span").allInnerTexts(), ["— W", "— D", "— L"]);
      assert.match(await page.locator("#sample").innerText(), /Use Match series to measure this pairing/);
      assert.doesNotMatch(await page.locator("#learner-provenance").innerText(), /training games/);
    }
    await page.getByRole("link", {name:"Match series"}).click();
    for (const label of ["First opponent", "Second opponent"]) {
      const menu = page.getByLabel(label);
      await menu.locator("option").first().waitFor({state:"attached"});
      assert.deepEqual(await menu.locator("option").evaluateAll(options => options.map(o => o.value)), ordered);
    }
    console.log("Verified all three stage benchmarks, checkpoint ages and unmeasured opponent from both deployments.");
  } finally {
    await browser.close();
  }
}

run(process.argv[2]).catch(error => {console.error(error); process.exitCode = 1;});
