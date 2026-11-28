// scripts/browser_check.py --lineup scales web/tests/expired-match.cjs
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({viewport:{width:390,height:844},reducedMotion:"reduce"}),base=process.argv[2];
    page.setDefaultTimeout(5000);
    const url=p=>new URL(p,base).href,at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    async function setup(){
      await page.goto(url("/?seed=131&opponent=scale_25&reference_side=1"));
      await page.getByRole("button",{name:"Start & step"}).click();await at(1);
      await page.locator("#step").click();await at(2);
      return await page.locator("#decision-link").getAttribute("href");
    }
    async function evict(){
      for(let i=0;i<32;i++)assert.ok((await page.request.post(url("/api/matches"),{data:{opponent:"scale_0",seed:i}})).ok());
    }
    for(const mode of ["Step","Resume","Find next","reload","wrong lineup"]){
      const expected=await setup();await evict();
      if(mode==="Step"){
        await page.locator("#present").click();await page.locator("#step").focus();await page.keyboard.press("Enter");
      }else if(mode==="Resume")await page.locator("#pause").click();
      else if(mode==="Find next"){
        await page.locator("#moments summary").click();await page.locator("#moment-go").click();
      }else{
        if(mode==="wrong lineup")await page.route("**/api/policies",async route=>{
          const data=await(await route.fetch()).json();data.series_identity="0".repeat(64);await route.fulfill({json:data});
        });
        await page.reload();
      }
      const recovery=page.getByRole("link",{name:"Recreate decision 2"});
      await recovery.waitFor();
      assert.equal(await page.locator("#connection").textContent(),"Connected");
      assert.equal(new URL(await recovery.getAttribute("href"),base).href,new URL(expected,base).href);
      const popup=page.context().waitForEvent("page");await recovery.focus();await page.keyboard.press("Enter");
      const tab=await popup;await tab.waitForSelector("#opponent:enabled");
      if(mode==="wrong lineup"){
        // Use the same replacement catalog in the destination as in this tab.
        await tab.route("**/api/policies",async route=>{
          const data=await(await route.fetch()).json();data.series_identity="0".repeat(64);await route.fulfill({json:data});
        });await tab.reload();
        await tab.locator("#error").filter({hasText:"differ"}).waitFor();assert.ok(await tab.locator("#linked-decision").isHidden());
        await page.unroute("**/api/policies");
      }else{
        assert.equal(await tab.locator("#mode").textContent(),"Arena preview");await tab.locator("#linked-decision").click();
        await tab.waitForFunction(()=>document.querySelector("#decisions").open&&document.querySelector("#count").textContent==="2");
        assert.equal(await tab.locator("#decision-link").getAttribute("href"),expected);
      }
      await tab.close();
    }
    await setup();
    await page.route("**/step",route=>route.fulfill({status:503,json:{error:"Temporary failure"}}),{times:1});
    await page.locator("#step").click();await page.locator("#error").filter({hasText:"Use Step or Resume to retry"}).waitFor();
    assert.equal(await page.locator("#connection").textContent(),"Offline");
    await page.locator("#step").click();await at(3);
    await page.locator("#decision-position").fill("1");
    await evict();await page.reload();
    await page.getByRole("link",{name:"Recreate decision 1"}).waitFor();
    for(const corruption of ["id","choice","blocked"]){
      await setup();await evict();
      await page.evaluate(mode=>{
        if(mode==="blocked"){
          const write=Storage.prototype.setItem;
          Storage.prototype.setItem=function(key,value){
            if(key==="underhive.last-decision")throw new Error("Storage blocked");
            return write.call(this,key,value);
          };
        }else addEventListener("pagehide",()=>{
          const key="underhive.last-decision",receipt=JSON.parse(sessionStorage.getItem(key));
          receipt[mode]=mode==="id"?"other-match":"invalid";sessionStorage.setItem(key,JSON.stringify(receipt));
        });
      },corruption);
      await page.reload();await page.locator("#replay-message").filter({hasText:"previous match has expired"}).waitFor();
      assert.equal(await page.getByRole("link",{name:/Recreate decision/}).count(),0);
    }
    console.log("Verified real LRU expiry on Step, Resume, event search and reload; keyboard/presenter, original lineup binding and manual recreation.");
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
