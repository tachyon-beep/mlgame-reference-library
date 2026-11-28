// scripts/browser_check.py --lineup scales web/tests/decision-link.cjs
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const base=process.argv[2];
const url=pathname=>new URL(pathname,base).href;
const seed=13852544123459, opponent="scale_25", side=1;

async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const context=await browser.newContext({reducedMotion:"reduce"}),page=await context.newPage();
    const errors=[];
    context.on("weberror",error=>errors.push(error.error().message));
    const endpoints=[];
    page.on("request",r=>{if(r.method()==="POST")endpoints.push(new URL(r.url()).pathname)});
    const catalog=await(await page.request.get(url("/api/policies"))).json();
    assert.equal(catalog.lineup,"scales");
    await page.goto(url("/?reference_side=1"));
    const link=page.getByRole("link",{name:"Link to this decision",includeHidden:true});
    const at=(p,n)=>p.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    const hidden=async()=>{
      assert.ok(await page.locator("#decision-link").isHidden());
      assert.equal(await page.locator("#decision-link").getAttribute("href"),null);
    };
    await page.locator("#step:enabled").waitFor();
    await hidden();
    await page.selectOption("#opponent",opponent);
    await page.locator("#seed-input").fill(String(seed));
    for(let i=1;i<=9;i++){
      await page.locator("#step:enabled").click();await at(page,i);
    }
    const headLink=new URL(await link.getAttribute("href"),base);
    assert.equal(headLink.searchParams.get("decision"),"9");
    assert.equal(headLink.searchParams.get("choice"),'[3,"hold",null]');
    const sourceURL=url(await page.locator("#replay").getAttribute("href"));
    const original=await(await page.request.get(sourceURL)).json();
    await page.locator("#decision-position").fill("8");await at(page,8);
    assert.equal(await page.locator("#caption-action").innerText(),"A1 moves to West platform via stairs.");
    // Editing the next-match setup must not relabel the battle being reviewed.
    await page.selectOption("#opponent","scale_100");
    await page.locator("#seed-input").fill("123");
    assert.equal(await link.getAttribute("target"),"_blank");
    assert.equal(await link.getAttribute("rel"),"noopener");
    const href=await link.getAttribute("href");
    assert.ok(href.startsWith("/?"));
    const q=new URL(href,base);
    assert.deepEqual(Object.fromEntries(q.searchParams),{opponent,seed:String(seed),reference_side:String(side),
      decision:"8",series_identity:catalog.series_identity,choice:'[0,"move","loft"]'});
    const sourceAddress=page.url(), priorRequests=endpoints.length;
    const popupPromise=context.waitForEvent("page");
    await link.click();
    const popup=await popupPromise;
    await popup.locator("#linked-decision:visible").waitFor();
    assert.equal(popup.url(),q.href);
    assert.equal(await popup.evaluate(()=>window.opener===null),true);
    assert.equal(await popup.locator("#count").innerText(),"0");
    assert.equal(await popup.locator("#replay").getAttribute("href"),null);
    await popup.getByRole("button",{name:"Play to decision 8"}).click();
    await at(popup,8);
    assert.equal(await popup.locator("#caption-action").innerText(),"A1 moves to West platform via stairs.");
    const reproducedURL=url(await popup.locator("#replay").getAttribute("href"));
    assert.notEqual(reproducedURL,sourceURL);
    const duplicate=await(await popup.request.get(reproducedURL)).json();
    assert.equal(duplicate.seed,seed);assert.equal(duplicate.reference_side,side);assert.equal(duplicate.opponent,opponent);
    assert.deepEqual(duplicate.decisions,original.decisions.slice(0,8));
    assert.equal(page.url(),sourceAddress);assert.equal(await page.locator("#count").innerText(),"8");
    assert.equal(endpoints.length,priorRequests);
    assert.deepEqual(await(await page.request.get(sourceURL)).json(),original);
    await popup.close();
    await page.locator("#decision-position").fill("1");await at(page,1);
    const hold=new URL(await link.getAttribute("href"),base);
    assert.equal(hold.searchParams.get("decision"),"1");assert.equal(hold.searchParams.get("choice"),'[0,"hold",null]');
    await page.locator("#decision-position").fill("0");await at(page,0);await hidden();
    await page.locator("#pause").click();
    await page.waitForFunction(()=>document.querySelector("#pause").textContent==="Pause");
    await hidden();await page.locator("#pause").click();
    await page.locator("#decision-link:visible").waitFor();
    await page.locator("#replay-file").setInputFiles({name:"checked.json",mimeType:"application/json",
      buffer:Buffer.from(JSON.stringify(original))});
    await page.waitForFunction(()=>document.querySelector("#mode").textContent==="Partial replay");
    await page.locator("#decision-position").fill("8");await at(page,8);await hidden();
    await page.goto(base);
    assert.equal(await page.locator("#seed-input").inputValue(),"");
    await page.locator("#step:enabled").click();await at(page,1);
    const fresh=await(await page.request.get(url(await page.locator("#replay").getAttribute("href")))).json();
    const generated=new URL(await link.getAttribute("href"),base);
    assert.equal(generated.searchParams.get("seed"),String(fresh.seed));
    assert.equal(generated.searchParams.get("reference_side"),"0");
    assert.deepEqual(errors,[]);
    console.log("Verified opening, paused head/prior cursor, null-target, changed setup, live-running and imported states; a fresh tab reconstructed the complete eight-decision prefix without advancing its source.");
  }finally{await browser.close()}
}
run().catch(error=>{console.error(error);process.exitCode=1});
