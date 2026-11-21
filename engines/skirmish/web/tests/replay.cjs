// Run against a local demo.py with Playwright installed. CHROMIUM_PATH can select a system browser.
// node web/tests/replay.cjs http://127.0.0.1:8000 /path/to/current-replay.json [v1-replay.json]
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const {gunzipSync} = require("node:zlib");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");

const [origin, fullPath, v1Path] = process.argv.slice(2);
if (!origin || !fullPath) throw new Error("Pass the local demo URL and a complete replay JSON file.");
const full = JSON.parse(fs.readFileSync(fullPath));
const v2 = JSON.parse(gunzipSync(fs.readFileSync(path.join(__dirname, "../../testdata/v2-veteran-79.json.gz"))));
const partial = {...full, decisions: full.decisions.slice(0, 2)};
const hasTime = (page, n) => page.waitForFunction(index => Number(document.querySelector("#count").textContent) === index, n);

async function main() {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH});
  try {
    const page = await browser.newPage({viewport: {width: 1220, height: 810}, reducedMotion:"reduce"});
    const catalog=await(await page.request.get(new URL("/api/policies",origin).href)).json();
    const errors = [];
    page.on("pageerror", err => errors.push(err.message));
    await page.goto(origin);
    const file = page.getByLabel("Open replay", {exact:true});
    const mode = page.locator("#mode");
    const slider = page.getByRole("slider", {name: /Decision/});
    const startingMode = () => page.waitForFunction(() => document.querySelector("#fight:enabled"));
    await startingMode();
    assert.equal((await page.request.get(new URL("/tests/replay.cjs",origin).href)).status(),404);
    const chooseFile = raw => file.setInputFiles({name:"match.json", mimeType:"application/json", buffer:Buffer.from(raw)});
    async function open(document, label) {
      const verified = page.waitForResponse(r => r.url().endsWith("/api/replays/inspect"));
      await chooseFile(JSON.stringify(document));
      const response = await verified;
      assert.ok(response.ok(), await response.text());
      await page.waitForFunction(seed => document.querySelector("#seed").textContent==="Seed "+seed, document.seed);
      await page.waitForFunction(expected => document.querySelector("#mode").textContent===expected, label);
      await hasTime(page, 0);
      assert.equal(await slider.getAttribute("max"), String(document.decisions.length));
      const arena=document.initial.arena==="demo"?"Fixed demo arena":"Arena "+document.initial.arena;
      assert.equal(await page.locator("#arena-name").textContent(),arena);
      assert.ok((await page.locator("#board").getAttribute("aria-label")).startsWith(arena+"."));
    }
    async function scrub(index) {
      await slider.fill(String(index));
      await hasTime(page, index);
    }
    await open(full, "Saved replay");
    await slider.focus(); await page.keyboard.press("End"); await hasTime(page, full.decisions.length);
    assert.ok(await page.locator("#result").isVisible());
    assert.equal(await page.locator("#compare-controls").isHidden(), true);
    await page.getByRole("button", {name:"Play again"}).click();
    await hasTime(page, 1);
    await page.getByRole("button", {name:"Pause", exact:true}).click();
    await scrub(Math.min(5, full.decisions.length));
    assert.ok((await page.locator("#caption").textContent()).startsWith(full.decisions[Math.min(4,full.decisions.length-1)].event.text));
    await page.locator("#decisions summary").click();
    await page.locator(".selected-action").first().waitFor();
    if (process.env.REPLAY_SCREENSHOT) await page.screenshot({path:process.env.REPLAY_SCREENSHOT, fullPage:true});
    const forced=full.decisions.findIndex(d=>d.choices?.length===1);
    if(forced>=0){
      await scrub(forced+1);
      assert.match(await page.locator(".decision-pick").textContent(),/only legal action/);
    }
    await open(partial, "Partial replay");
    await page.locator("#speed").selectOption("4");
    await page.getByRole("button", {name:"Play replay",exact:true}).click();
    await hasTime(page, 2);
    assert.equal(await page.getByRole("button", {name:"Step",exact:true}).isEnabled(), false);
    assert.ok((await page.locator("#foot-status").textContent()).includes("End of recording"));
    // An oversized file is rejected locally. A forged decision is rejected by the verifier.
    await chooseFile(" ".repeat(8*1024*1024+1));
    await page.getByRole("status").filter({hasText:"8 MiB"}).waitFor();
    const invalid = {...partial, decisions:[{}]};
    await chooseFile(JSON.stringify(invalid));
    await page.getByRole("status").filter({hasText:"Could not open replay"}).waitFor();
    assert.equal(await mode.textContent(), "Partial replay");
    assert.equal(await slider.inputValue(), "2");
    await open({...full,decisions:[]}, "Partial replay");
    assert.equal(await slider.isEnabled(), false);
    assert.equal(await page.locator("#pause").isEnabled(), false);
    // Open the exact same saved file twice and examine original decision probabilities.
    await open(v2, "Saved replay"); await scrub(10);
    await open(v2, "Saved replay"); await scrub(6);
    await page.locator("#decisions summary").click();
    assert.ok(await page.locator(".choices-list strong").count()>0);
    assert.ok(await page.locator("#compare-controls").isHidden());
    if(v1Path) {
      const v1=JSON.parse(fs.readFileSync(v1Path));
      await open(v1, "Saved replay"); await scrub(3); await page.locator("#decisions summary").click();
      assert.equal(await page.locator(".choice-heading").textContent(), "Legal actions");
      assert.equal(await page.locator(".choices-list strong").count(), 0);
      assert.equal(await page.locator(".decision-pick").count(), 0);
    }
    await page.getByRole("button", {name:"New live fight"}).click();
    await page.getByRole("button", {name:"Pause",exact:true}).click();
    await page.getByRole("button", {name:"Step",exact:true}).click();await hasTime(page,1);
    assert.equal(await page.locator("#arena-name").textContent(),"Fixed demo arena");
    await chooseFile("this is not a replay");
    await page.getByRole("status").filter({hasText:"Could not open replay"}).waitFor();
    assert.equal(await mode.textContent(),"Paused");
    assert.equal(await slider.inputValue(),"1");
    await page.locator("#decisions summary").click();
    const compare = page.getByLabel("Compare policies here");
    const alternative = await compare.locator("option").nth(1).getAttribute("value");
    // Delay an in-flight historical comparison; a valid import must own the display afterwards.
    let release, invoked;
    const pending = new Promise(resolve => invoked=resolve);
    const block = new Promise(resolve => release=resolve);
    await page.route("**/compare?policy=*", async route => {
      const response=await route.fetch();invoked();await block;await route.fulfill({response});
    }, {times:1});
    await compare.selectOption(alternative);await pending;
    await open(partial,"Partial replay");release();
    await scrub(1); await page.locator("#decisions summary").click();
    assert.equal(await page.locator("#compare-controls").isVisible(),partial.format>=2&&partial.rules_version===catalog.rules_version);
    assert.equal(await page.locator(".policy-table").count(),0);
    await page.setViewportSize({width:375,height:812});
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    // Start live while a saved file is being verified. The discarded response must not replace it.
    let releaseInspection, requestSeen;
    const held = new Promise(resolve=>releaseInspection=resolve);
    const seen = new Promise(resolve=>requestSeen=resolve);
    await page.route("**/api/replays/inspect",async route=>{
      const response=await route.fetch();requestSeen();await held;
      try{await route.fulfill({response})}catch(err){if(!/aborted|closed/i.test(String(err)))throw err}
    },{times:1});
    await chooseFile(JSON.stringify(full));await seen;
    await page.getByRole("button",{name:"New live fight"}).click();
    await page.getByRole("button",{name:"Pause",exact:true}).click();
    releaseInspection();
    await page.getByRole("button",{name:"Step",exact:true}).click();await hasTime(page,1);
    assert.equal(await mode.textContent(),"Paused");
    assert.equal(await page.locator("#arena-name").textContent(),"Fixed demo arena");
    assert.deepEqual(errors,[]);
    console.log("Browser replay checks passed.");
  } finally { await browser.close(); }
}
main().catch(err=>{console.error(err);process.exitCode=1});
