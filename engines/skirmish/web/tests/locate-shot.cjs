// scripts/browser_check.py --lineup scales web/tests/locate-shot.cjs [projector.png]
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const [base,shotPath]=process.argv.slice(2),url=p=>new URL(p,base).href;
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({viewport:{width:1280,height:720},reducedMotion:"reduce",hasTouch:true});
    const traffic=[];page.on("request",r=>traffic.push(r.url()));
    await page.addInitScript(()=>{
      const original=CanvasRenderingContext2D.prototype.fillText;
      CanvasRenderingContext2D.prototype.fillText=function(text,x,y,...extra){
        if(text.startsWith("Possible "))window.mark={text,x,y};
        return original.call(this,text,x,y,...extra);
      };
    });
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    const menu=page.locator("#available-actions"),summary=menu.locator("summary"),board=page.locator("#board");
    async function reach(seed,n){
      await page.goto(url("/?"+new URLSearchParams({opponent:"scale_100",seed,reference_side:0})));
      await page.getByRole("button",{name:"Start & step"}).click();await at(1);
      const replay=url(await page.locator("#replay").getAttribute("href"));
      for(let i=1;i<n;i++)assert.ok((await page.request.post(replay.replace(/replay$/,"step"),{data:{after:i}})).ok());
      await page.reload();await at(n);return replay;
    }
    async function locate(actor,target,percent,{touch=false,blind=false}={}){
      const before=traffic.length;
      if(touch)await summary.tap();else{await summary.focus();await page.keyboard.press("Enter")}
      const kind=blind?"blind fire":"shot",label=(blind?"Blind fire at ":"Shoot ")+target+(percent?" · "+percent+" to hit":"");
      const entry=menu.locator("section").filter({has:page.getByRole("heading",{name:actor,exact:true})})
        .getByRole("button",{name:"Locate on board: "+label,exact:true});
      if(touch)await entry.tap();else{await entry.focus();await page.keyboard.press("Enter")}
      assert.equal(traffic.length,before,"locating must not fetch or step");
      assert.ok(!await menu.evaluate(e=>e.open));assert.ok(await summary.evaluate(e=>e===document.activeElement));
      assert.ok((await board.getAttribute("aria-label")).endsWith("Possible "+kind+" by "+actor+" at "+target+"."+(percent?" "+percent+" to hit.":"")));
      const mark=await page.evaluate(()=>window.mark);
      assert.equal(mark.text,"Possible "+kind+" · "+actor+" → "+target+(percent?" · "+percent+" to hit":""));
      const rect=await board.boundingBox();
      assert.equal(await page.evaluate(({x,y})=>document.elementFromPoint(x,y)?.id,{x:rect.x+mark.x+2,y:rect.y+mark.y-5}),"board");
      return mark;
    }
    const seed=2170883519,replay=await reach(seed,47),prefix=await(await page.request.get(replay)).json();
    assert.equal(prefix.decisions[46].event.text,"A2 reloads.");
    await page.locator("#present").click();
    const b1=await locate("A2","B1","66.7%");
    await page.keyboard.press("Escape");assert.ok(!(await board.getAttribute("aria-label")).includes("Possible shot"));
    const b2=await locate("A2","B2","33.3%");
    assert.ok(Math.hypot(b1.x-b2.x,b1.y-b2.y)>5);
    if(shotPath)await page.screenshot({path:shotPath});
    await page.setViewportSize({width:390,height:844});await locate("A2","B1","66.7%",{touch:true});
    assert.deepEqual(await(await page.request.get(replay)).json(),prefix);
    await page.locator("#step").click();await at(48);assert.ok(!(await board.getAttribute("aria-label")).includes("Possible shot"));
    assert.equal(await page.locator("#caption-action").innerText(),"A2 fires at B2: miss.");
    const actual=await(await page.request.get(replay)).json();
    const twin=await(await page.request.post(url("/api/matches"),{data:{opponent:"scale_100",seed,reference_side:0}})).json();
    for(let i=0;i<48;i++)assert.ok((await page.request.post(url("/api/matches/"+twin.id+"/step"),{data:{after:i}})).ok());
    assert.deepEqual(await(await page.request.get(url("/api/matches/"+twin.id+"/replay"))).json(),actual);
    await page.keyboard.press("Escape");
    const slider=page.locator("#decision-position");await slider.fill("47");await locate("A2","B2","33.3%",{touch:true});
    await slider.fill("46");assert.ok(!(await board.getAttribute("aria-label")).includes("Possible shot"));
    async function open(saved,n){
      await page.getByLabel("Open replay").setInputFiles({name:"chance.json",mimeType:"application/json",buffer:Buffer.from(JSON.stringify(saved))});
      await at(0);await slider.fill(String(n));
    }
    await open(prefix,47);await locate("A2","B1","66.7%",{touch:true});
    await open(actual,47);await locate("A2","B2","33.3%",{touch:true});
    await page.route("**/api/replays/inspect",async route=>{
      const response=await route.fetch(),record=await response.json();delete record.next_shots;
      for(const d of record.decisions)delete d.shots;
      await route.fulfill({json:record});
    },{times:1});
    await open(actual,47);await locate("A2","B2","",{touch:true});
    await reach(0,50);await locate("A2","B2","8.3%",{touch:true,blind:true});
    console.log("Verified distinct optional shot previews, exact fresh-state hit chances, replay/head/old-data handling, improbable blind fire and identical RNG trajectory.");
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
