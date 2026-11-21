// scripts/browser_check.py --lineup scales web/tests/locate-destination.cjs [phone screenshot] [exhibition replay .json.gz]
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const [base,phoneShot,exhibition]=process.argv.slice(2);
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({viewport:{width:1280,height:720},hasTouch:true,reducedMotion:"reduce"});
    await page.addInitScript(()=>{
      const draw=CanvasRenderingContext2D.prototype.fillText;
      CanvasRenderingContext2D.prototype.fillText=function(text,x,y,...args){
        if(text.startsWith("Possible "))window.possibleLabel={text,x,y,w:this.measureText(text).width};
        return draw.call(this,text,x,y,...args);
      };
    });
    const board=page.locator("#board"),menu=page.locator("#available-actions"),toggle=menu.locator("summary");
    const slider=page.getByRole("slider",{name:/Decision/}),requests=[];
    page.on("request",r=>requests.push(r.url()));
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    async function live(seed){
      await page.goto(new URL("/?"+new URLSearchParams({opponent:"scale_50",seed}),base).href);
      await page.getByRole("button",{name:"Start & step"}).click();await at(1);
      return new URL(await page.locator("#replay").getAttribute("href"),base).href;
    }
    async function locate(label,touch=false,level="stays on the ground",fighter="B1"){
      const before=requests.length;
      if(touch)await toggle.tap();else{await toggle.focus();await page.keyboard.press("Enter")}
      const choice=menu.getByRole("button",{name:"Locate on board: "+label});
      if(touch)await choice.tap();else{await choice.focus();await page.keyboard.press("Enter")}
      await page.waitForFunction(()=>!document.querySelector("#available-actions").open);
      assert.equal(requests.length,before);
      assert.ok(await toggle.evaluate(e=>e===document.activeElement));
      const field=await board.boundingBox(),note=await page.evaluate(()=>window.possibleLabel);
      const [kind,,...words]=label.split(" "),target=words.join(" ").replace(/ \(.*\)$/,"");
      assert.equal(note.text,"Possible "+kind.toLowerCase()+" · "+target+" · "+level);
      assert.ok((await board.getAttribute("aria-label")).endsWith("Possible "+kind.toLowerCase()+" for "+fighter+" to "+target+" ("+level+")."));
      assert.ok(note.x>=0&&note.x+note.w<=field.width&&note.y>0&&note.y<field.height);
      const visible=await page.evaluate(({x,y})=>document.elementFromPoint(x,y)?.id,
        {x:field.x+note.x+2,y:field.y+note.y-4});
      assert.equal(visible,"board","the menu must not cover the highlighted station label");
      return note;
    }
    const replay=await live(49837377325882);
    await page.locator("#trail-fighter").selectOption("2");
    await page.locator("#present").click();
    const quay=await locate("Move to East quay (flat route)");
    assert.equal(await board.getAttribute("aria-describedby"),"trail-summary");
    const a11y=await page.context().newCDPSession(page);
    const tree=await a11y.send("Accessibility.getFullAXTree");
    const map=tree.nodes.find(n=>n.role?.value==="image"&&n.name?.value.includes("Possible move for B1 to East quay (stays on the ground)."));
    assert.ok(map);assert.match(map.description.value,/B1 at East gate/);
    await page.keyboard.press("Escape");assert.ok(!(await board.getAttribute("aria-label")).includes("Possible "));
    assert.ok(await toggle.evaluate(e=>e===document.activeElement));
    assert.ok(await page.locator("body.presenting").count());
    const stair=await locate("Move to East stairwell (flat route)");
    assert.ok(Math.hypot(quay.x-stair.x,quay.y-stair.y)>12);await at(1);
    await page.setViewportSize({width:390,height:844});
    await locate("Move to East quay (flat route)",true);
    if(phoneShot)await page.screenshot({path:phoneShot});
    await board.tap();assert.ok(!(await board.getAttribute("aria-label")).includes("Possible "));
    await page.keyboard.press("Escape");
    await locate("Move to East stairwell (flat route)",true);
    await page.locator("#step").click();await at(2);assert.ok(!(await board.getAttribute("aria-label")).includes("Possible "));
    const raw=await(await page.request.get(replay)).body();
    await page.getByLabel("Open replay").setInputFiles({name:"preview.json",mimeType:"application/json",buffer:raw});
    await at(0);await slider.fill("1");await locate("Move to East quay (flat route)",true);
    await slider.fill("0");assert.ok(!(await board.getAttribute("aria-label")).includes("Possible "));
    const crawl=await live(2);
    for(let i=1;i<22;i++)assert.ok((await page.request.post(crawl.replace(/replay$/,"step"),{data:{after:i}})).ok());
    await page.reload();await at(22);await locate("Crawl to West platform (flat route)",true,"stays elevated","A1");
    // Locate a legal ascent in the stock match.
    const saved=await(await page.request.get(crawl)).json();
    const i=saved.decisions.findIndex(r=>r.event.kind==="move"&&r.event.route==="stairs");
    assert.ok(i>=0);
    const move=saved.decisions[i].event,target=saved.initial.nodes.find(n=>n.id===move.to);
    const actor=saved.initial.fighters.find(f=>f.id===move.fighter);
    await slider.fill(String(i));await locate("Move to "+target.label+" (stairs)",true,"ascends",actor.name);
    const missing=await page.evaluate(async state=>{
      const {Board}=await import("/board.js");
      const canvas=document.createElement("canvas"),fixture=new Board(canvas);
      try{
        const actor=state.fighters[0],edge=state.edges.find(e=>e.a===actor.node||e.b===actor.node);
        const end=state.nodes.find(n=>n.id===(edge.a===actor.node?edge.b:edge.a));
        delete end.z;
        fixture.set(state,null,false);
        fixture.locateAction({fighter:actor.id,kind:"move",target:end.id});
        return {label:fixture.possibleAction.label,aria:canvas.getAttribute("aria-label"),name:end.label};
      }finally{fixture.observer.disconnect()}
    },saved.initial);
    assert.equal(missing.label,"Possible move · "+missing.name);
    assert.ok(missing.aria.endsWith("to "+missing.name+"."));
    if(exhibition){
      const {gunzipSync}=require("node:zlib"),fs=require("node:fs");
      await page.getByLabel("Open replay").setInputFiles({name:"game.json",mimeType:"application/json",
        buffer:gunzipSync(fs.readFileSync(exhibition))});
      await at(0);await slider.fill("32");
      for(const [label,level] of [["West gantry (flat route)","stays elevated"],["Skybridge (flat route)","stays elevated"],["West stairwell (stairs)","descends"]]){
        await locate("Move to "+label,true,level,"A1");
      }
      await slider.fill("33");assert.match(await page.locator("#caption-action").textContent(),/West gantry/);
    }
    console.log("Verified elevation on the painted and accessible Locate previews, phone fit, keyboard/touch dismissal, no requests, scrub/Step clearing, replay, legal crawl and missing height.");
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
