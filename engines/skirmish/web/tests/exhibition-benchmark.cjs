// Run with --lineup scales, the released 516101:trained Reference, and one unmeasured named opponent.
const assert = require("node:assert/strict");
const benchmark = require("../../experiments/external_gym/exhibition_difficulty/results/benchmark.json");

function exhibitionRow(catalog, id) {
  const models = catalog.policy_provenance, row = benchmark.opponents[id];
  if (catalog.lineup === "scales" && catalog.rules_version === benchmark.rules_version &&
      models.reference.model_sha256 === benchmark.reference_model_sha256 &&
      row && models[id].model_sha256 === row.model_sha256) return row;
  return null;
}

async function checkMeasured(page, row) {
  const games = row.opponent_wins + row.draws + row.reference_wins;
  assert.equal(await page.locator("#rate").innerText(), Math.round(100 * row.opponent_wins / games) + "%");
  assert.deepEqual(await page.locator(".records span").allInnerTexts(), [
    row.opponent_wins + " W", row.draws + " D", row.reference_wins + " L",
  ]);
  assert.equal(await page.locator("#sample").innerText(), "in " + games.toLocaleString("en-US") +
    " held-out games · Fixed demo arena · " + benchmark.held_out_seeds.toLocaleString("en-US") +
    " seeds, both deployments");
}

async function run(base) {
  const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH});
  try {
    const page = await browser.newPage();
    const catalog = await (await page.request.get(new URL("/api/policies", base).href)).json();
    await page.goto(base);
    await page.waitForSelector("#fight:enabled");
    const measured = [];
    for (const {id} of catalog.opponents) {
      await page.getByLabel("Opponent policy").selectOption(id);
      const row = exhibitionRow(catalog, id);
      if (row) {
        measured.push(id);
        await checkMeasured(page, row);
      } else {
        assert.equal(await page.locator("#rate").innerText(), "—");
        assert.deepEqual(await page.locator(".records span").allInnerTexts(), ["— W", "— D", "— L"]);
        assert.match(await page.locator("#sample").innerText(), /Use Match series/);
      }
    }
    assert.deepEqual(measured.sort(), Object.keys(benchmark.opponents).sort());
    assert.ok(catalog.opponents.length > measured.length);
    console.log("Verified the five measured opponent scorecards and unknown extra pairing.");
  } finally {
    await browser.close();
  }
}

module.exports = {exhibitionRow, checkMeasured};
if (require.main === module) run(process.argv[2]).catch(error => {console.error(error); process.exitCode = 1;});
