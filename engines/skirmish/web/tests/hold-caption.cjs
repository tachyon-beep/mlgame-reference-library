// scripts/browser_check.py --lineup tiers web/tests/hold-caption.cjs /path/to/v1-replay.json
const assert=require("node:assert/strict");
const fs=require("node:fs/promises");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const [base,legacyPath]=process.argv.slice(2);
const url=path=>new URL(path,base).href;
const seed=36175994386224;
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({viewport:{width:1280,height:720},reducedMotion:"reduce"});
    const caption=page.locator("#caption-alternatives");
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    async function start(opponent){
      await page.goto(url("/?"+new URLSearchParams({opponent,seed})));
      await page.getByRole("button",{name:"Start & step"}).click();await at(1);
      return url(await page.locator("#replay").getAttribute("href")).replace(/\/replay$/,"");
    }
    async function advance(match,n){
      for(let seen=1;seen<n;seen++){
        const response=await page.request.post(match+"/step",{data:{after:seen}});
        assert.ok(response.ok());
      }
      await page.reload();await at(n);
    }
    const match=await start("rookie");
    assert.equal(await caption.innerText(),"Could move or aim.");
    await page.locator("#present").click();
    assert.ok(await caption.isVisible());assert.equal(await caption.innerText(),"Could move or aim.");
    await page.keyboard.press("Escape");
    await advance(match,27);
    const replay=await(await page.request.get(match+"/replay")).json(),record=replay.decisions[26];
    assert.ok(record.legal.some(a=>a.kind==="shoot"&&a.fighter!==record.event.fighter));
    assert.ok(!record.legal.some(a=>a.kind==="shoot"&&a.fighter===record.event.fighter));
    assert.equal(await caption.innerText(),"Could move or aim.");
    const slider=page.getByRole("slider",{name:/Decision/});
    await slider.fill("26");assert.equal(await caption.innerText(),"Could move, aim, or shoot.");
    await slider.fill("0");assert.equal(await caption.innerText(),"");
    await page.getByLabel("Open replay").setInputFiles({name:"held.json",mimeType:"application/json",buffer:Buffer.from(JSON.stringify(replay))});
    await page.waitForFunction(()=>document.querySelector("#mode").textContent==="Partial replay");
    await slider.fill("6");assert.equal(await caption.innerText(),"Could move.");
    const only=await start("regular");await advance(only,33);
    assert.equal(await caption.innerText(),"Hold was this fighter’s only legal action.");
    // An old server may omit the legal menu on resume. It cannot establish that Hold was forced.
    await page.route(only,async route=>{
      const response=await route.fetch();const state=await response.json();delete state.decisions[32].legal;
      await route.fulfill({json:state});
    });
    await page.reload();await at(33);assert.equal(await caption.innerText(),"");
    if(legacyPath){
      const raw=await fs.readFile(legacyPath),legacy=JSON.parse(raw);assert.equal(legacy.format,1);
      const i=legacy.decisions.findIndex(d=>d.event.kind==="hold"&&d.legal.some(a=>a.fighter===d.event.fighter&&a.kind==="move")
        &&d.legal.every(a=>a.fighter!==d.event.fighter||a.kind==="move"||a.kind==="hold"));
      assert.ok(i>=0,"need an old replay with a hold and a distinct move");
      await page.getByLabel("Open replay").setInputFiles({name:"old.json",mimeType:"application/json",buffer:raw});
      await page.waitForFunction(()=>document.querySelector("#mode").textContent.includes("replay"));
      await slider.fill(String(i+1));assert.equal(await caption.innerText(),"Could move.");
    }
    console.log("Hold captions matched same-fighter menus through live play, presenter, refresh, rewind, import, forced holds and unavailable menus.");
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
