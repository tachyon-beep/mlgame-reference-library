// Run against the shipped v5 tiers, or the frozen v3/v4 Veteran lineup.
// node web/tests/moments.cjs http://127.0.0.1:8000
const assert = require("node:assert/strict");
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || "playwright");
const origin = process.argv[2];
if (!origin) throw new Error("Pass the local demo URL.");
const path = suffix => new URL(suffix,origin).href;
const legacy = {seed:71000001, injury:24, recovery:39, caption:"B1 recovery: flesh wound.",
  die:2, removals:[52,86], final:97, result:"Reference wins"};
const fixtures = {
  3:legacy, 4:legacy,
  5:{seed:71000009, injury:18, recovery:47, caption:"A1 recovery: serious injury.",
    die:1, removals:[64,89], final:100, result:"Draw · round limit"}
};

async function run() {
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try {
    const page=await browser.newPage({viewport:{width:1240,height:900},reducedMotion:"reduce"});
    const errors=[];
    let liveSteps=0;
    page.on("pageerror",error=>errors.push(error.message));
    page.on("request",request=>{if(request.url().endsWith("/step"))liveSteps++});
    const catalog=await(await page.request.get(path("/api/policies"))).json();
    const fixture=fixtures[catalog.rules_version];
    assert.ok(fixture&&catalog.opponents.some(p=>p.id==="veteran"),"Requires a v3, v4 or v5 Veteran checkpoint");
    await page.goto(path("/?opponent=veteran&seed="+fixture.seed));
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
      await find.waitFor();
      assert.equal(Number(await slider.inputValue()),index,kind+" search: "+await progress.textContent());
    }
    await type.selectOption("recovery");
    const step=page.waitForResponse(response=>response.url().endsWith("/step"));
    await find.click();
    await step;
    await page.getByRole("button",{name:"Cancel",exact:true}).click();
    await page.waitForFunction(()=>document.querySelector("#moment-go").textContent==="Find next");
    const cancelled=Number(await slider.inputValue());
    assert.ok(cancelled>0&&cancelled<fixture.recovery);
    assert.match(await progress.textContent(),/Search paused/);
    assert.equal(await page.locator("#mode").textContent(),"Paused");
    await findAt("recovery",fixture.recovery);
    assert.ok((await page.locator("#caption").textContent()).includes(fixture.caption));
    assert.ok((await page.locator(".choices-list .selected-action").textContent()).includes("Keep die "+fixture.die));
    assert.equal(await progress.textContent(),"Assisted recovery choice at decision "+fixture.recovery+".");
    assert.ok(await page.locator("#compare-policy").isEnabled());
    const atChoice=liveSteps;
    await slider.fill("0");
    await findAt("injury",fixture.injury);
    await findAt("recovery",fixture.recovery);
    assert.equal(liveSteps,atChoice,"past-state review must not step the live endpoint");
    if(process.env.MOMENT_SCREENSHOT)await page.screenshot({path:process.env.MOMENT_SCREENSHOT,fullPage:true});
    await page.setViewportSize({width:375,height:812});
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    for(const index of fixture.removals)await findAt("removal",index);
    await findAt("recovery",fixture.final);
    assert.equal(await progress.textContent(),"Battle finished without a later matching event.");
    assert.equal(await page.locator("#mode").textContent(),"Final");
    assert.ok(await page.getByRole("button",{name:"Match complete",exact:true}).isDisabled());
    const terminalSteps=liveSteps, resultText=await page.locator("#result").textContent();
    assert.equal(resultText,fixture.result);
    await find.click();
    assert.equal(await progress.textContent(),"No later matching event in this battle.");
    await slider.fill(String(fixture.recovery));
    assert.ok(await page.locator("#result").isHidden());
    await page.getByRole("button",{name:"Return to result",exact:true}).click();
    assert.equal(await slider.inputValue(),String(fixture.final));
    assert.ok(await page.locator("#result").isVisible());
    assert.equal(await page.locator("#result").textContent(),resultText);
    assert.equal(liveSteps,terminalSteps,"returning to a finished result must not request a live step");
    const replayPath=await page.locator("#replay").getAttribute("href");
    const searched=await(await page.request.get(path(replayPath))).json();
    const twin=await(await page.request.post(path("/api/matches"),{data:{seed:fixture.seed,opponent:"veteran"}})).json();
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
    await findAt("recovery",fixture.recovery);
    assert.ok(await page.locator("#compare-controls").isHidden());
    await slider.fill(String(fixture.final));await find.click();
    assert.match(await progress.textContent(),/No later matching event in this recording/);
    await importReplay({...searched,decisions:[]});await find.click();
    assert.match(await progress.textContent(),/No later matching event/);
    assert.equal(liveSteps,beforeImports,"imported search must resolve zero new live decisions");
    assert.deepEqual(errors,[]);
    console.log("Presenter moment checks passed. Rules v"+catalog.rules_version+", seed "+fixture.seed+
      ", recovery decision "+fixture.recovery+", complete "+searched.decisions.length+"-decision replay identical.");
  }finally{await browser.close()}
}
run().catch(error=>{console.error(error);process.exitCode=1});
