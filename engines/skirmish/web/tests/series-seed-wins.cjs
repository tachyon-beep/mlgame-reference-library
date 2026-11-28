// Run with --lineup scales and either stock Reference or the released 516101:trained Reference.
const assert = require("node:assert/strict");
const {readFile} = require("node:fs/promises");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");

async function run(base) {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH});
  try {
    const page = await browser.newPage();
    const catalog = await (await page.request.get(new URL("/api/policies", base).href)).json();
    assert.equal(catalog.lineup, "scales");
    const reference = catalog.policy_provenance.reference;
    const known = {
      "0a665b8e27de626409afaae1614ad1076aa0ee24b844354131842dcb820c7ae6": {seeds:[0,3], wins:[0,4]},
      "4e4a88577234272add12815fe4d593e6ec8dcc09f10d9fcbb0e9f5d187aab5f3": {seeds:[1,1], wins:[2,2]}
    };
    const counts = known[reference.model_sha256];
    assert.ok(counts, "Expected the stock or released 516101:trained Reference");
    await page.goto(new URL("/series.html", base).href);
    await page.getByLabel("First opponent").selectOption("scale_25");
    await page.getByLabel("Second opponent").selectOption("scale_50");
    await page.getByLabel("Starting seed").fill("984630000");
    await page.getByLabel("Number of seeds").fill("4");
    let releaseFirst, releaseSecond;
    const gates = [new Promise(r => {releaseFirst = r;}), new Promise(r => {releaseSecond = r;})];
    await page.route("**/api/series/fixture", async route => {
      await gates[route.request().postDataJSON().seed - 984630000];
      await route.continue();
    });
    const seedLines = page.locator(".summary-card").getByText(/^Wins on /);
    await page.getByRole("button", {name:"Run series"}).click();
    await page.locator(".summary-card").first().waitFor();
    assert.equal(await seedLines.count(), 0);
    releaseFirst();
    await page.locator("#fixtures > li").first().waitFor();
    assert.deepEqual(await seedLines.allTextContents(), Array(2).fill("Wins on 0 of 1 opening seed"));
    releaseSecond();
    await page.locator("#fixtures > li").nth(3).waitFor();
    const expected = counts.seeds.map(n => "Wins on "+n+" of 4 opening seeds");
    assert.deepEqual(await seedLines.allTextContents(), expected);
    for (const [i, wins] of counts.wins.entries()) {
      assert.equal(await page.locator(".summary-card").nth(i).locator(".summary-record span").first().textContent(), wins+" wins");
    }

    const [download] = await Promise.all([page.waitForEvent("download"), page.getByText("Download results").click()]);
    const saved = JSON.parse(await readFile(await download.path(), "utf8"));
    // The four completed fixtures are valid as a partial five-seed schedule.
    saved.planned_seeds = 5;
    await page.getByLabel("Open results", {exact:true}).setInputFiles({
      name:"partial.json", mimeType:"application/json", buffer:Buffer.from(JSON.stringify(saved))
    });
    await page.getByRole("button", {name:"Resume", exact:true}).waitFor();
    assert.match(await page.locator("#progress").textContent(), /4 \/ 5 seeds finished/);
    assert.deepEqual(await seedLines.allTextContents(), expected);
    console.log("Seed win counts agree during live, complete and verified partial series.");
  } finally { await browser.close(); }
}
run(process.argv[2]).catch(err => {console.error(err); process.exitCode = 1;});
