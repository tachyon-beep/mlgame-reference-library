// scripts/browser_check.py --lineup scales web/tests/available-actions.cjs [path to complete v1 replay]
const assert=require("node:assert/strict");
const fs=require("node:fs/promises");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const [base,legacyPath]=process.argv.slice(2);
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({viewport:{width:1280,height:720},reducedMotion:"reduce"});
    const control=page.locator("#available-actions"),toggle=control.locator("summary"),menu=page.getByRole("region",{name:"Legal actions by fighter"});
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    const slider=page.getByRole("slider",{name:/Decision/});
    const requests=[];page.on("request",r=>requests.push(r.url()));
    async function openMenu(){
      if(!await control.evaluate(el=>el.open)){
        await toggle.focus();await page.keyboard.press("Enter");
      }
      await menu.locator("li").first().waitFor();
    }
    async function verifyShots(expected){
      await openMenu();
      for(const fighter of ["B1","B2"]){
        const group=menu.locator("section").filter({has:page.getByRole("heading",{name:fighter,exact:true})});
        assert.equal(await group.count(),1);
        assert.equal(await group.getByText("Shoot A1",{exact:true}).count(),expected?1:0);
      }
      assert.doesNotMatch((await menu.innerText()).replace(/[0-9.]+% to hit/g,""),/chosen|sampled|chance|%/i);
    }
    async function open(raw){
      const response=page.waitForResponse(r=>r.url().endsWith("/api/replays/inspect"));
      await page.getByLabel("Open replay").setInputFiles({name:"position.json",mimeType:"application/json",buffer:raw});
      assert.ok((await response).ok());await at(0);
    }
    for(const [id,canShoot] of [["scale_0",false],["scale_100",true]]){
      await page.goto(new URL("/?"+new URLSearchParams({opponent:id,seed:11}),base).href);
      await page.locator("#fight:enabled").waitFor();assert.ok(await control.isHidden());
      await page.getByRole("button",{name:"Start & step"}).click();await at(1);
      const replayURL=new URL(await page.locator("#replay").getAttribute("href"),base).href;
      for(let i=2;i<=9;i++){await page.locator("#step").click();await at(i)}
      const start=requests.length;
      await verifyShots(canShoot);await at(9);assert.equal(requests.length,start);
      await page.keyboard.press("Escape");assert.ok(!await control.evaluate(el=>el.open));
      const partial=await(await page.request.get(replayURL)).body();
      await page.reload();await at(9);await verifyShots(canShoot);
      for(const [width,height] of [[1280,720],[390,844]]){
        await page.setViewportSize({width,height});await page.locator("#present").click();
        await openMenu();
        for(const item of [toggle,menu,page.locator("#step"),page.locator("#present")]){
          const box=await item.boundingBox();assert.ok(box&&box.x>=0&&box.y>=0&&box.x+box.width<=width+1&&box.y+box.height<=height+1);
        }
        await page.keyboard.press("Escape");assert.ok(await page.locator("body.presenting").count());
        await page.keyboard.press("Escape");
      }
      await page.locator("#step").click();await at(10);await slider.fill("9");await verifyShots(canShoot);
      await open(partial);await slider.fill("9");await verifyShots(canShoot);
      await page.locator("#continue-live").click();
      await page.locator("#continue-live").waitFor({state:"hidden"});await at(9);await verifyShots(canShoot);
      await page.locator("#pause").click();assert.ok(await control.isHidden());
      await page.locator("#pause").click();await openMenu();
      console.log(id,"seed 11 decision 9, Shoot A1 available to B1/B2:",canShoot);
    }
    if(legacyPath){
      const raw=await fs.readFile(legacyPath),history=JSON.parse(raw);assert.equal(history.format,1);
      await open(raw);await openMenu();
      assert.equal(await menu.locator("li").count(),history.decisions[0].legal.length);
      await slider.fill(String(history.decisions.length));assert.ok(await control.isHidden());
    }
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
