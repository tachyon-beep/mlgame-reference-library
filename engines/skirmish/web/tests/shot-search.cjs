// Use the scales lineup with Gym 516101:trained in the Reference slot.
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");

(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({reducedMotion:"reduce"});
    await page.goto(new URL("/?opponent=scale_0&seed=216249992380840",process.argv[2]).href);
    await page.getByRole("button",{name:"Start & step"}).click();
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    await at(1);
    const moments=page.locator("#moments");
    async function find(type,n,caption){
      if(!await moments.evaluate(el=>el.open))await moments.locator("summary").click();
      await page.locator("#moment-type").selectOption(type);
      await page.locator("#moment-go").click();
      await at(n);
      await page.waitForFunction(i=>document.querySelector("#moment-progress").textContent.endsWith("decision "+i+"."),n);
      assert.equal(await page.locator("#caption-action").innerText(),caption);
    }
    await find("shot",17,"A2 fires at B1: pinned, no wound.");
    await find("shot",24,"B1 blind fires at A1: miss.");
    await find("injury",72,"B1 fires at A2: flesh wound.");
    const bytes=await(await page.request.get(new URL(await page.locator("#replay").getAttribute("href"),page.url()).href)).body();
    const inspected=page.waitForResponse(r=>r.url().endsWith("/api/replays/inspect"));
    await page.locator("#replay-file").setInputFiles({name:"fight.json",mimeType:"application/json",buffer:bytes});
    assert.ok((await inspected).ok());await at(0);
    let requests=0;page.on("request",r=>{if(r.url().endsWith("/step"))requests++});
    await find("shot",17,"A2 fires at B1: pinned, no wound.");
    await find("shot",24,"B1 blind fires at A1: miss.");
    assert.equal(requests,0);
    console.log("Shot attempts at 17 and 24, first shot injury at 72; replay search used no step requests.");
  }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
