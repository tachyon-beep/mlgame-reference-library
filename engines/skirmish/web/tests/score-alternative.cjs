// --lineup scales --reference-checkpoint experiments/external_gym/results/actors.json --reference-key 516101:trained
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({viewport:{width:390,height:844}}),base=process.argv[2];
    page.setDefaultTimeout(6000);
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    const picker=page.getByRole("combobox",{name:"Compare action scores with"}),scores=page.locator("#score-toggle");
    const output=page.locator("#score-output");
    const query=r=>new URL(r.url()).pathname.endsWith("/breakdown");
    async function open(){
      const panel=page.locator("#decisions");if(!await panel.evaluate(e=>e.open))await panel.locator("summary").click();
      await scores.click();await output.getByText(/^Most likely alternative/).waitFor();
    }
    await page.goto(new URL("/?opponent=scale_25&seed=198205152417100&reference_side=0",base).href);
    await page.getByRole("button",{name:"Start & step"}).click();await at(1);
    for(let i=2;i<=42;i++){await page.locator("#step").click();await at(i)}
    const url=new URL(await page.locator("#replay").getAttribute("href"),base);
    const buffer=await(await page.request.get(url.href)).body(),record=JSON.parse(buffer).decisions[41];
    const slot=record.legal.findIndex(a=>a.kind==="aim"&&a.fighter===record.action.fighter);
    assert.ok(slot>=0);
    await open();
    assert.match(await output.innerText(),/Most likely alternative — A2 · Crawl to West platform/);
    assert.equal(await picker.locator("option").count(),record.legal.length-1);
    assert.equal(await picker.locator("option").filter({hasText:"Reload rifle"}).count(),0);
    assert.equal(await picker.evaluate(e=>e.getBoundingClientRect().right<=innerWidth),true);
    for(const method of ["GET","POST"]){
      if(method==="POST"){
        await page.getByLabel("Open replay").setInputFiles({name:"reload.json",mimeType:"application/json",buffer});
        await at(0);await page.locator("#decision-position").fill("42");await open();
      }
      const arrival=page.waitForResponse(query);await picker.focus();await picker.selectOption({label:"A1 · Aim"});
      const r=await arrival;assert.equal(r.request().method(),method);
      assert.equal(new URL(r.url()).searchParams.get("alternative_slot"),String(slot));
      await output.getByText(/^Your alternative — A1 · Aim · 11.1%/).waitFor();
      assert.match(await output.innerText(),/\+1\.150/);assert.ok(!/Fighter has an empty rifle/.test(await output.innerText()));
      assert.ok(await picker.evaluate(e=>e===document.activeElement));
      await picker.press("Home");await output.getByText(/^Most likely alternative — A2/).waitFor();
      assert.ok(await picker.evaluate(e=>e===document.activeElement));
    }
    // A comparison response for a different legal slot must never be presented as Aim.
    await page.route("**/breakdown?alternative_slot=*",async route=>{
      const url=new URL(route.request().url());url.search="";
      const other=await route.fetch({url:url.href});await route.fulfill({response:other});
    },{times:1});
    await picker.selectOption(String(slot));await output.getByText(/Unexpected comparison action/).waitFor();
    assert.equal(await output.locator("table").count(),0);
    await picker.selectOption("");await output.getByText(/^Most likely alternative — A2/).waitFor();
    let resume,seen;
    const gate=new Promise(r=>{resume=r}),started=new Promise(r=>{seen=r});
    await page.route("**/breakdown?alternative_slot=*",async route=>{
      const response=await route.fetch();seen();await gate;await route.fulfill({response}).catch(()=>{});
    },{times:1});
    await picker.selectOption(String(slot));await started;
    assert.equal(await output.locator("table").count(),0);
    await picker.selectOption("");resume();await output.getByText(/^Most likely alternative — A2/).waitFor();
    await page.locator("#decision-position").fill("41");assert.ok(await picker.isHidden());
    await page.goto(new URL("/?opponent=scale_0&seed=216249992380840&reference_side=0",base).href);
    await page.getByRole("button",{name:"Start & step"}).click();await at(1);
    for(let i=2;i<=22;i++){await page.locator("#step").click();await at(i)}
    await open();await picker.selectOption("1");
    await output.getByText(/^Your alternative — A1 · Move to West quay/).waitFor();
    assert.match(await output.innerText(),/identical input features.*equal chances/);
    assert.doesNotMatch(await output.innerText(),/integrated gradients/i);
    console.log("Verified identical-input moves and selected legal alternative, focus, phone layout, rapid reset, seek and archived comparison for #42.");
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
