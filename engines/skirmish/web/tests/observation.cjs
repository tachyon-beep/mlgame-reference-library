// Run on either lineup using scripts/browser_check.py web/tests/observation.cjs.
const assert=require("node:assert/strict");
const fs=require("node:fs/promises");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const base=process.argv[2];
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({reducedMotion:"reduce"}),errors=[];
    page.on("pageerror",e=>errors.push(e.message));
    const cat=await(await page.request.get(new URL("/api/policies",base).href)).json();
    const guest=cat.lineup==="gym",opponent=guest?"trained":"veteran",seed=269000061;
    await page.goto(new URL("/?opponent="+opponent+"&seed="+seed,base).href);
    const observation=page.getByRole("link",{name:"Save observation",exact:true});
    const slider=page.getByRole("slider",{name:/Decision/});
    const count=n=>page.waitForFunction(n=>Number(document.querySelector("#count").textContent)===n,n);
    await page.getByRole("button",{name:"Fight",exact:true}).click();await page.getByRole("button",{name:"Pause",exact:true}).click();
    assert.ok(await observation.isHidden());
    const frames=[];
    for(let n=1;n<=2;n++){
      const received=page.waitForResponse(r=>r.url().endsWith("/step"));await page.locator("#step").click();
      frames.push(await(await received).json());await count(n);
    }
    await page.locator("#decisions summary").click();
    const compare=page.getByLabel("Compare policies here");
    const choice=guest?"initial":"rookie";
    await compare.selectOption(choice);await page.locator(".policy-table").waitFor();
    async function download(sequence){
      assert.ok((await observation.getAttribute("href")).endsWith("/decisions/"+sequence+"/observation"));
      await observation.focus();
      const save=page.waitForEvent("download");await page.keyboard.press("Enter");
      const file=await save;assert.equal(file.suggestedFilename(),"decision-"+seed+"-"+sequence+".json");
      const obs=JSON.parse(await fs.readFile(await file.path(),"utf8"));
      const frame=frames[sequence-1];
      assert.equal(obs.format,"underhive-observation-v1");assert.equal(obs.decision,sequence);
      assert.equal(obs.side,frame.event.team);assert.equal(obs.rules_version,cat.rules_version);
      assert.deepEqual(obs.actions,frame.legal);assert.equal(obs.features.length,48);
      assert.ok(obs.features.every(row=>row.length===obs.feature_names.length));
      assert.deepEqual(obs.action_mask.map(Number),Array.from({length:48},(_,i)=>Number(i<frame.legal.length)));
      assert.ok(await observation.evaluate(el=>el===document.activeElement));await count(sequence);
      return obs;
    }
    const latest=await download(2);assert.ok(await page.locator(".policy-table").isVisible());
    await slider.fill("1");await count(1);const earlier=await download(1);
    assert.notDeepEqual(earlier.actions,latest.actions);assert.notDeepEqual(earlier.features,latest.features);
    await slider.fill("0");await count(0);assert.ok(await observation.isHidden());
    assert.equal(await page.locator("#observation").getAttribute("href"),null);
    const replay=await(await page.request.get(new URL(await page.locator("#replay").getAttribute("href"),base).href)).body();
    await page.getByLabel("Open replay").setInputFiles({name:"partial.json",mimeType:"application/json",buffer:replay});
    await page.getByText("Partial replay",{exact:true}).first().waitFor();await slider.fill("2");await count(2);
    await page.locator("#decisions summary").click();
    assert.ok(await page.locator(".choices-list").isVisible());assert.ok(await observation.isHidden());
    assert.equal(await page.locator("#observation").getAttribute("href"),null);
    assert.deepEqual(errors,[]);console.log((guest?"Gymnasium":"Tier")+" observation downloads match the pre-action matrix and legal slots for live decisions 2 and 1; imports and opening position hide the link.");
  }finally{await browser.close()}
}
run().catch(error=>{console.error(error);process.exitCode=1});
