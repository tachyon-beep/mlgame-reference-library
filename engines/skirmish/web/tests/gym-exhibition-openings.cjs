// --lineup scales --reference-checkpoint experiments/external_gym/results/actors.json --reference-key 516101:trained
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
 try{
  const p=await b.newPage({viewport:{width:390,height:844},hasTouch:true,reducedMotion:"reduce"}),base=process.argv[2];
  const identity="080405eccd88954c34ec651afd47902b201f98f74cefd7b8619d410b9fda0b2a";
  const id="[2,\"move\",\"dock\"]",menu=p.locator("#veteran-openings"),guided=p.locator("#prediction-action");
  const at=n=>p.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
  await p.goto(base);await p.waitForSelector("#fight:enabled");
  const catalog=await(await p.request.get(new URL("/api/policies",base).href)).json();
  if(catalog.series_identity!==identity){
   assert.equal(await menu.locator("a").count(),0);
   await p.goto(new URL("/?"+new URLSearchParams({opponent:"scale_0",seed:3417164000,reference_side:0,
     decision:1,choice:id,predict:1,series_identity:identity}),base).href);
   await p.locator("#error").filter({hasText:"installed checkpoints"}).waitFor();
   assert.ok(await guided.isHidden());assert.ok(await p.locator("#fight").isDisabled());
   console.log("Changed exhibition catalog hides this guide and rejects its decision links.");return;
  }
  assert.equal(await menu.isVisible(),true,"Exhibition examples discoverable in setup");await menu.locator("summary").click();
  assert.equal(await menu.locator("summary").innerText(),"Compare live openings");
  const links=await menu.locator("a").evaluateAll(as=>as.map(a=>a.href));assert.equal(links.length,3);
  let original,raw,strongMenu;
  for(const [i,name,picked] of [[0,"Veteran ×0","B1 takes aim."],[1,"Veteran ×1","B1 moves to East gantry via ladder."],
    [2,"Veteran ×1 · different seed","B1 moves to East barricade via walk."]]){
   const params=new URL(links[i]).searchParams;
   assert.equal(params.get("predict"),"1");assert.equal(params.get("series_identity"),identity);
   assert.equal(params.get("choice"),id);assert.equal(params.get("reference_side"),"0");assert.equal(params.get("decision"),"1");
   assert.equal(params.get("seed"),i===2?"3417164165":"3417164000");
   if(!await menu.evaluate(d=>d.open))await menu.locator("summary").click();
   await menu.getByRole("link",{name,exact:true}).click();await at(1);
   assert.equal(await p.locator("#caption-action").innerText(),"B1 moves to East quay via walk.");
   assert.equal(await guided.isVisible(),true);const choices=await guided.locator("option").allTextContents();assert.equal(choices.length,6);
   const replay=new URL(await p.locator("#replay").getAttribute("href"),base);
   const saved=await(await p.request.get(replay.href)).json();if(i)assert.deepEqual(saved.decisions[0].state,original);else original=saved.decisions[0].state;
   await guided.selectOption({label:"B1 · Aim"});
   if(!i){await p.reload();await at(1);assert.equal(await guided.locator("option:checked").innerText(),"B1 · Aim")}
   await p.locator("#step").click();await at(2);assert.equal(await p.locator("#caption-action").innerText(),picked);
   assert.match(await p.locator("#prediction-result").innerText(),i?/chose differently/:/That matched/);
   raw=await(await p.request.get(replay.href)).body();
   const scored=JSON.parse(raw).decisions[1].choices;
   if(i===1)strongMenu=scored;
   if(i===2)assert.deepEqual(scored,strongMenu);
  }
  await p.getByLabel("Open replay").setInputFiles({name:"record.json",mimeType:"application/json",buffer:raw});await at(0);
  await p.locator("#decision-position").fill("1");assert.ok(await guided.isHidden());
  for(const [key,value] of [["seed","11"],["choice",'[2,"hold",null]'],["reference_side","1"]]){
   const url=new URL(links[0]);url.searchParams.set(key,value);await p.goto(url.href);
   await p.locator("#linked-decision").click();await at(1);assert.ok(await guided.isHidden());
  }
  await p.goto(links[1]);await p.getByRole("button",{name:"Play to decision 1"}).waitFor();await at(0);
  await p.locator("#linked-decision").click();await at(1);assert.ok(await guided.isVisible());
  console.log("Verified three exhibition openings, identical strong-policy menu, sampled aim/ladder/barricade, phone, guide reload, replay and deep-link identity.");
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
