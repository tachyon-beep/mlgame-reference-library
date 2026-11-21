// Offline file check. Run: node web/tests/review.cjs
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const {execFileSync} = require("node:child_process");
const {pathToFileURL} = require("node:url");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");

async function run() {
  const directory = path.resolve(__dirname, "../../rules/neutral");
  const reviewUrl = pathToFileURL(path.join(directory, "review.html")).href;
  const pdfPath = path.resolve(directory, "../necromunda_Official-Rules.pdf");
  fs.accessSync(pdfPath, fs.constants.R_OK);
  const pdfUrl = pathToFileURL(pdfPath).href;
  // Read independent inputs; the generated page is what the test exercises.
  const ledger = JSON.parse(execFileSync("python3", ["-c",
    "import csv,json; print(json.dumps(list(csv.DictReader(open('coverage.csv', encoding='utf-8')))))"
  ], {cwd:directory, encoding:"utf8"}));
  const entries = ["mechanics", "relationships", "terms"].flatMap(group =>
    JSON.parse(fs.readFileSync(path.join(directory, group + ".json"), "utf8"))[group]
  );
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try {
    const context = await browser.newContext({offline:true});
    const errors = [], network = [];
    context.on("request", request => {
      if (/^https?:/.test(request.url())) network.push(request.url());
    });
    const page = await context.newPage();
    page.on("pageerror", error => errors.push(error.message));
    await page.goto(reviewUrl);
    const search = page.getByRole("searchbox", {name:"Search entries"});
    const panel = page.locator("#page-coverage");
    const results = page.locator("article:not([hidden])");
    const visibleIds = () => results.evaluateAll(articles => articles.map(a => a.id).sort());
    assert.equal(await results.count(), entries.length);

    async function checkPage(number, query) {
      const range = ledger.find(r => +r.pdf_first <= number && number <= +r.pdf_last);
      const ids = entries.filter(e => e.pages.includes(number)).map(e => e.id).sort();
      await search.fill(query);
      assert.ok(await panel.isVisible());
      const pageSpan = range.pdf_first === range.pdf_last ? "p. " + range.pdf_first :
        "pp. " + range.pdf_first + "–" + range.pdf_last;
      assert.equal(await page.locator("#page-scope").textContent(),
        range.scope + " (" + range.status + ", " + pageSpan + ")");
      assert.equal(await page.locator("#page-note").textContent(), range.pending || range.review_note || "");
      const source = panel.getByRole("link", {name:"Open PDF page " + number, exact:true});
      assert.equal(await source.evaluate(a => a.href), pdfUrl + "#page=" + number);
      assert.deepEqual(await visibleIds(), ids);
      assert.equal(await page.locator("#matches").textContent(),
        ids.length + (ids.length === 1 ? " matching entry" : " matching entries"));
      return ids.length;
    }

    const totalOn28 = await checkPage(28, "p. 028");
    assert.ok(totalOn28 > 0);
    const entryLinks = results.locator('.source a[href$="#page=28"]');
    const ordinaryLink = await entryLinks.first().evaluate(a => a.href);
    assert.equal(ordinaryLink, pdfUrl + "#page=28");
    assert.equal(await entryLinks.count(), totalOn28);
    assert.equal(await checkPage(28, "Page 28"), totalOn28);
    // The ledger evolves: select a currently partial row instead of assuming one stays partial.
    const partial = ledger.find(r => r.status === "partial");
    if (partial) await checkPage(+partial.pdf_first, "p" + partial.pdf_first);
    assert.equal(await checkPage(1, "page 1"), 0);
    assert.equal(await page.locator("#page-source").textContent(), "Open PDF page 1");

    await search.fill("m.charge_in");
    assert.equal(await panel.isVisible(), false);
    assert.ok(await page.locator('[id="m.charge_in"]').isVisible());
    assert.ok(await results.count() > 0 && await results.count() < entries.length);
    await search.fill("");
    assert.equal(await panel.isVisible(), false);
    assert.equal(await page.locator("#matches").textContent(), "");
    assert.equal(await results.count(), entries.length);
    const qualified = new Set(JSON.parse(execFileSync("python3", ["-c",
      "import csv,json; print(json.dumps([r['id'] for r in csv.DictReader(open('rule-audit.csv',encoding='utf-8')) if r['mechanical']=='source_ambiguity']))"
    ], {cwd:directory, encoding:"utf8"})));
    const checkbox = page.getByRole("checkbox", {name:"Only rules with source ambiguities"});
    await checkbox.check();
    assert.deepEqual(await visibleIds(), [...qualified].sort());
    await search.fill("p. 37");
    const qualifiedOnPage = entries.filter(e => qualified.has(e.id) && e.pages.includes(37));
    assert.deepEqual(await visibleIds(), qualifiedOnPage.map(e => e.id).sort());
    assert.ok(await panel.isVisible());
    // This link crosses both the page and audit filters.
    const source = page.locator('[id="m.terrain_volatile_stack"]');
    await source.locator('a[href="#m.terrain_hazard_target"]').click();
    assert.equal(await search.inputValue(), "");
    assert.equal(await checkbox.isChecked(), qualified.has("m.terrain_hazard_target"));
    assert.ok(await page.locator('[id="m.terrain_hazard_target"]').isVisible());
    await checkbox.uncheck();
    // On a phone, resolving estimated off-screen article heights can move a
    // distant fragment completely below the viewport even though it is in the DOM.
    const phone = await browser.newPage({offline:true, viewport:{width:390,height:844}, isMobile:true});
    const checkFragment = id => phone.waitForFunction(key => {
      const heading = document.getElementById(key).querySelector("h3").getBoundingClientRect();
      return location.hash === "#" + key && heading.top >= -1 && heading.bottom <= innerHeight;
    }, id);
    await phone.goto(reviewUrl + "#m.charge_in");
    await checkFragment("m.charge_in");
    await phone.locator("#rule-search").fill("p. 37");
    await phone.locator("#ambiguity-only").check();
    await phone.locator('[id="m.terrain_volatile_stack"] a[href="#m.terrain_hazard_target"]').click();
    await checkFragment("m.terrain_hazard_target");
    await phone.emulateMedia({media:"print"});
    assert.equal(await phone.locator("article").first().evaluate(el => getComputedStyle(el).contentVisibility), "visible");
    await phone.close();
    // Follow the panel link in this real browser, preserving its physical PDF page.
    await checkPage(28, "p. 028");
    await Promise.all([
      page.waitForURL(pdfUrl + "#page=28", {waitUntil:"commit"}),
      page.locator("#page-source").click()
    ]);
    assert.deepEqual(errors, []);
    assert.deepEqual(network, []);
    console.log("Offline Chromium passed: page 28 (" + totalOn28 + " entries), partial page " +
      (partial ? partial.pdf_first : "none in ledger") + ", reference page 1 (zero entries), text search, clear, and local PDF navigation.");
  } finally {
    await browser.close();
  }
}
run().catch(error => { console.error(error); process.exitCode = 1; });
