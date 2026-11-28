// --lineup scales --reference-checkpoint experiments/external_gym/results/actors.json --reference-key 516101:trained
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({reducedMotion:"reduce",hasTouch:true});
    page.setDefaultTimeout(5000);
    const details=page.locator("#available-actions"),picker=page.getByLabel("Predict next action"),feedback=page.locator("#prediction-result");
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    const url=p=>new URL(p,process.argv[2]).href;
    const open=async()=>{if(!await details.evaluate(d=>d.open))await details.locator("summary").click()};
    let requests=0;page.on("request",()=>requests++);
    const outcomes=[];
    for(const [side,width,height] of [[0,390,844],[1,1280,720]]){
      await page.setViewportSize({width,height});
      await page.goto(url("/?opponent=scale_0&seed=181088294604684&reference_side="+side));
      await page.getByRole("button",{name:"Start & step"}).click();await at(1);
      if(side===0){await page.locator("#step").click();await at(2)}
      const n=side===0?2:1;
      const replay=url(await page.locator("#replay").getAttribute("href"));
      const source=await(await page.request.get(replay)).json();
      await page.locator("#present").click();await open();
      const opts=await picker.locator("option").allTextContents();
      assert.equal(await picker.inputValue(),"");assert.ok(opts.length>=3);
      const box=await picker.boundingBox();assert.ok(box.x>=0&&box.x+box.width<=width+1&&box.y>=0);
      // Get the expected action from an independent match, without advancing this one.
      const setup=await(await page.request.post(url("/api/matches"),{data:{opponent:source.opponent,seed:source.seed,reference_side:side}})).json();
      let actual;for(let i=0;i<=n;i++)actual=await(await page.request.post(url("/api/matches/"+setup.id+"/step"),{data:{after:i}})).json();
      assert.equal(actual.event.team,side,"The custom player acts from each deployment");
      const key=a=>JSON.stringify([a.fighter,a.kind,a.target]);
      const legal=actual.legal.map(key),picked=key(actual.event),selected=side===1?picked:legal.find(k=>k!==picked);
      assert.deepEqual(await picker.locator("option").evaluateAll(os=>os.slice(1).map(o=>o.value)),legal);
      const label=opts[legal.indexOf(selected)+1],played=opts[legal.indexOf(picked)+1];
      const before=requests;await picker.selectOption(selected);
      const locate=details.getByRole("button",{name:/Locate on board:/}).first();
      if(await locate.count()){await locate.click();await open();assert.equal(await picker.inputValue(),selected)}
      assert.equal(requests,before);
      await page.locator("#step").click();await at(n+1);
      assert.equal(await feedback.innerText(),"You predicted "+label+". "+(side===1?"That matched.":"The policy chose "+played+"."));
      assert.equal(await feedback.getAttribute("role"),"status");outcomes.push(await feedback.innerText());
      await page.locator("#present").click();await page.locator("#decision-position").fill(String(n));await open();
      assert.ok(await picker.isHidden());assert.equal(await feedback.innerText(),"");
      const bytes=await(await page.request.get(replay)).body();
      await page.getByLabel("Open replay").setInputFiles({name:"record.json",mimeType:"application/json",buffer:bytes});
      await at(0);await page.locator("#decision-position").fill(String(n));await open();assert.ok(await picker.isHidden());
      await page.locator("#decision-position").fill(String(n+1));assert.equal(await feedback.innerText(),"");
    }
    await page.goto(url("/?opponent=scale_0&seed=181088294604684&reference_side=0"));
    await page.getByRole("button",{name:"Start & step"}).click();await at(1);
    for(let i=2;i<=7;i++){await page.locator("#step").click();await at(i)}
    await open();assert.deepEqual(await details.locator("li").allTextContents(),["Hold position"]);assert.ok(await picker.isHidden());
    // Select a guess in a new random match and verify that a subsequent new game clears it.
    await page.locator("#seed-input").fill("");await page.locator("#fight").click();
    await page.getByRole("button",{name:"Pause",exact:true}).click();await at(0);await open();
    assert.equal(await picker.inputValue(),"");await picker.focus();await picker.press("ArrowDown");
    const randomSeed=await page.locator("#seed").innerText();await page.locator("#step").click();await at(1);
    assert.match(await feedback.innerText(),/^You predicted /);outcomes.push(randomSeed+" "+await feedback.innerText());
    await open();await picker.selectOption({index:1});await page.locator("#fight").click();
    await page.getByRole("button",{name:"Pause",exact:true}).click();await at(0);await open();
    assert.equal(await picker.inputValue(),"");await page.locator("#step").click();await at(1);assert.equal(await feedback.innerText(),"");
    console.log("Live predictions across both seats:",...outcomes);
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
