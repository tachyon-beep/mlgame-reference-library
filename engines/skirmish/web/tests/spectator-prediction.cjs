// python3 scripts/browser_check.py --lineup scales web/tests/spectator-prediction.cjs
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const base=process.argv[2];
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({hasTouch:true,reducedMotion:"reduce"});
    const menu=page.locator("#veteran-openings"),pick=page.getByRole("combobox",{name:"Your prediction",exact:true}),feedback=page.locator("#prediction-result");
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    let requests=0;page.on("request",()=>requests++);
    async function preset(label){
      if(!await menu.evaluate(d=>d.open))await menu.locator("summary").click();
      await menu.getByRole("link",{name:label,exact:true}).click();await at(1);
      await pick.waitFor({timeout:2500});assert.equal(await pick.inputValue(),"");assert.ok(await feedback.isHidden());
    }
    const presets=[
      ["Veteran ×0","Hold position","B1 holds position.",true],
      ["Veteran ×1","Aim","B1 moves to East barricade via walk.",false],
      ["Veteran ×1 · different seed","Move to East gantry (ladder)","B1 moves to East gantry via ladder.",true],
    ];
    let archive;
    for(const [width,height] of [[390,844],[1280,720]]){
      await page.setViewportSize({width,height});await page.goto(base);await page.locator("#fight:enabled").waitFor();
      for(const [policy,guess,outcome,matched] of presets){
        await preset(policy);await page.locator("#present").tap();
        const choices=await pick.locator("option").allTextContents();
        assert.equal(choices.length,6);assert.deepEqual(choices.slice(1),["B1 · Hold position","B1 · Move to East gate (flat route)","B1 · Move to East barricade (flat route)","B1 · Move to East gantry (ladder)","B1 · Aim"]);
        for(const el of [pick,page.locator("#step"),page.locator("#caption")]){
          const box=await el.boundingBox();assert.ok(box&&box.width>0&&box.x>=0&&box.y>=0&&box.x+box.width<=width+1&&box.y+box.height<=height+1);
        }
        const before=requests;
        await page.locator("#available-actions > summary").tap();
        await page.getByRole("button",{name:/Locate on board: Move to East gate/}).tap();
        assert.equal(await pick.inputValue(),"");
        await pick.focus();await page.keyboard.press("Home");
        for(let i=0;i<choices.indexOf("B1 · "+guess);i++)await page.keyboard.press("ArrowDown");
        assert.equal(await pick.locator("option:checked").innerText(),"B1 · "+guess);
        assert.equal(requests,before);await at(1);
        if(width===390&&policy==="Veteran ×0"){
          await page.reload();await at(1);assert.equal(await pick.locator("option:checked").innerText(),"B1 · "+guess);
          if(!await page.locator("body.presenting").count())await page.locator("#present").tap();
        }
        await page.locator("#step").tap();await at(2);
        assert.ok(await pick.isHidden());assert.equal(await page.locator("#caption-action").innerText(),outcome);
        assert.equal(await feedback.getAttribute("role"),"status");assert.equal(await feedback.getAttribute("aria-live"),"polite");
        const answer=await feedback.innerText();assert.ok(answer.includes("B1 would "+guess[0].toLowerCase()+guess.slice(1)));
        assert.ok(answer.endsWith(matched?"That matched.":"B1 chose differently."));
        const box=await feedback.boundingBox();assert.ok(box&&box.y>=0&&box.y+box.height<=height+1&&box.x+box.width<=width+1);
        if(policy==="Veteran ×0")assert.equal(await page.locator("#caption-alternatives").innerText(),"Could move or aim.");
        await page.locator("#present").tap();
        await page.reload();await at(2);assert.equal(await feedback.innerText(),answer);
        await page.locator("#decision-position").fill("1");assert.ok(await pick.isHidden());assert.ok(await feedback.isHidden());
        await page.locator("#decision-position").fill("2");assert.equal(await feedback.innerText(),answer);
        if(!archive)archive=await(await page.request.get(new URL(await page.locator("#replay").getAttribute("href"),base).href)).body();
      }
      await preset("Veteran ×0");await page.locator("#step").click();await at(2);assert.ok(await feedback.isHidden());
    }
    await page.getByLabel("Open replay").setInputFiles({name:"recording.json",mimeType:"application/json",buffer:archive});
    await at(0);await page.locator("#decision-position").fill("1");assert.ok(await pick.isHidden());
    await page.locator("#decision-position").fill("2");assert.ok(await feedback.isHidden());
    await page.goto(new URL("/?opponent=scale_0&seed=11",base).href);await page.getByRole("button",{name:"Start & step"}).click();await at(1);
    assert.ok(await pick.isHidden());assert.ok(await feedback.isHidden());
    console.log("Verified optional pre-action picks, five legal options, all three live outcomes, mobile/desktop, keyboard, refresh, rewind, nonpreset and import.");
  }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
