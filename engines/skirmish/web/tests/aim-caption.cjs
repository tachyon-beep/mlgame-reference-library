// scripts/browser_check.py web/tests/aim-caption.cjs [archived v2 seed 79]
const assert=require("node:assert/strict");
const fs=require("node:fs/promises");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const [base,legacyPath]=process.argv.slice(2);
const expiry="Aim expired as the activation ended.";
const noShot="No legal shot for A1 this activation.";
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({viewport:{width:1280,height:720},reducedMotion:"reduce"});
    const extra=page.locator("#caption-alternatives"),action=page.locator("#caption-action");
    const slider=page.getByRole("slider",{name:/Decision/});
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    await page.goto(new URL("/?opponent=veteran&seed=122887074044867",base).href);
    await page.getByRole("button",{name:"Start & step"}).click();await at(1);
    for(let i=2;i<=9;i++){
      await page.locator("#step").click();await at(i);
      if(i===4||i===9){
        assert.equal(await action.innerText(),"A1 takes aim.");
        assert.equal(await extra.innerText(),i===4?expiry:noShot);
      }
    }
    const replayURL=new URL(await page.locator("#replay").getAttribute("href"),base).href;
    const recording=await(await page.request.get(replayURL)).json();
    const matchURL=replayURL.replace(/\/replay$/,"");
    await page.reload();await at(9);assert.equal(await extra.innerText(),noShot);
    await slider.fill("4");assert.equal(await extra.innerText(),expiry);
    for(const [width,height] of [[1280,720],[390,844]]){
      await page.setViewportSize({width,height});await page.locator("#present").click();
      const box=await extra.boundingBox();assert.ok(box&&box.width>0&&box.x>=0&&box.x+box.width<=width+1&&box.y+box.height<=height+1);
      await page.keyboard.press("Escape");
    }
    // Incomplete dynamic evidence from an older viewer endpoint cannot establish expiry.
    await page.route(matchURL,async route=>{
      const response=await route.fetch(),data=await response.json();delete data.decisions[3].state.aimed;
      await route.fulfill({json:data});
    });
    await page.reload();await at(9);await slider.fill("4");assert.equal(await extra.innerText(),"");
    async function open(raw){
      const done=page.waitForResponse(r=>r.url().endsWith("/api/replays/inspect"));
      await page.getByLabel("Open replay").setInputFiles({name:"aim.json",mimeType:"application/json",buffer:raw});
      assert.ok((await done).ok());await at(0);
    }
    await open(Buffer.from(JSON.stringify(recording)));
    await slider.fill("9");assert.equal(await extra.innerText(),noShot);
    await slider.fill("4");assert.equal(await extra.innerText(),expiry);
    if(legacyPath){
      const raw=await fs.readFile(legacyPath);assert.equal(JSON.parse(raw).rules_version,2);
      await open(raw);await slider.fill("16");assert.equal(await extra.innerText(),expiry);
      await slider.fill("5");assert.equal(await extra.innerText(),"No legal shot for A2 this activation.");
    }
    console.log("Confirmed expiring and retained Aim live, after reload, on both presenter sizes, and in verified replays.");
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
