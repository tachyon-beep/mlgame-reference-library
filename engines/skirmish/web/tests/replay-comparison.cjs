// Pass a replay made with --reference-checkpoint and a different installed Reference.
const assert=require("node:assert/strict");
const fs=require("node:fs/promises");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const [base,file]=process.argv.slice(2);
async function run(){
  const raw=await fs.readFile(file),replay=JSON.parse(raw);
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({reducedMotion:"reduce"}),errors=[];
    page.on("pageerror",e=>errors.push(e.message));
    const cat=await(await page.request.get(new URL("/api/policies",base).href)).json();
    const seq=replay.decisions.findIndex(d=>d.side===replay.reference_side&&d.legal.length>1)+1;
    assert.ok(seq>0);await page.goto(base);await page.waitForSelector("#fight:enabled");
    const wait=page.waitForResponse(r=>r.url().endsWith("/api/replays/inspect"));
    await page.getByLabel("Open replay").setInputFiles({name:"foreign.json",mimeType:"application/json",buffer:raw});
    const verified=await(await wait).json(),actor=verified.policy_provenance.reference;
    assert.equal(verified.can_continue,false);
    assert.notEqual(actor.model_sha256,cat.policy_provenance.reference.model_sha256);
    await page.getByRole("slider",{name:/Decision/}).fill(String(seq));
    await page.locator("#decisions summary").click();
    const control=page.getByLabel("Compare policies here"),message=page.locator("#compare-message");
    const table=page.locator(".policy-table");
    const options=await control.locator("option").evaluateAll(items=>items.map(i=>i.value).filter(Boolean));
    assert.ok(options.includes("reference"));
    // The slower first score must never overwrite the subsequent selection.
    let ready,release,settled;
    const arrived=new Promise(resolve=>ready=resolve),gate=new Promise(resolve=>release=resolve),finished=new Promise(resolve=>settled=resolve);
    await page.route("**/api/replays/decisions/*/compare?policy=reference&*",async route=>{
      try{const resp=await route.fetch();assert.ok(resp.ok());ready();await gate;await route.fulfill({response:resp})}
      finally{settled()}
    },{times:1});
    await control.selectOption("reference");await arrived;
    const other=options.find(id=>id!=="reference");
    const response=page.waitForResponse(r=>r.url().includes("/compare?policy="+encodeURIComponent(other)+"&"));
    await control.selectOption(other);const result=await(await response).json();await table.waitFor();
    release();await finished;
    assert.equal(result.sequence,seq);assert.equal(result.side,replay.reference_side);
    assert.equal(result.installed.model_sha256,cat.policy_provenance[other].model_sha256);
    assert.equal(result.recorded.model_sha256,actor.model_sha256);
    assert.deepEqual(result.choices.map(c=>c.action),replay.decisions[seq-1].legal);
    assert.equal(await control.inputValue(),other);
    assert.match(await message.textContent(),new RegExp(result.installed.model_sha256.slice(0,12)));
    await control.selectOption("reference");
    await page.waitForFunction(()=>document.querySelector(".policy-table th:last-child")?.textContent==="Installed Reference");
    assert.deepEqual(await table.locator("th").allTextContents(),["Action","Recorded Reference","Installed Reference"]);
    assert.match(await message.textContent(),new RegExp(actor.model_sha256.slice(0,12)));
    assert.match(await message.textContent(),new RegExp(cat.policy_provenance.reference.model_sha256.slice(0,12)));
    assert.equal(await page.locator("#count").textContent(),String(seq));assert.deepEqual(errors,[]);
    console.log("Archived Reference compared with same-name installed weights on its recorded seat; late selection preserved.");
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
