// python3 scripts/browser_check.py --lineup scales web/tests/scales.cjs
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const study=require("../../experiments/policy_scale_v5/results/summary.json");
const base=process.argv[2];
const scaleIds=["scale_0","scale_25","scale_50","scale_75","scale_100"];
const url=path=>new URL(path,base).href;

async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({reducedMotion:"reduce"});
    const errors=[];page.on("pageerror",e=>errors.push(e.message));
    const catalog=await(await page.request.get(url("/api/policies"))).json();
    assert.equal(catalog.lineup,"scales");
    const scales=catalog.opponents.filter(row=>Number.isFinite(row.weight_scale));
    assert.deepEqual(scales.map(row=>row.id),scaleIds);
    await page.goto(base);await page.waitForSelector("#fight:enabled");
    const picker=page.getByLabel("Opponent policy");
    assert.equal(await picker.inputValue(),catalog.local_opponent||scales[0].id);
    assert.equal(await page.locator("#seed-input").inputValue(),"");
    const openings=page.locator("#veteran-openings");
    if(catalog.local_opponent||catalog.reference.checkpoint){
      assert.ok(await openings.isHidden());
    }else{
      await picker.focus();await page.keyboard.press("Tab");
      assert.ok(await openings.locator("summary").evaluate(el=>el===document.activeElement));
      await page.keyboard.press("Enter");
      const examples=await openings.locator("a").evaluateAll(links=>links.map(link=>link.href));
      assert.equal(examples.length,2);
      for(const [i,expected] of [[0,"B1 holds position."],[1,"B1 moves to East barricade via walk."]]){
        await page.goto(base);await page.waitForSelector("#fight:enabled");
        await picker.focus();await page.keyboard.press("Tab");await page.keyboard.press("Enter");
        for(let j=0;j<=i;j++)await page.keyboard.press("Tab");
        assert.equal(await page.evaluate(()=>document.activeElement.href),examples[i]);
        await page.keyboard.press("Enter");
        const go=page.getByRole("button",{name:"Play to decision 2"});
        await go.waitFor();await go.focus();await page.keyboard.press("Enter");
        await page.waitForFunction(()=>document.querySelector("#decisions").open&&document.querySelector("#count").textContent==="2");
        assert.equal(await page.locator("#caption-action").innerText(),expected);
        assert.equal(await page.locator("#caption-alternatives").innerText(),i===0?"Could move or aim.":"");
        const replayURL=url(await page.locator("#replay").getAttribute("href"));
        const game=await(await page.request.get(replayURL)).json();
        assert.equal(game.seed,11);assert.equal(game.reference_side,0);
        assert.equal(game.decisions[0].event.text,"B1 moves to East quay via walk.");
        assert.equal(game.decisions[1].legal.length,5);
        const picked=game.decisions[1].choices.find(row=>row.action.kind===(i?"move":"hold")&&row.action.target===(i?"east":null));
        const expectedChance=i===0 ? 0.2 : 0.8142389449783607;
        assert.ok(Math.abs(picked.probability-expectedChance)<1e-8);
      }
      await page.goto(base);await page.waitForSelector("#fight:enabled");
    }
    if(catalog.local_opponent){
      assert.match(await page.locator("#learner-provenance").innerText(),/model [a-f0-9]{12}/);
      assert.doesNotMatch(await page.locator("#sample").innerText(),/held-out games/);
    }
    await picker.focus();await page.keyboard.press("Home");
    for(const [i,row] of scales.entries()){
      if(i)await page.keyboard.press("ArrowDown");
      assert.equal(await picker.inputValue(),row.id);
      assert.equal(await page.locator("#opp-name").innerText(),row.label);
      assert.match(await page.locator("#learner-provenance").innerText(),new RegExp(row.weight_parent+"’s learned weights"));
      const sample=await page.locator("#sample").innerText();
      if(catalog.reference.checkpoint){
        assert.equal(await page.locator("#rate").innerText(),"—");
        assert.match(sample,/Use Match series/);
      }else{
        const expected=study.demo.pooled[String(row.weight_scale)];
        assert.deepEqual(await page.locator(".records span").allInnerTexts(),[expected.wins+" W",expected.draws+" D",expected.losses+" L"]);
        assert.equal(await page.locator("#rate").innerText(),Math.round(expected.win_rate*100)+"%");
        assert.match(sample,/1,024 held-out games · Fixed demo arena · 512 seeds, both deployments/);
      }
    }
    const opened=page.waitForResponse(r=>r.url().endsWith("/api/matches")&&r.request().method()==="POST");
    await page.locator("#fight").focus();await page.keyboard.press("Enter");
    const started=await opened;assert.ok(started.ok());
    assert.equal((await started.json()).opponent,"scale_100");
    assert.equal(started.request().postDataJSON().seed,undefined);
    await page.locator("#pause").click();

    await page.getByRole("link",{name:"Match series"}).click();await page.waitForSelector("#run:enabled");
    assert.equal(await page.getByLabel("First opponent").inputValue(),"scale_0");
    assert.equal(await page.getByLabel("Second opponent").inputValue(),catalog.local_opponent||"scale_100");
    const intro=await page.locator(".series-intro").innerText();
    if(!catalog.local_opponent)assert.match(intro,/same trained Veteran policy/);
    else await page.getByLabel("Second opponent").selectOption("scale_100");
    await page.getByLabel("Starting seed").fill("913760000");await page.getByLabel("Number of seeds").fill("1");
    await page.locator("#run").focus();await page.keyboard.press("Enter");
    const links=page.locator(".game-result");await links.nth(3).waitFor();
    for(const [i,href] of (await links.evaluateAll(rows=>rows.map(row=>row.href))).entries()){
      const params=new URL(href).searchParams;
      assert.equal(params.get("opponent"),i<2?"scale_0":"scale_100");
      assert.equal(params.get("series_identity"),catalog.series_identity);
      assert.equal(params.get("seed"),"913760000");assert.equal(params.get("reference_side"),String(i%2));
    }
    const fixture=page.locator("#fixtures details");
    await fixture.locator("summary").focus();await page.keyboard.press("Enter");
    const share=fixture.locator("a").first();await share.waitFor();
    const query=new URL(await share.getAttribute("href"),base).searchParams;
    const popup=page.waitForEvent("popup");await share.focus();await page.keyboard.press("Enter");
    const game=await popup;
    await game.getByRole("button",{name:"Play to decision "+query.get("decision")}).click();
    await game.waitForFunction(n=>document.querySelector("#count").textContent===n,query.get("decision"));
    assert.equal(await game.getByLabel("Opponent policy").inputValue(),query.get("opponent"));
    await game.locator("#decisions summary").click();
    if(await game.locator("#compare-controls").isHidden())await game.locator("#decisions summary").click();
    await game.getByLabel("Compare policies here").selectOption("scale_100");
    await game.locator(".policy-table").waitFor();assert.equal(await game.locator(".selected-action").count(),1);
    assert.equal(await game.locator(".policy-table th").last().innerText(),"Veteran ×1");
    const replayPath=await game.locator("#replay").getAttribute("href");
    const replay=await(await game.request.get(url(replayPath))).body();
    await game.getByLabel("Open replay").setInputFiles({name:"scale.json",mimeType:"application/json",buffer:replay});
    await game.waitForFunction(()=>document.querySelector("#mode").textContent==="Partial replay");
    assert.equal(await game.locator("#opp-name").innerText(),"Veteran ×0");
    assert.deepEqual(errors,[]);
    console.log("Verified five scale labels and evidence, blank fresh fight, four seat links, keyboard decision launch, live comparison and replay.");
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
