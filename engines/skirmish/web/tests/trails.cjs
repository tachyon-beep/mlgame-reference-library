// Run against rules v5 using scripts/browser_check.py.
const assert=require("node:assert/strict");
const {createHash}=require("node:crypto");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const base=process.argv[2];
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({viewport:{width:1280,height:875},reducedMotion:"reduce"});
    const errors=[];page.on("pageerror",e=>errors.push(e.message));
    const picker=page.getByLabel("Movement trail"),summary=page.locator("#trail-summary");
    const slider=page.getByRole("slider",{name:/Decision/});
    const image=async()=>createHash("sha256").update(await page.locator("#board").evaluate(c=>c.toDataURL())).digest("hex");
    const at=n=>page.waitForFunction(n=>document.querySelector("#count").textContent===String(n),n);
    const step=async n=>{await page.getByRole("button",{name:"Step",exact:true}).click();await at(n)};
    const seek=async n=>{await slider.fill(String(n));await at(n)};
    let openingChances;
    for(const [name,seed,caption,chance,highest] of [
      ["Stairs",641000031,/via stairs/,"13.9%","77.0%"],
      ["Ladder",641000084,/via ladder/,"9.0%","81.4%"],
      ["Hold position",641000035,/B1 holds position/,"6.7%","22.5%"]
    ]){
      await page.goto(new URL("/?opponent=veteran",base).href);
      await page.locator("#veteran-openings summary").click();
      await page.getByRole("link",{name,exact:true}).click();
      await page.waitForSelector("#fight:enabled");
      assert.equal(await page.locator("#seed-input").inputValue(),String(seed));
      assert.equal(await page.locator("#opponent").inputValue(),"veteran");
      await at(0);
      await page.getByRole("button",{name:"Start & step",exact:true}).click();
      await at(1);
      await page.locator("#decisions summary").click();
      const actions=await page.locator(".choices-list li").evaluateAll(rows=>rows.map(r=>[
        r.querySelector("span").textContent,r.querySelector("strong").textContent]));
      if(openingChances)assert.deepEqual(actions,openingChances);else openingChances=actions;
      if(name!=="Hold position")await step(2);
      assert.match(await page.locator("#caption").textContent(),caption);
      const sampled=page.locator(".decision-pick:not(.same-draw)");
      const picked=await page.locator(".choices-list .selected-action span").textContent();
      const explanation="Veteran picked "+picked+". Its chance in this draw was "+chance+". The highest chance was "+highest+".";
      assert.equal(await sampled.textContent(),explanation);
      if(name==="Hold position"){
        await page.getByLabel("Compare policies here").selectOption("rookie");
        await page.locator(".policy-table").waitFor();
        assert.equal(await sampled.textContent(),explanation,"The probability belongs to Veteran after comparing Rookie");
        assert.equal(await page.locator(".policy-table .selected-action td").nth(1).textContent(),"6.7% Played");
      }
      assert.equal(await page.locator("#veteran-openings").isVisible(),false);
    }
    await page.goto(new URL("/?opponent=veteran&seed=269000061",base).href);
    await page.getByRole("button",{name:"Start & step",exact:true}).click();
    await at(1);
    assert.equal((await page.locator("#mode").textContent()).trim(),"Paused");
    await step(2);
    assert.match(await page.locator("#caption").textContent(),/via stairs/);
    await page.locator("#decisions summary").click();
    assert.match(await page.locator(".selected-action").textContent(),/Move to East platform \(stairs\)/);
    async function open(seed,opponent,fighter){
      await page.goto(new URL("/?opponent="+opponent+"&seed="+seed,base).href);
      await page.getByRole("button",{name:"Fight",exact:true}).click();
      await page.getByRole("button",{name:"Pause",exact:true}).click();await at(0);
      assert.equal(await picker.inputValue(),"");assert.ok(await summary.isHidden());
      await picker.selectOption({label:fighter});assert.match(await summary.textContent(),/No moves yet/);
    }
    await open(269000061,"veteran","B1");
    await step(1);const first=await image();assert.match(await summary.textContent(),/flat 1.*#1.*East gate → East stairwell/);
    await step(2);const second=await image();assert.match(await summary.textContent(),/flat 1 · stairs 1.*#2.*East stairwell → East platform \(stairs\)/);
    await picker.selectOption("");const off=await image();assert.ok(second!==off);assert.ok(await summary.isHidden());
    await picker.selectOption({label:"B2"});assert.match(await summary.textContent(),/B2 at East loading bay · No moves yet/);
    await picker.selectOption({label:"B1"});assert.equal(await image(),second);
    await seek(1);assert.equal(await image(),first);assert.doesNotMatch(await summary.textContent(),/stairs 1/);
    await page.reload();await at(2);assert.equal(await picker.inputValue(),"2");assert.equal(await image(),second);
    if(process.env.TRAIL_SCREENSHOT)await page.screenshot({path:process.env.TRAIL_SCREENSHOT});
    const replayUrl=new URL(await page.locator("#replay").getAttribute("href"),base).href;
    const doc=await(await page.request.get(replayUrl)).json();
    await page.getByLabel("Open replay").setInputFiles({name:"partial.json",mimeType:"application/json",buffer:Buffer.from(JSON.stringify(doc))});
    await page.getByText("Partial replay",{exact:true}).first().waitFor();await at(0);
    assert.match(await summary.textContent(),/No moves yet/);
    await seek(2);assert.equal(await image(),second);
    await page.locator("#decisions summary").click();
    assert.match(await page.locator(".selected-action").textContent(),/Move to East platform \(stairs\)/);
    await page.setViewportSize({width:375,height:812});
    assert.ok(await picker.isVisible());assert.ok(await summary.isVisible());
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    const fit=await page.evaluate(()=>{
      const picker=document.querySelector("#trail-picker").getBoundingClientRect(),key=document.querySelector(".map-key").getBoundingClientRect();
      return picker.right<=key.left&&picker.height>=24;
    });assert.ok(fit);
    if(process.env.TRAIL_MOBILE_SCREENSHOT)await page.screenshot({path:process.env.TRAIL_MOBILE_SCREENSHOT});
    await open(269000068,"veteran","B1");await step(1);await step(2);
    assert.match(await summary.textContent(),/flat 1 · ladder 1.*East quay → East gantry \(ladder\)/);
    await open(269000028,"rookie","B2");await step(1);await step(2);
    assert.match(await summary.textContent(),/flat 1 · ladder 1.*East quay → East gantry/);
    await page.locator("#decisions summary").click();
    assert.match(await page.locator(".selected-action").textContent(),/Move to East gantry \(ladder\)/);
    await page.getByLabel("Compare policies here").selectOption("veteran");
    const table=page.locator(".policy-table");await table.waitFor();
    assert.ok(await table.getByRole("cell",{name:/East gantry \(ladder\)/}).isVisible());
    assert.ok(await table.getByRole("cell",{name:/East barricade \(flat route\)/}).isVisible());
    assert.ok(await table.getByRole("cell",{name:/Hold position/}).isVisible());
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await open(269000028,"veteran","B2");await step(1);await step(2);
    assert.match(await summary.textContent(),/flat 2.*East quay → East barricade/);
    await page.locator("#decisions summary").click();
    assert.match(await page.locator(".selected-action").textContent(),/Move to East barricade \(flat route\)/);
    assert.deepEqual(errors,[]);
    console.log("Movement trails verified in Chromium: flat/stairs/ladder branches, paired seed, per-fighter filters, exact rewind/restore/import canvas, and mobile.");
  }finally{await browser.close()}
}
run().catch(error=>{console.error(error);process.exitCode=1});
