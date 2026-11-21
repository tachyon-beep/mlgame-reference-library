// Pass a local --lineup midpoints server and a JSON file made by --series with one seed.
const assert = require("node:assert/strict");
const {readFile} = require("node:fs/promises");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");

async function run(base, filename) {
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try {
    const page = await browser.newPage();
    await page.goto(new URL("/series.html", base).href);
    const saved = JSON.parse(await readFile(filename, "utf8"));
    const picker = page.getByLabel("Open results", {exact:true});
    const games = page.locator(".game-result");
    const progress = page.locator("#progress");
    await page.waitForSelector("#open-results:enabled", {state:"attached"});
    async function open(doc) {
      await Promise.all([page.waitForResponse(response=>response.url().endsWith("/api/series/verify")),
        picker.setInputFiles({name:"series.json",mimeType:"application/json",buffer:Buffer.from(JSON.stringify(doc))})]);
      await page.waitForSelector("#open-results:enabled", {state:"attached"});
    }
    await open(saved);
    assert.equal(await games.count(), 4);
    assert.match(await progress.textContent(), /Complete.*4 games/);
    const urls = await games.evaluateAll(links=>links.map(a=>a.href));
    const tampered = structuredClone(saved);
    tampered.fixtures[0].games[1].decisions++;
    await open(tampered);
    assert.match(await page.locator("#error").textContent(), /Game differs/);
    assert.deepEqual(await games.evaluateAll(links=>links.map(a=>a.href)), urls);
    await open({...saved, lineup:"tiers"});
    assert.match(await page.locator("#error").textContent(), /differs from the series/);
    assert.deepEqual(await games.evaluateAll(links=>links.map(a=>a.href)), urls);

    await open({...saved, planned_seeds:2});
    assert.match(await progress.textContent(), /Paused.*1 \/ 2/);
    await page.reload();
    await page.getByRole("button", {name:"Resume",exact:true}).click();
    await games.nth(7).waitFor();
    assert.match(await progress.textContent(), /Complete.*8 games/);
    const [download] = await Promise.all([page.waitForEvent("download"),
      page.getByRole("button", {name:"Download results"}).click()]);
    const finished = JSON.parse(await readFile(await download.path(), "utf8"));
    assert.deepEqual(finished.fixtures[0], saved.fixtures[0]);
    assert.equal(finished.fixtures[1].seed, saved.first_seed+1);
    assert.equal(finished.completed_games, 8);
    assert.ok((await page.request.post(new URL("/api/series/verify",base).href,{data:finished})).ok());
    console.log("Opened verified CLI results, preserved the previous view after invalid imports, and resumed a partial series.");
  } finally { await browser.close(); }
}
run(process.argv[2], process.argv[3]).catch(error=>{console.error(error);process.exitCode=1;});
