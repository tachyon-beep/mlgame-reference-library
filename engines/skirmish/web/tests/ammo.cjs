// For live v5: node web/tests/ammo.cjs URL SEED OPPONENT
// For an existing v5 save on any compatible server: node web/tests/ammo.cjs URL --file PATH
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const {gunzipSync}=require("node:zlib");
const [origin,seedOrFile,modelOrPath]=process.argv.slice(2);
if(!origin||!modelOrPath)throw new Error("Pass the local URL and a seed/opponent or --file/path.");
const live=seedOrFile!=="--file";
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({viewport:{width:1320,height:910},reducedMotion:"reduce"});
    const errors=[];page.on("pageerror",error=>errors.push(error.message));
    const endpoint=s=>new URL(s,origin).href;
    await page.goto(endpoint(live?"/?"+new URLSearchParams({seed:seedOrFile,opponent:modelOrPath}):"/"));
    const field=page.getByRole("slider",{name:/Decision/});
    const currentIndex=()=>page.locator("#count").textContent().then(Number);
    const importDoc=async document=>{
      const response=page.waitForResponse(r=>r.url().endsWith("/api/replays/inspect"));
      await page.getByLabel("Open replay").setInputFiles({name:"saved.json",mimeType:"application/json",buffer:Buffer.from(JSON.stringify(document))});
      assert.ok((await response).ok());
      await page.waitForFunction(n=>document.querySelector("#mode").textContent==="Saved replay"&&document.querySelector("#decision-position").max===String(n),document.decisions.length);
    };
    const seek=async i=>{await field.fill(String(i));await page.waitForFunction(n=>document.querySelector("#count").textContent===String(n),i)};
    let doc;
    if(live){
      const model=await(await page.request.get(endpoint("/api/policies"))).json();
      assert.equal(model.rules_version,5);
      const m=await(await page.request.post(endpoint("/api/matches"),{data:{opponent:modelOrPath,seed:Number(seedOrFile)}})).json();
      let done=false;
      for(let after=0;!done;after++){
        const response=await page.request.post(endpoint("/api/matches/"+m.id+"/step"),{data:{after}});
        assert.ok(response.ok());done=(await response.json()).state.done;
      }
      doc=await(await page.request.get(endpoint("/api/matches/"+m.id+"/replay"))).json();
      await page.getByRole("button",{name:"Fight",exact:true}).click();
      await page.getByRole("button",{name:"Pause",exact:true}).click();
    }else{doc=JSON.parse(fs.readFileSync(modelOrPath));await importDoc(doc)}
    assert.equal(await page.locator("#rules-version").textContent(),"Rules v5");
    const events=doc.decisions.map(d=>d.event);
    const empty=events.findIndex(e=>e.ammo?.firepower===1&&e.ammo.passed===false);
    const failed=events.findIndex(e=>e.kind==="reload"&&e.ammo.passed===false);
    const loaded=events.findIndex(e=>e.kind==="reload"&&e.ammo.passed===true);
    const routine=events.findIndex(e=>e.ammo?.firepower>1);
    assert.ok([empty,failed,loaded,routine].every(i=>i>=0),"seed should exercise depletion and both reload outcomes");
    await page.locator("#moments summary").click();
    async function next(kind){
      await page.getByLabel("Next event").selectOption(kind);await page.getByRole("button",{name:"Find next",exact:true}).click();
      await page.waitForFunction(()=>document.querySelector("#moment-go").textContent==="Find next"&&document.querySelector("#moment-progress").textContent.includes(" at decision "));
      return currentIndex();
    }
    async function checkFrame(i){
      const {event:e,state}=doc.decisions[i],f=state.fighters.find(f=>f.id===e.fighter);
      const card=page.getByRole("group",{name:new RegExp("^"+f.name+",")});
      assert.equal(await card.locator(".empty-rifle").count(),f.alive&&e.ammo.out_of_ammo?1:0);
      const caption=await page.locator("#caption").textContent();
      assert.ok(caption.includes(e.text));
      if(e.kind==="reload"){
        assert.ok(caption.includes("Reload check "+e.ammo.check+" (needs "+e.ammo.target+"+)"));
        assert.ok(!caption.includes("Wound roll"));
        assert.ok((await page.locator(".selected-action").first().textContent()).includes("Reload rifle"));
        assert.ok((await page.locator("#choice-content").textContent()).includes("began this decision with an empty rifle"));
      }else{
        assert.ok(caption.includes("Firepower 1 (ammo symbol) · Ammo check "+e.ammo.check+" (needs 4+)"));
        assert.ok(caption.includes(e.improbable?"Improbable shot":"Hit roll"));
      }
    }
    assert.equal(await next("empty"),empty+1);await checkFrame(empty);
    if(process.env.AMMO_SCREENSHOT)await page.screenshot({path:process.env.AMMO_SCREENSHOT,fullPage:true});
    const remaining=[failed,loaded].sort((a,b)=>a-b);
    while(await currentIndex()<remaining.at(-1)+1){
      const i=(await next("reload"))-1;
      if(remaining.includes(i))await checkFrame(i);
    }
    await importDoc(doc);await seek(routine+1);await page.locator("#decisions summary").click();
    assert.ok((await page.locator("#choice-content").textContent()).includes("Firepower "+events[routine].ammo.firepower+" (ammo check on 1)"));
    await seek(failed+1);await checkFrame(failed);
    await page.setViewportSize({width:375,height:812});assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    const v2=JSON.parse(gunzipSync(fs.readFileSync(path.join(__dirname,"../../testdata/v2-veteran-79.json.gz"))));
    await importDoc(v2);await seek(1);
    assert.equal(await page.locator("#rules-version").textContent(),"Rules v2");
    assert.ok(await page.locator("#moment-type [data-ammo]").evaluateAll(options=>options.every(o=>o.hidden&&o.disabled)));
    assert.equal(await page.locator(".empty-rifle").count(),0);
    assert.deepEqual(errors,[]);
    console.log("Ammo browser checks passed for seed "+doc.seed+": rifle depleted #"+(empty+1)+", failed Reload #"+(failed+1)+", successful Reload #"+(loaded+1)+".");
  }finally{await browser.close()}
}
run().catch(error=>{console.error(error);process.exitCode=1});
