const assert = require("node:assert/strict");
const fs = require("node:fs/promises");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");

async function main() {
  const [base, seed, seat, decision, file] = process.argv.slice(2);
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH});
  try {
    const page = await browser.newPage({reducedMotion: "reduce"});
    const query = new URLSearchParams({opponent: "veteran", seed, reference_side: seat});
    await page.goto(new URL("/?" + query, base).href);
    let frame;
    for (let n = 1; n <= Number(decision); n++) {
      const received = page.waitForResponse(response => response.url().endsWith("/step"));
      await page.locator("#step").click();
      frame = await (await received).json();
      await page.waitForFunction(n => Number(document.querySelector("#count").textContent) === n, n);
    }
    if (!await page.locator("#decisions").evaluate(el => el.open)) {
      await page.locator("#decisions summary").click();
    }
    const downloading = page.waitForEvent("download");
    await page.getByRole("link", {name: "Save observation", exact: true}).click();
    const download = await downloading;
    assert.equal(download.suggestedFilename(), "decision-" + seed + "-" + decision + ".json");
    const raw = await fs.readFile(await download.path(), "utf8");
    const observation = JSON.parse(raw);
    assert.deepEqual(observation.actions, frame.legal);
    const {fighter, kind, target} = frame.event;
    await fs.writeFile(file, raw);
    await fs.writeFile(file + ".action.json", JSON.stringify({fighter, kind, target}));
  } finally {
    await browser.close();
  }
}
main().catch(error => {console.error(error); process.exitCode = 1;});
