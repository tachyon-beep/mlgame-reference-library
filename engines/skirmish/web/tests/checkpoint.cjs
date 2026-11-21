// python3 scripts/browser_check.py --checkpoint experiments/middle_v5/results/policies.json --policy-key regular web/tests/checkpoint.cjs
const assert = require("node:assert/strict");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");
const base = process.argv[2];

async function check() {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH, headless: true});
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));
    const catalog = await (await page.request.get(base + "/api/policies")).json();
    const local = catalog.local_opponent;
    assert.match(local, /^local-[0-9a-f]{64}$/);
    const entry = catalog.opponents.find(row => row.id === local);
    const network = entry.label === "Local Gym actor";
    await page.goto(base);
    await page.waitForFunction(id => document.querySelector("#opponent").value === id, local);
    assert.equal(await page.locator("#learner-provenance").textContent(),
      entry.checkpoint.file + " · " + entry.checkpoint.key + " · model " + entry.checkpoint.model_sha256.slice(0, 12));
    assert.equal(await page.locator("#wins").textContent(), "— W");
    assert.equal(await page.locator("#sample").textContent(), "No held-out evaluation supplied");
    await page.locator("#opponent").selectOption("regular");
    assert.match(await page.locator("#sample").textContent(), /held-out games/);
    await page.locator("#opponent").selectOption(local);
    await page.locator("#seed-input").fill("42");
    await page.locator("#step").click();
    await page.locator("#replay").waitFor({state: "visible"});
    const replayURL = await page.locator("#replay").getAttribute("href");
    const replay = await (await page.request.get(new URL(replayURL, base).href)).json();
    assert.equal(replay.opponent, local);
    assert.equal(replay.format, network ? 3 : 2);
    if (network) assert.equal(replay.models[1 - replay.reference_side].type, "numpy_tanh_v1");
    await page.locator("#replay-file").setInputFiles({
      name: "local-fight.json", mimeType: "application/json", buffer: Buffer.from(JSON.stringify(replay))
    });
    await page.locator("#continue-live").click();
    await page.locator("#continue-live").waitFor({state: "hidden"});
    await page.goto(base + "/series.html");
    await page.getByLabel("Number of seeds").fill("1");
    await page.getByLabel("Starting seed").fill("42");
    await page.getByLabel("Second opponent").selectOption(local);
    await page.locator("#run").click();
    await page.waitForFunction(() => document.querySelectorAll("#fixtures .game-result").length === 4);
    assert.equal(await page.locator("#fixtures .game-result").count(), 4);
    assert.equal(await page.locator("#fixtures .game-result").evaluateAll(
      (links, id) => links.filter(a => new URL(a.href).searchParams.get("opponent") === id).length, local), 2);
    assert.deepEqual(errors, []);
    console.log("Local checkpoint verified in setup, partial replay, continuation and four live series games.");
  } finally {
    await browser.close();
  }
}
check().catch(error => {console.error(error);process.exitCode = 1;});
