// Run against a local demo.py using the frozen v3 presenter checkpoints.
// node web/tests/moments.cjs http://127.0.0.1:8000
const assert = require("node:assert/strict");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");
const origin = process.argv[2];
if (!origin) throw new Error("Pass the local demo URL.");
const path = suffix => new URL(suffix,origin).href;

async function run() {
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try {
    const page=await browser.newPage({viewport:{width:1240,height:900},reducedMotion:"reduce"});
    const errors=[];
    let liveSteps=0;
    page.on("pageerror",error=>errors.push(error.message));
    page.on("request",request=>{if(request.url().endsWith("/step"))liveSteps++});
    await page.goto(path("/?opponent=veteran&seed=71000001"));
    await page.getByRole("button",{name:"Fight",exact:true}).click();
    await page.getByRole("button",{name:"Pause",exact:true}).click();
    const slider=page.getByRole("slider",{name:/Decision/});
    const find=page.getByRole("button",{name:"Find next",exact:true});
    const type=page.getByLabel("Next event",{exact:true});
    const progress=page.locator("#moment-progress");
    await page.locator("#moments summary").click();
    async function findAt(kind,index) {
      await type.selectOption(kind);
      await find.click();
      await page.waitForFunction(n=>document.querySelector("#moment-go").textContent==="Find next"&&Number(document.querySelector("#count").textContent)===n,index);
    }
    await type.selectOption("recovery");
    const step=page.waitForResponse(response=>response.url().endsWith("/step"));
    await find.click();
    await step;
    await page.getByRole("button",{name:"Cancel",exact:true}).click();
    await page.waitForFunction(()=>document.querySelector("#moment-go").textContent==="Find next");
    const cancelled=Number(await slider.inputValue());
    assert.ok(cancelled>0&&cancelled<39);
    assert.match(await progress.textContent(),/Search paused/);
    assert.equal(await page.locator("#mode").textContent(),"Paused");
    await findAt("recovery",39);
    assert.match(await page.locator("#caption").textContent(),/B1 recovery: flesh wound/);
    assert.match(await page.locator(".choices-list .selected-action").textContent(),/Keep die 2/);
    assert.match(await progress.textContent(),/Assisted recovery choice at decision 39/);
    assert.ok(await page.locator("#compare-policy").isEnabled());
    const atChoice=liveSteps;
    await slider.fill("0");
    await findAt("injury",24);
    await findAt("recovery",39);
    assert.equal(liveSteps,atChoice,"past-state review must not step the live endpoint");
    if(process.env.MOMENT_SCREENSHOT)await page.screenshot({path:process.env.MOMENT_SCREENSHOT,fullPage:true});
    await page.setViewportSize({width:375,height:812});
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await findAt("removal",52);
    await findAt("removal",86);
    await findAt("recovery",97); // No further choice exists; end with the actual battle result.
    assert.match(await progress.textContent(),/Battle finished without/);
    assert.equal(await page.locator("#mode").textContent(),"Final");
    const replayPath=await page.locator("#replay").getAttribute("href");
    const searched=await(await page.request.get(path(replayPath))).json();
    const twin=await(await page.request.post(path("/api/matches"),{data:{seed:71000001,opponent:"veteran"}})).json();
    let outcome;
    for(let after=0;after<searched.decisions.length;after++){
      outcome=await(await page.request.post(path("/api/matches/"+twin.id+"/step"),{data:{after}})).json();
    }
    assert.ok(outcome.state.done);
    const ordinary=await(await page.request.get(path("/api/matches/"+twin.id+"/replay"))).json();
    assert.deepEqual(searched,ordinary,"all actions, probabilities, rolls and states must match ordinary stepping");
    const file=page.getByLabel("Open replay");
    async function importReplay(document) {
      await file.setInputFiles({name:"saved.json",mimeType:"application/json",buffer:Buffer.from(JSON.stringify(document))});
      await page.waitForFunction(n=>Number(document.querySelector("#decision-position").max)===n&&document.querySelector("#mode").textContent.includes("replay")&&document.querySelector("#count").textContent==="0",document.decisions.length);
    }
    await importReplay(searched);
    const beforeImports=liveSteps;
    await findAt("recovery",39);
    assert.ok(await page.locator("#compare-controls").isHidden());
    await slider.fill("97");await find.click();
    assert.match(await progress.textContent(),/No later matching event in this recording/);
    await importReplay({...searched,decisions:[]});await find.click();
    assert.match(await progress.textContent(),/No later matching event/);
    assert.equal(liveSteps,beforeImports,"imported search must resolve zero new live decisions");
    assert.deepEqual(errors,[]);
    console.log("Presenter moment checks passed. Seed 71000001, recovery decision 39, complete "+searched.decisions.length+"-decision replay identical.");
  }finally{await browser.close()}
}
run().catch(error=>{console.error(error);process.exitCode=1});
