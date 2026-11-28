// --lineup scales web/tests/score-breakdown.cjs [format1-replay gym-replay numeric-limit-replay]
const assert=require("node:assert/strict");
const fs=require("node:fs/promises");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const [base,old,net,extreme]=process.argv.slice(2);
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({reducedMotion:"reduce",viewport:{width:1280,height:720}});
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    const inspect=page.locator("#decisions > summary"),scores=page.getByRole("button",{name:"How the actions scored"}),detail=page.locator("#score-details");
    const table=detail.locator("table"),slider=page.getByRole("slider",{name:/Decision/}),requests=[];
    page.on("request",r=>{if(r.url().endsWith("/breakdown"))requests.push(r)});
    async function live(id,seed,n){
      const before=requests.length;
      await page.goto(new URL("/?"+new URLSearchParams({opponent:id,seed}),base).href);
      await page.getByRole("button",{name:"Start & step"}).click();await at(1);
      for(let i=2;i<=n;i++){await page.locator("#step").click();await at(i)}
      await inspect.click();assert.equal(requests.length,before);
    }
    async function ask(status){
      const before=requests.length;
      const incoming=page.waitForResponse(r=>r.url().endsWith("/breakdown"));
      await scores.focus();await page.keyboard.press("Enter");
      const response=await incoming;
      assert.ok(response.ok());assert.equal((await response.json()).status,status);
      await detail.getByText(/^Selected —/).waitFor();
      assert.equal(requests.length,before+1);
    }
    async function archive(bytes,n){
      await page.getByLabel("Open replay").setInputFiles({name:"scores.json",mimeType:"application/json",buffer:bytes});
      await at(0);await slider.fill(String(n));await inspect.click();
    }
    await live("scale_100",11,2);await ask("ok");
    assert.match(await detail.innerText(),/Selected — B1 · Move to East barricade .*81.4% chance/);
    assert.match(await detail.innerText(),/Most likely alternative — B1 · Move to .*9.0% chance/);
    for(const [feature,score,direction] of [["Cover","+2.222","Higher for selected"],["Elevation","−0.513","Higher for alternative"],["Closing distance to nearest enemy","+0.497","Higher for selected"]]){
      const row=table.getByRole("row").filter({has:page.getByRole("cell",{name:feature,exact:true})});assert.deepEqual(await row.locator("td").allTextContents(),[feature,score,direction]);
    }
    assert.match(await detail.innerText(),/Net weighted score difference .*\+2.205 · Higher for selected/);
    await page.setViewportSize({width:390,height:844});assert.ok(await table.evaluate(el=>el.getBoundingClientRect().right<=innerWidth&&el.scrollWidth<=el.clientWidth+1));
    const picker=page.getByRole("combobox",{name:"Compare action scores with"});
    await picker.selectOption({label:"B1 · Hold position"});
    await detail.getByText(/^Your alternative — B1 · Hold position/).waitFor();
    assert.match(await detail.innerText(),/Net weighted score difference/);
    await picker.selectOption("");await detail.getByText(/^Most likely alternative/).waitFor();
    const bytes=await(await page.request.get(new URL(await page.locator("#replay").getAttribute("href"),base).href)).body();
    await archive(bytes,2);await ask("ok");assert.equal(requests.at(-1).method(),"POST");assert.match(await detail.innerText(),/\+2.205/);
    await live("scale_100",7,8);await ask("ok");
    assert.match(await detail.innerText(),/Selected — B2 · Hold position · 2.5% chance/);
    assert.match(await detail.innerText(),/Most likely alternative — B1 · Move to East barricade/);
    assert.match(await detail.innerText(),/−3.439 · Higher for alternative/);
    await live("scale_0",0,2);await ask("ok");assert.match(await detail.innerText(),/0.000 · Equal/);
    assert.equal((await table.locator("tbody tr").allInnerTexts()).every(t=>t.includes("0.000")&&t.includes("Equal")),true);
    await live("scale_100",1,6);await ask("only_action");assert.match(await detail.innerText(),/only legal action/);assert.ok(await table.count()===0);assert.ok(await picker.isHidden());
    await live("scale_100",11,2);
    await page.route("**/breakdown",route=>route.fulfill({status:503,json:{error:"Temporary service issue"}}),{times:1});
    await scores.click();await detail.getByRole("button",{name:"Retry score breakdown"}).click();await table.waitFor();
    await slider.fill("1");
    let resume,seen;const caught=new Promise(r=>{seen=r}),gate=new Promise(r=>{resume=r});
    await page.route("**/breakdown",async route=>{const response=await route.fetch();seen();await gate;await route.fulfill({response}).catch(()=>{})},{times:1});
    await scores.click();await caught;await slider.fill("2");resume();
    assert.ok(await detail.isHidden());await scores.click();await table.waitFor();assert.match(await detail.innerText(),/\+2.205/);
    for(const [path,n,status,text] of [[old,1,"unknown_model","no policy weights"],[net,3,"ok","Neural log-score difference"],[extreme,1,"numeric_limit","Numerical precision"]]){
      if(!path)continue;await archive(await fs.readFile(path),n);await ask(status);
      assert.ok((await detail.innerText()).includes(text));assert.equal(await table.count(),status==="ok"?1:0);
      if(status==="unknown_model")assert.ok(!(await detail.innerText()).includes("%"));
    }
    console.log("Verified weighted scores against exact selected/alternative actions, ties, forced decisions, archives, unloaded/failed/stale requests, keyboard and narrow layout.");
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
