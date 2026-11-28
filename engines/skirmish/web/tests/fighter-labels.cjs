// python3 scripts/browser_check.py --lineup scales web/tests/fighter-labels.cjs [screenshot directory]
const assert = require("node:assert/strict");
const path = require("node:path");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");

async function run() {
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try {
    const page = await browser.newPage({viewport:{width:390,height:844},reducedMotion:"reduce"});
    await page.addInitScript(() => {
      const prototype = CanvasRenderingContext2D.prototype;
      const clear = prototype.clearRect, fill = prototype.fillText;
      prototype.clearRect = function (...args) {
        if (this.canvas.id === "board") window.fighterTags = {};
        return clear.apply(this,args);
      };
      prototype.fillText = function (text,x,y,...args) {
        if (this.canvas.id === "board" && /^[AB][12]/.test(text)) {
          const t = this.getTransform(), m = this.measureText(text);
          window.fighterTags[text.slice(0,2)] = {
            x:t.e, y:t.f, scale:t.a, offset:x*t.a,
            left:t.e + (x-m.actualBoundingBoxLeft)*t.a, right:t.e + (x+m.actualBoundingBoxRight)*t.a,
            top:t.f + (y-m.actualBoundingBoxAscent)*t.d, bottom:t.f + (y+m.actualBoundingBoxDescent)*t.d
          };
        }
        return fill.call(this,text,x,y,...args);
      };
    });
    await page.goto(process.argv[2]+"/?opponent=scale_50&seed=260614797891687&reference_side=0");
    await page.getByRole("button",{name:"Start & step"}).click();
    await page.locator("#present").click();
    const tags = () => page.evaluate(() => window.fighterTags);
    for (const tag of Object.values(await tags())) assert.equal(tag.offset,0,"Separated opening figures keep centered labels");
    const step = async i => {
      await page.locator("#step").click();
      await page.waitForFunction(n => +document.querySelector("#count").textContent === n,i);
    };
    for (let i=2;i<=6;i++) await step(i);
    const sixth = await tags();
    await step(7);
    const {A1,A2} = await tags();
    // A1's upright figure spans the head, torso and arms above its station.
    const clear = A2.right < A1.x-7*A1.scale || A2.left > A1.x+10*A1.scale ||
      A2.bottom < A1.y-29*A1.scale || A2.top > A1.y;
    assert.ok(clear,"A2’s label must clear the adjacent A1 figure on a narrow board");
    assert.equal(A2.offset,sixth.A2.offset,"An unrelated Hold preserves the label position");
    if (process.argv[3]) await page.screenshot({path:path.join(process.argv[3],"phone-after.png")});
    await page.setViewportSize({width:1280,height:720});
    await page.waitForFunction(() => document.querySelector("#board").width >= 1000);
    for (const tag of Object.values(await tags())) assert.equal(tag.offset,0,"Spacious projector labels stay centered");
    if (process.argv[3]) await page.screenshot({path:path.join(process.argv[3],"projector-after.png")});
    console.log("Verified label clearance, stability through Hold, and centered opening and projector IDs.");
  } finally { await browser.close(); }
}
run().catch(error => { console.error(error);process.exitCode=1; });
