// Internal helper. Output goes directly into wiki_overlap_audit.py.
const {once} = require("node:events");
const {pathToFileURL} = require("node:url");
const {createHash} = require("node:crypto");

async function send(row) {
  if (!process.stdout.write(JSON.stringify(row) + "\n")) await once(process.stdout, "drain");
}

async function run() {
  const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH});
  try {
    const context = await browser.newContext({offline: true});
    const page = await context.newPage();
    let failed = false;
    page.on("pageerror", () => { failed = true; });
    await page.addInitScript(() => {
      window.readerAuditLabels = () => {
        const labels = new Set([document.title]);
        const attributes = ["aria-label", "title", "alt", "placeholder"];
        const selector = ["select", ...attributes.map(name => "[" + name + "]")].join(",");
        for (const element of document.querySelectorAll(selector)) {
          if (!element.getClientRects().length) continue;
          for (const key of attributes) {
            const value = element.getAttribute(key);
            if (value) labels.add(value);
          }
          if (element.matches("select")) {
            for (const option of element.options) if (!option.hidden) labels.add(option.label);
          }
        }
        return [...labels];
      };
    });
    const loaded = await page.goto(pathToFileURL(process.argv[2]).href);
    if (createHash("sha256").update(await loaded.body()).digest("hex") !== process.argv[3]) {
      throw new Error("Browser loaded a different library revision");
    }
    const entries = await page.evaluate(() => JSON.parse(document.getElementById("data").textContent)
      .map(({id, label}) => ({id, label})));
    for (let i = 0; i < entries.length; i += 32) {
      const rows = await page.evaluate(batch => batch.map(({id, label}) => {
        history.replaceState(null, "", "#" + id);
        dispatchEvent(new HashChangeEvent("hashchange"));
        const article = document.getElementById("article");
        if (!article.getClientRects().length || article.querySelector(".infobox code")?.innerText !== id ||
            article.querySelector("h1")?.textContent !== label) {
          throw new Error("Article identity or visibility mismatch");
        }
        return {kind: "article", id, text: document.body.innerText, labels: window.readerAuditLabels()};
      }), entries.slice(i, i + 32));
      for (const row of rows) await send(row);
    }
    await page.evaluate(() => {
      history.replaceState(null, "", location.pathname);
      dispatchEvent(new HashChangeEvent("hashchange"));
    });
    for (let n = 1; ; n++) {
      const row = await page.evaluate(n => {
        if (!document.getElementById("catalog").getClientRects().length) throw new Error("Hidden catalogue");
        return {kind: "catalogue", page: n, text: document.body.innerText, labels: window.readerAuditLabels(),
          ids: Array.from(document.querySelectorAll("#results a"), a => a.hash.slice(1))};
      }, n);
      await send(row);
      if (await page.locator("#next").isDisabled()) break;
      if (n >= entries.length) throw new Error("Catalogue did not terminate");
      await page.locator("#next").click();
    }
    if (failed) throw new Error("Library script error");
  } finally {
    await browser.close();
  }
}
run().catch(() => {
  // Browser error messages can include candidate content.
  console.error("Render incomplete. Check the library and the local Playwright/Chromium installation.");
  process.exitCode = 2;
});
