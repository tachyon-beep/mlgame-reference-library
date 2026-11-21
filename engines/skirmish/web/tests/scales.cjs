// python3 scripts/browser_check.py --lineup scales web/tests/scales.cjs
const assert=require("node:assert/strict");
const {exhibitionRow,checkMeasured}=require("./exhibition-benchmark.cjs");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const study=require("../../experiments/policy_scale_v5/results/summary.json");
const base=process.argv[2];
const scaleIds=["scale_0","scale_25","scale_50","scale_75","scale_100"];
const url=path=>new URL(path,base).href;

async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({reducedMotion:"reduce",hasTouch:true});
    const errors=[];page.on("pageerror",e=>errors.push(e.message));
    const catalog=await(await page.request.get(url("/api/policies"))).json();
    assert.equal(catalog.lineup,"scales");
    const scales=catalog.opponents.filter(row=>Number.isFinite(row.weight_scale));
    assert.deepEqual(scales.map(row=>row.id),scaleIds);
    await page.goto(base);await page.waitForSelector("#fight:enabled");
    const picker=page.getByLabel("Opponent policy");
    assert.equal(await picker.inputValue(),catalog.local_opponent||catalog.named_opponents?.[0]||scales[0].id);
    assert.equal(await page.locator("#seed-input").inputValue(),"");
    const openings=page.locator("#veteran-openings");
    if(catalog.named_opponents?.length){
      assert.ok(await openings.isHidden());assert.equal(await openings.locator("a").count(),0);
      const stale=new URLSearchParams({opponent:"scale_100",seed:11,reference_side:0,decision:1,
        choice:'[2,"move","dock"]',predict:1,series_identity:"48e66c0b48c826ee496ca639aa1e0df965bafa43188e8d853d574c69969867d9"});
      await page.goto(url("/?"+stale));
      await page.waitForFunction(()=>document.querySelector("#error").textContent.includes("installed checkpoints"));
      assert.ok(await page.locator("#fight").isDisabled());assert.equal(await page.locator("#count").innerText(),"0");
      console.log("Custom scale lineup hides stock demonstrations and rejects a stale prediction link.");return;
    }
    if(catalog.local_opponent||catalog.reference.checkpoint){
      assert.ok(await openings.isHidden());
    }else{
      await picker.focus();await page.keyboard.press("Tab");
      assert.ok(await openings.locator("summary").evaluate(el=>el===document.activeElement));
      await page.keyboard.press("Enter");
      const examples=await openings.locator("a").evaluateAll(links=>links.map(link=>link.href));
      assert.equal(examples.length,3);
      assert.deepEqual(await openings.locator("a").allTextContents(),["Veteran ×0","Veteran ×1","Veteran ×1 · different seed"]);
      assert.doesNotMatch(await openings.innerText(),/hold|barricade|ladder/i);
      let common,previous;
      for(const [i,expected] of [[0,"B1 holds position."],[1,"B1 moves to East barricade via walk."]]){
        const q=new URL(examples[i]).searchParams;
        assert.equal(q.get("decision"),"1");assert.equal(q.get("choice"),'[2,"move","dock"]');
        if(i){
          await page.setViewportSize({width:390,height:844});await openings.locator("a").nth(i).tap();
        }else{
          await page.keyboard.press("Tab");assert.equal(await page.evaluate(()=>document.activeElement.href),examples[0]);
          await page.keyboard.press("Enter");
        }
        await page.waitForFunction(h=>location.href===h&&document.querySelector("#mode").textContent==="Paused",examples[i]);
        assert.equal(await page.locator("#count").innerText(),"1");
        assert.ok(!await page.locator("#decisions").evaluate(e=>e.open));
        assert.equal(await page.locator("#caption-action").innerText(),"B1 moves to East quay via walk.");
        assert.equal(await page.locator("#caption-alternatives").innerText(),"Predict B1’s next action, then press Step.");
        assert.ok(await page.locator("#step").evaluate(e=>e===document.activeElement));
        const replayURL=url(await page.locator("#replay").getAttribute("href"));assert.notEqual(replayURL,previous);previous=replayURL;
        const prefix=await(await page.request.get(replayURL)).json();assert.equal(prefix.decisions.length,1);
        const state={initial:prefix.initial,state:prefix.decisions[0].state,event:prefix.decisions[0].event};
        if(i)assert.deepEqual(state,common);else common=state;
        assert.ok(await openings.isVisible());await page.keyboard.press("Enter");
        await page.waitForFunction(()=>document.querySelector("#count").textContent==="2");
        assert.equal(await page.locator("#caption-action").innerText(),expected);
        assert.equal(await page.locator("#caption-alternatives").innerText(),i===0?"Could move or aim.":"");
        assert.ok(await openings.isVisible());
        const game=await(await page.request.get(replayURL)).json();
        assert.equal(game.seed,11);assert.equal(game.reference_side,0);
        assert.equal(game.decisions[1].legal.length,5);
        const picked=game.decisions[1].choices.find(row=>row.action.kind===(i?"move":"hold")&&row.action.target===(i?"east":null));
        assert.ok(Math.abs(picked.probability-(i===0?0.2:0.8142389449783607))<1e-8);
        for(let n=3;n<=10;n++){
          await page.locator("#step").click();await page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
        }
        assert.equal(await page.locator("#caption-action").innerText(),i?"B1 fires at A1: pinned, no wound.":"B1 takes aim.");
        assert.doesNotMatch(await page.locator("#caption-alternatives").innerText(),/Predict B1/);
        assert.ok(await openings.isVisible(),"Both presets remain reachable after the second audience question");
        const played=await(await page.request.get(replayURL)).json();
        const twin=await(await page.request.post(url("/api/matches"),{data:{opponent:game.opponent,seed:11,reference_side:0}})).json();
        for(let n=0;n<10;n++)assert.ok((await page.request.post(url("/api/matches/"+twin.id+"/step"),{data:{after:n}})).ok());
        assert.deepEqual(await(await page.request.get(url("/api/matches/"+twin.id+"/replay"))).json(),played);
        if(i){
          await page.getByLabel("Match seed").fill("12");assert.ok(await openings.isHidden());
          await page.getByLabel("Match seed").fill("11");assert.ok(await openings.isVisible());
          await page.locator("#reference-side").selectOption("1");assert.ok(await openings.isHidden());
          await page.locator("#reference-side").selectOption("0");assert.ok(await openings.isVisible());
          await picker.selectOption("scale_25");assert.ok(await openings.isHidden());
          await picker.selectOption("scale_100");assert.ok(await openings.isVisible());
          await page.locator("#pause").click();assert.ok(await openings.isHidden());await page.locator("#pause").click();
          const total=100,seen=(await(await page.request.get(replayURL)).json()).decisions.length;
          for(let n=seen;n<total;n++)assert.ok((await page.request.post(replayURL.replace(/replay$/,"step"),{data:{after:n}})).ok());
          await page.reload();await page.waitForFunction(()=>document.querySelector("#count").textContent==="100");
          assert.ok(await openings.isVisible(),"Preset still available from a restored result");
          if(!await openings.evaluate(d=>d.open))await openings.locator("summary").click();
          const secondObservation=path=>page.request.get(path.replace(/replay$/,"decisions/2/observation")).then(r=>r.json());
          const firstObservation=await secondObservation(replayURL);
          await openings.getByRole("link",{name:"Veteran ×1",exact:true}).focus();
          await page.keyboard.press("Tab");assert.equal(await page.evaluate(()=>document.activeElement.href),examples[2]);
          await page.keyboard.press("Enter");
          await page.waitForFunction(h=>location.href===h&&document.querySelector("#count").textContent==="1",examples[2]);
          assert.equal(await picker.inputValue(),"scale_100");
          assert.equal(await page.locator("#seed-input").inputValue(),"834120128");
          assert.equal(await page.locator("#caption-action").innerText(),"B1 moves to East quay via walk.");
          assert.match(await page.locator("#caption-alternatives").innerText(),/Predict B1/);
          assert.ok(await page.locator("#step").evaluate(e=>e===document.activeElement));
          await page.reload();await page.waitForFunction(()=>document.querySelector("#count").textContent==="1");
          assert.ok(await openings.isVisible());
          assert.match(await page.locator("#caption-alternatives").innerText(),/Predict B1/);
          await page.locator("#step").tap();await page.waitForFunction(()=>document.querySelector("#count").textContent==="2");
          assert.equal(await page.locator("#caption-action").innerText(),"B1 moves to East gantry via ladder.");
          const otherReplay=url(await page.locator("#replay").getAttribute("href"));
          assert.deepEqual(await secondObservation(otherReplay),firstObservation);
          assert.deepEqual((await(await page.request.get(otherReplay)).json()).decisions[1].choices,game.decisions[1].choices);
          if(!await openings.evaluate(d=>d.open))await openings.locator("summary").tap();
          await openings.locator("a").first().tap();
          await page.waitForFunction(()=>document.querySelector("#count").textContent==="1"&&document.querySelector("#mode").textContent==="Paused");
          assert.equal(await page.locator("#opponent").inputValue(),"scale_0");
          await page.getByLabel("Open replay").setInputFiles({name:"played.json",mimeType:"application/json",buffer:Buffer.from(JSON.stringify(played))});
          await page.waitForFunction(()=>document.querySelector("#mode").textContent==="Partial replay");
          assert.ok(await openings.isHidden());
        }
      }
      const historic=new URL(examples[1]);historic.searchParams.delete("predict");
      historic.searchParams.set("decision","2");historic.searchParams.set("choice",'[2,"move","east"]');
      await page.goto(historic.href);await page.getByRole("button",{name:"Play to decision 2"}).click();
      await page.waitForFunction(()=>document.querySelector("#decisions").open&&document.querySelector("#count").textContent==="2");
      assert.equal(await page.locator("#caption-action").innerText(),"B1 moves to East barricade via walk.");
      await page.goto(examples[0]);await page.getByRole("button",{name:"Play to decision 1"}).click();
      await page.waitForFunction(()=>document.querySelector("#count").textContent==="1"&&document.querySelector("#mode").textContent==="Paused");
      assert.match(await page.locator("#caption-alternatives").innerText(),/Predict B1/);
      assert.ok(!await page.locator("#decisions").evaluate(e=>e.open));
      // A separate ordinary fight with identical seed, sides and opponent did not use the preset.
      const startedAgain=page.waitForResponse(r=>r.url()===url("/api/matches")&&r.status()===201);
      await page.locator("#fight").click();await startedAgain;
      await page.locator("#pause").click();await page.locator("#step").click();
      await page.waitForFunction(()=>Number(document.querySelector("#count").textContent)>=1);
      assert.ok(await openings.isHidden());
      assert.doesNotMatch(await page.locator("#caption-alternatives").innerText(),/Predict B1/);
      await page.setViewportSize({width:1280,height:720});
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
      const measured=exhibitionRow(catalog,row.id);
      if(measured){
        await checkMeasured(page,measured);
      }else if(catalog.reference.checkpoint){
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
