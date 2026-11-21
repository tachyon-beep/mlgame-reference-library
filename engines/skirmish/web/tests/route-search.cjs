// Run with scripts/browser_check.py --lineup midpoints web/tests/route-search.cjs.
const assert = require("node:assert/strict");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");

async function check(base) {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH});
  try {
    const page = await browser.newPage({reducedMotion: "reduce"});
    let steps = 0;
    page.on("request", request => { if (request.url().endsWith("/step")) steps++; });
    await page.goto(new URL("/?opponent=upper_midpoint&seed=876430004", base).href);
    await page.getByRole("button", {name: "Start & step", exact: true}).click();
    const at = index => page.waitForFunction(n => document.querySelector("#count").textContent === String(n), index);
    await at(1);
    await page.locator("#moments summary").click();
    async function find(type, index) {
      await page.selectOption("#moment-type", type);
      await page.click("#moment-go");
      await at(index);
      await page.getByRole("button", {name: "Find next", exact: true}).waitFor();
      assert.match(await page.locator("#moment-progress").textContent(), new RegExp("decision " + index + "\\."));
    }
    await find("mobile-hold", 7);
    assert.match(await page.locator(".selected-action").textContent(), /Hold/i);
    await find("stairs", 26);
    await find("ladder", 28);
    const before = steps;
    const slider = page.getByRole("slider", {name: /Decision/});
    await slider.fill("5");
    await at(5);
    await find("mobile-hold", 7); // Decision 6 was a Hold without any legal movement for that fighter.
    await find("stairs", 26);
    await find("ladder", 28);
    assert.equal(before, steps, "seeking a previously played route should use its saved decisions");
    console.log("Live and cached searches matched stairs, ladder and a Hold with movement still available.");
  } finally { await browser.close(); }
}
check(process.argv[2]).catch(error => { console.error(error); process.exitCode = 1; });
