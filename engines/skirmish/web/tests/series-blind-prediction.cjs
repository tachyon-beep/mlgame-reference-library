// Run against a viewer started with --lineup training-stages.
const assert = require("node:assert/strict");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");

async function run(base) {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH});
  try {
    const context = await browser.newContext();
    const series = await context.newPage();
    await series.goto(new URL("/series.html", base).href);
    await series.getByLabel("First opponent").selectOption("initial");
    await series.getByLabel("Second opponent").selectOption("trained");
    await series.getByLabel("Number of seeds").fill("1");
    await series.getByLabel("Starting seed").fill("538048141");
    const completed = series.waitForResponse(r => r.url().endsWith("/api/series/fixture"));
    await series.getByRole("button", {name: "Run series"}).click();
    const fixture = await (await completed).json();
    assert.deepEqual(fixture.first_differences.map(d => d.decision), [9, 1]);

    const blind = series.getByRole("button", {name: "Predict the first different decision"});
    await blind.click({timeout: 4000});
    const links = series.locator(".fixture a[href*='before=']");
    assert.equal(await links.count(), 4);
    const visible = await series.locator(".fixture").innerText();
    for (const difference of fixture.first_differences) {
      for (const event of difference.events) assert.ok(!visible.includes(event), "Series exposed a sampled action");
    }
    let saved;
    for (const link of await links.all()) {
      const url = new URL(await link.getAttribute("href"), base);
      saved = url;
      const query = url.searchParams;
      assert.deepEqual([...query.keys()].sort(), ["before", "opponent", "reference_side", "seed", "series_identity"]);
      assert.equal(query.get("series_identity"), fixture.series_identity);
      assert.equal(query.get("seed"), String(fixture.seed));
      const difference = fixture.first_differences[Number(query.get("reference_side"))];
      const n = difference.decision;
      assert.equal(query.get("before"), String(n));
      const which = ["initial", "trained"].indexOf(query.get("opponent"));
      assert.ok(which >= 0);
      const stepRequests = [];
      const capture = req => {
        if (req.method() === "POST" && new URL(req.url()).pathname.endsWith("/step")) stepRequests.push(req.postDataJSON().after);
      };
      context.on("request", capture);
      const opened = context.waitForEvent("page");
      await link.click();
      const live = await opened;
      const pick = live.getByLabel("Predict next action");
      await pick.waitFor();
      assert.equal(await live.locator("#decision-number").textContent(), (n - 1) + " / " + (n - 1));
      assert.deepEqual(stepRequests, Array.from({length: n - 1}, (_, i) => i));
      assert.equal(await pick.inputValue(), "");
      assert.equal(await live.locator("#prediction-result").textContent(), "");
      const replay = new URL(await live.locator("#replay").getAttribute("href"), base);
      const prefix = await (await live.request.get(replay.href)).json();
      assert.equal(prefix.decisions.length, n - 1);
      assert.equal(prefix.opponent, query.get("opponent"));
      assert.equal(prefix.reference_side, Number(query.get("reference_side")));
      assert.equal(prefix.seed, fixture.seed);
      const caption = await live.locator("#caption-action").innerText();
      if (n > 1) assert.equal(caption, prefix.decisions.at(-1).event.text);
      else assert.ok(!difference.events.includes(caption));
      const actual = difference.actions[which];
      const key = JSON.stringify([actual.fighter, actual.kind, actual.target]);
      assert.ok(!await pick.locator("option").evaluateAll(options => options.some(o => /sampled|policy chose|matched/i.test(o.textContent))));
      await pick.selectOption(key);
      assert.equal(await live.locator("#prediction-result").textContent(), "");
      await live.locator("#step").click();
      await live.waitForFunction(i => document.querySelector("#count").textContent === String(i), n);
      assert.deepEqual(stepRequests, Array.from({length: n}, (_, i) => i));
      assert.equal(await live.locator("#caption-action").innerText(), difference.events[which]);
      assert.match(await live.locator("#prediction-result").innerText(), /That matched/);
      context.off("request", capture);
      await live.close();
    }

    for (const [key, value] of [["series_identity", "other-catalog"], ["before", "0"], ["choice", '[0,"hold",null]']]) {
      const url = new URL(saved);
      url.searchParams.set(key, value);
      const bad = await context.newPage();
      let started = false;
      bad.on("request", r => { if (r.method() === "POST" && r.url().endsWith("/api/matches")) started = true; });
      await bad.goto(url.href);
      await bad.locator("#error").waitFor();
      assert.ok(await bad.locator("#fight").isDisabled());
      assert.equal(started, false);
      await bad.close();
    }
    console.log("Verified answer-free predictions before decisions 1 and 9, all four live outcomes, stale catalog and malformed links.");
  } finally {
    await browser.close();
  }
}

run(process.argv[2]).catch(error => { console.error(error); process.exitCode = 1; });
