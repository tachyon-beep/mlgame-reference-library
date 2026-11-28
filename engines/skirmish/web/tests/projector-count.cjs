// python3 scripts/browser_check.py --quiet-http web/tests/projector-count.cjs [projector.png]
const assert = require("node:assert/strict");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");
const [base, screenshot] = process.argv.slice(2);
const seed = 198795132036905;

async function counts(page, reference, opponent) {
  const expected = [[reference, "#ref-on-board"], [opponent, "#opp-on-board"]];
  for (const [count, selector] of expected) {
    const label = page.locator(selector);
    assert.ok(await label.isVisible(), selector);
    const members=await page.locator(selector.replace("-on-board","-squad")+" .fighter-status:not(.out) b").allTextContents();
    assert.equal(members.length,count);
    assert.equal(await label.textContent(),count+" on board"+(count?" · "+members.join(", "):""));
    const owner=await page.locator(selector.replace("-on-board","-name")).innerText();
    const canvas=await page.getByRole("img",{name:/Fixed demo arena/}).getAttribute("aria-label");
    const roster=canvas.split(owner+" has ")[1].split(". ")[0];
    assert.deepEqual(roster.match(/\b[AB][12]\b/g)||[],members);
  }
}

async function controlsFit(page, finished = false) {
  const transport = finished ? ["next-fight"] : ["step", "pause", "speed"];
  const ids = ["ref-on-board", "opp-on-board", "round", "board", "present", "caption", ...transport];
  const clipped = await page.evaluate(ids => ids.filter(id => {
    const box = document.getElementById(id).getBoundingClientRect();
    return !box.width || !box.height || box.top < 0 || box.left < 0 ||
      box.right > innerWidth + 0.5 || box.bottom > innerHeight + 0.5;
  }), ids);
  assert.deepEqual(clipped, []);
}

async function exercise(browser, referenceSide) {
  const page = await browser.newPage({viewport: {width: 1280, height: 720}});
  try {
    const at = number => page.waitForFunction(n => document.querySelector("#decision-position").value === String(n), number);
    // The same seed has a different trajectory when the policies swap teams.
    const removal = referenceSide ? 110 : 68;
    const end = referenceSide ? 122 : 102;
    const finalOpponentCount = referenceSide ? 1 : 0;
    await page.goto(new URL(`/?opponent=rookie&seed=${seed}&reference_side=${referenceSide}`, base).href);
    await page.getByRole("button", {name: "Start & step"}).click();
    await at(1);
    await page.locator("#present").click();
    await counts(page, 2, 2);
    assert.equal(await page.locator("#ref-on-board").innerText(), "2 on board · " + (referenceSide ? "B1, B2" : "A1, A2"));
    for (let i = 2; i <= end; i++) {
      await page.locator("#step").click();
      await at(i);
      if (i === removal - 1) await counts(page, 2, 2);
      if (i === removal || i === removal + 1) await counts(page, 2, 1);
      if (i === removal && !referenceSide) {
        assert.equal(await page.locator("#caption-action").textContent(), "B1 recovery: out of action.");
        await controlsFit(page);
        if (screenshot) await page.screenshot({path: screenshot});
        await page.setViewportSize({width: 390, height: 844});
        await counts(page, 2, 1);
        await controlsFit(page);
        await page.setViewportSize({width: 1280, height: 720});
        // The full roster in ordinary view still distinguishes a pinned survivor from an elimination.
        await page.locator("#present").click();
        assert.ok(await page.locator("#ref-on-board").isHidden());
        assert.ok(await page.locator("#opp-on-board").isHidden());
        assert.ok(await page.locator("#ref-squad").getByRole("group", {name: /^A1, Pinned,/}).isVisible());
        assert.ok(await page.locator("#opp-squad").getByRole("group", {name: /^B1, Out,/}).isVisible());
        await page.locator("#present").click();
      }
    }
    assert.ok(await page.locator("#result").isVisible());
    await counts(page, 2, finalOpponentCount);
    await controlsFit(page, true);
    await page.locator("#present").click();
    const id = await page.evaluate(() => sessionStorage.getItem("underhive.live-match"));
    const saved = await page.request.get(new URL("/api/matches/" + id + "/replay", base).href);
    assert.ok(saved.ok());
    const recording = await saved.json();
    assert.equal(recording.reference_side, referenceSide);
    assert.equal(recording.decisions.length, end);
    if (!referenceSide) {
      const before = recording.decisions[removal - 2].state.fighters;
      assert.ok(before.some(f => f.name === "B1" && f.alive && f.seriously_injured));
    }
    const slider = page.locator("#decision-position");
    await slider.fill(String(removal - 1));
    await page.locator("#present").click();
    await counts(page, 2, 2);
    await page.locator("#present").click();

    const inspected = page.waitForResponse(r => r.url().endsWith("/api/replays/inspect"));
    await page.getByLabel("Open replay").setInputFiles({
      name: "completed.json", mimeType: "application/json", buffer: Buffer.from(JSON.stringify(recording)),
    });
    assert.ok((await inspected).ok());
    await at(0);
    for (const [index, opponentCount] of [[end, finalOpponentCount], [removal - 1, 2], [removal, 1]]) {
      await slider.fill(String(index));
      await page.locator("#present").click();
      await counts(page, 2, opponentCount);
      await page.locator("#present").click();
    }
  } finally {
    await page.close();
  }
}

async function run() {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH});
  try {
    for (const side of [0, 1]) await exercise(browser, side);
    console.log("Confirmed both team assignments, live removals, surviving prone fighters, final, rewind and imported counts, and projector and phone controls.");
  } finally {
    await browser.close();
  }
}
run().catch(error => { console.error(error); process.exitCode = 1; });
