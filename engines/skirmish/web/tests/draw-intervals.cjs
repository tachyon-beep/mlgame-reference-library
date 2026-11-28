// --lineup scales; optionally supply the documented Gym height walkthrough lineup.
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
 try{
  const p=await b.newPage({viewport:{width:390,height:844},reducedMotion:"reduce"});
  const url=s=>new URL(s,process.argv[2]).href;
  const catalog=await(await p.request.get(url("/api/policies"))).json(),height=catalog.opponents.find(o=>o.label==="NoHeight");
  const panel=p.locator(".draw-explanation"),compare=p.locator("#compare-policy");
  const n=height?4:2,seed=height?974830023:11,other=height?.id??"scale_0";
  await p.goto(url("/?"+new URLSearchParams({seed,opponent:height?"scale_0":"scale_100",reference_side:height?1:0})));
  const at=i=>p.waitForFunction(n=>document.querySelector("#count").textContent===String(n),i);
  await p.getByRole("button",{name:"Start & step"}).click();await at(1);
  for(let i=2;i<=n;i++){await p.locator("#step").click();await at(i)}
  const bytes=await(await p.request.get(url(await p.locator("#replay").getAttribute("href")))).body();
  const record=JSON.parse(bytes).decisions[n-1];
  let traffic=0;p.on("request",()=>traffic++);
  for(const imported of [false,true]){
   if(imported){
    await p.locator("#replay-file").setInputFiles({name:"trace.json",mimeType:"application/json",buffer:bytes});await at(0);
    await p.locator("#decision-position").fill(String(n));
   }
   await p.locator("#decisions > summary").click();
   const answer=p.waitForResponse(r=>r.url().includes("/compare?"));
   await compare.selectOption(other);
   const data=await(await answer).json();await p.locator(".same-draw").waitFor();assert.equal(await panel.count(),1);
   const before=traffic;assert.ok(!await panel.evaluate(e=>e.open));await panel.locator("summary").focus();await p.keyboard.press("Enter");
   const content=await panel.innerText(),u=data.same_draw.uniform;assert.ok(content.includes(u.toFixed(6)));
   const spans=panel.locator(".draw-band");assert.equal(await spans.count(),2);
   for(const [i,choices,chosen] of [[0,record.choices,data.same_draw.original_action],[1,data.choices,data.same_draw.alternative_action]]){
     const slot=record.legal.findIndex(a=>JSON.stringify(a)===JSON.stringify(chosen));
     const lo=choices.slice(0,slot).reduce((t,c)=>t+c.probability,0),hi=lo+choices[slot].probability;
     assert.ok(lo<u&&u<hi);
     assert.ok(content.includes(lo.toFixed(6)+" to "+hi.toFixed(6)));
     assert.ok(content.includes("action "+(slot+1)+" of "+choices.length));
     const rect=await spans.nth(i).boundingBox();assert.ok(rect.x>=0&&rect.x+rect.width<=390);
   }
   if(height){assert.ok(content.includes("East platform (stairs)")&&content.includes("East barricade (flat route)"));assert.equal(u.toFixed(6),"0.594284")}
   assert.equal(traffic,before);
  }
  // Even though the native selected action is present, hide the diagram when the
  // rounded draw and one endpoint cannot be distinguished at the shown precision.
  for(const mode of ["boundary","unknown","forced"]){
   await compare.selectOption("");
   await p.route("**/compare?*",async r=>{
    const response=await r.fetch(),data=await response.json();
    const i=record.legal.findIndex(a=>JSON.stringify(a)===JSON.stringify(data.same_draw.original_action));
    if(mode==="boundary")data.same_draw.uniform=record.choices.slice(0,i).reduce((v,x)=>v+x.probability,0)+1e-12;
    else data.same_draw.status=mode;
    await r.fulfill({json:data});
   },{times:1});
   await compare.selectOption(other);await p.locator(".policy-table").waitFor();assert.equal(await panel.count(),0);
  }
  console.log("Verified legal-order draw intervals, independent native outcomes, keyboard, phone, replay, and ambiguous/unsupported evidence:",height?"Gym NoHeight":"stock linear");
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
