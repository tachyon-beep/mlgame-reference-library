// python3 scripts/browser_check.py web/tests/deployment.cjs
const assert = require("node:assert/strict");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");
const origin = process.argv[2], seed = 279116358039724;
const url = path => new URL(path, origin).href;

async function run() {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH});
  try {
    const page = await browser.newPage({reducedMotion: "reduce", viewport: {width: 1280, height: 720}});
    const seat = page.getByRole("combobox", {name: "Reference deployment for next fight"});
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));
    const at = n => page.waitForFunction(n => document.querySelector("#count").textContent === String(n), n);
    async function replay() {
      const response = await page.request.get(url(await page.locator("#replay").getAttribute("href")));
      assert.ok(response.ok());
      return response.json();
    }
    async function renderedSeat(east) {
      assert.equal(await page.locator("#deploy-note").isVisible(), east);
      assert.ok((await page.locator("#board").getAttribute("aria-label")).includes("Reference deploys " + (east ? "east." : "west.")));
      assert.ok((await page.locator("#ref-on-board").innerText()).includes(east ? "B1" : "A1"));
    }
    async function open(path) {
      await page.goto(url(path));
      await page.locator("#fight:enabled").waitFor();
    }

    await open("/");
    assert.equal(await seat.inputValue(), "0");
    await seat.focus();
    await page.keyboard.press("ArrowDown");
    assert.equal(await seat.inputValue(), "1");
    await renderedSeat(true);
    await page.selectOption("#opponent", "veteran");
    await page.locator("#seed-input").fill(String(seed));
    await page.click("#step");
    await at(1);
    const eastGame = await replay();
    assert.equal(eastGame.reference_side, 1);
    assert.equal(eastGame.seed, seed);
    assert.equal(eastGame.opponent, "veteran");
    const eastLink = await page.locator("#decision-link").getAttribute("href");
    const originalCaption = await page.locator("#caption").innerText();
    await seat.selectOption("0");
    await page.click("#reuse-seed");
    await renderedSeat(true);
    assert.equal(await page.locator("#caption").innerText(), originalCaption);
    assert.equal(await page.locator("#decision-link").getAttribute("href"), eastLink);
    assert.deepEqual(await replay(), eastGame);

    await page.reload();
    await at(1);
    assert.equal(await seat.inputValue(), "0");
    await renderedSeat(true);
    await page.click("#reuse-seed");
    const created = page.waitForResponse(r => r.url() === url("/api/matches") && r.status() === 201);
    await page.click("#fight");
    const west = await (await created).json();
    assert.deepEqual([west.reference_side, west.seed, west.opponent], [0, seed, "veteran"]);
    await page.getByRole("button",{name:"Pause",exact:true}).click();
    await renderedSeat(false);
    await page.click("#step");
    await at(1);
    assert.equal((await replay()).reference_side, 0);

    await page.locator("#replay-file").setInputFiles({name: "east.json", mimeType: "application/json",
      buffer: Buffer.from(JSON.stringify(eastGame))});
    await page.locator("#recorded-models:visible").waitFor();
    await renderedSeat(true);
    assert.equal(await seat.inputValue(), "0");
    assert.ok((await page.locator("#recorded-reference").textContent()).includes("east"));
    await page.click("#continue-live");
    await page.locator("#recorded-models").waitFor({state:"hidden"});
    await at(1);
    assert.equal(await seat.inputValue(), "0");
    await renderedSeat(true);
    assert.deepEqual((await replay()).decisions, eastGame.decisions);

    // Presenter advances the concluded fixture, even with a different pending deployment.
    const livePath = (await page.locator("#replay").getAttribute("href")).replace(/replay$/, "step");
    let step = 1, finished;
    do {
      const response = await page.request.post(url(livePath), {data: {after: step++}});
      assert.ok(response.ok());
      finished = (await response.json()).state.done;
    } while (!finished);
    await page.reload();
    await at(step);
    assert.equal(await seat.inputValue(), "0");
    await page.click("#present");
    const next = page.waitForResponse(r => r.url() === url("/api/matches") && r.status() === 201);
    await page.click("#next-fight");
    const fresh = await (await next).json();
    assert.equal(fresh.reference_side, 1);
    assert.notEqual(fresh.opponent, "veteran");
    await renderedSeat(true);
    await page.click("#present");
    assert.equal(await seat.inputValue(), "1");

    await open(eastLink);
    assert.equal(await seat.inputValue(), "1");
    await seat.selectOption("0");
    assert.ok(await page.locator("#linked-decision").isHidden());
    await renderedSeat(false);
    await page.reload();
    await page.locator("#fight:enabled").waitFor();
    assert.ok(await page.locator("#linked-decision").isHidden());
    await seat.selectOption("1");
    await page.getByRole("button", {name: "Play to decision 1"}).click();
    await at(1);
    const reproduced = await replay();
    assert.equal(reproduced.reference_side, 1);
    assert.deepEqual(reproduced.decisions, eastGame.decisions);

    const stale = new URL(eastLink, origin);
    stale.searchParams.set("series_identity", "a".repeat(64));
    await page.goto(stale.href);
    await page.locator("#fresh-setup:visible").waitFor();
    await seat.selectOption("0");
    await renderedSeat(false);
    assert.ok(await page.locator("#fight").isDisabled());
    assert.ok(await page.locator("#step").isDisabled());
    assert.ok(await page.locator("#linked-decision").isHidden());

    await open("/");
    await seat.selectOption("1");
    await page.locator("#veteran-openings summary").click();
    await page.getByRole("link", {name: "Stairs", exact: true}).click();
    await page.locator("#fight:enabled").waitFor();
    assert.equal(await seat.inputValue(), "0");
    await renderedSeat(false);
    assert.deepEqual(errors, []);
    console.log("Verified seed " + seed + " both seats, setup preview, live source and exact links, reload, archive, continue, preset and stale-lineup guard.");
  } finally {
    await browser.close();
  }
}
run().catch(error => { console.error(error); process.exitCode = 1; });
