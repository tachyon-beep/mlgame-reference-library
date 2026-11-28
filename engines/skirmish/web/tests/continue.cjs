// Run with scripts/browser_check.py on either the tiers or gym lineup.
const assert=require("node:assert/strict");
const fs=require("node:fs/promises");
const path=require("node:path");
const {gunzipSync}=require("node:zlib");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const base=process.argv[2];
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({reducedMotion:"reduce"}),errors=[];
    page.on("pageerror",e=>errors.push(e.message));
    const url=p=>new URL(p,base).href;
    const catalog=await(await page.request.get(url("/api/policies"))).json();
    const guest=catalog.lineup==="gym",opponent=guest?"trained":"regular",seed=269000061;
    const match=await(await page.request.post(url("/api/matches"),{data:{opponent,seed,reference_side:1}})).json();
    let finished=false;
    for(let after=0;!finished;after++){
      const data=await(await page.request.post(url("/api/matches/"+match.id+"/step"),{data:{after}})).json();
      finished=data.state.done;
    }
    const original=await(await page.request.get(url("/api/matches/"+match.id+"/replay"))).json();
    const partial={...original,decisions:original.decisions.slice(0,3)};
    const raw=JSON.stringify(partial,null,2)+"\n";
    await page.goto(base);await page.waitForSelector("#fight:enabled");
    const button=page.locator("#continue-live"),slider=page.getByRole("slider",{name:/Decision/});
    const at=(s,n)=>page.waitForFunction(([s,n])=>document.querySelector("#mode").textContent===s&&Number(document.querySelector("#count").textContent)===n,[s,n]);
    const choose=text=>page.getByLabel("Open replay").setInputFiles({name:"saved.json",mimeType:"application/json",buffer:Buffer.from(text)});
    async function open(text,mode){
      const wait=page.waitForResponse(r=>r.url().endsWith("/api/replays/inspect"));await choose(text);const response=await wait;
      assert.ok(response.ok());await at(mode,0);return response.json();
    }
    assert.equal((await open(raw,"Partial replay")).can_continue,true);
    assert.ok(await button.isVisible());
    await slider.fill("1");await at("Partial replay",1);await page.locator("#decisions summary").click();
    let requests=0;
    page.on("request",r=>{if(r.url().endsWith("/api/replays/continue")){requests++;assert.equal(r.postData(),raw)}});
    await page.route("**/api/replays/continue",route=>route.fulfill({status:503,contentType:"application/json",body:'{"error":"Please retry"}'}),{times:1});
    await button.click();await page.getByRole("status").filter({hasText:/Please retry/}).waitFor();
    await at("Partial replay",1);assert.ok(await button.isEnabled());
    // Double activation must send only one copy of this exact file.
    await button.evaluate(b=>{b.click();b.click()});
    await at("Paused",3);assert.equal(requests,2);assert.ok(await button.isHidden());
    assert.ok(await page.locator("#deploy-note").isVisible());
    assert.equal(await page.locator("#opp-name").textContent(),catalog.opponents.find(o=>o.id===opponent).label);
    assert.ok(await page.locator("#observation").isVisible());assert.ok(await page.getByLabel("Compare policies here").isEnabled());
    await page.getByLabel("Compare policies here").selectOption({index:1});await page.locator(".policy-table").waitFor();
    const livePath=(await page.locator("#replay").getAttribute("href")).replace(/\/replay$/,"");
    assert.notEqual(livePath,"/api/matches/"+match.id);
    await page.locator("#step").click();await at("Paused",4);await page.reload();await at("Paused",4);
    assert.equal(await page.locator("#replay").getAttribute("href"),livePath+"/replay");
    const download=page.waitForEvent("download");await page.locator("#replay").click();const saved=await download;
    const continued=JSON.parse(await fs.readFile(await saved.path(),"utf8"));
    assert.deepEqual(continued,{...original,decisions:original.decisions.slice(0,4)});
    await saved.delete();
    // Completed and historical checkpoints retain normal playback.
    assert.equal((await open(JSON.stringify(original),"Saved replay")).can_continue,false);assert.ok(await button.isHidden());
    const old=JSON.parse(gunzipSync(await fs.readFile(path.join(__dirname,"../../testdata/v2-veteran-79.json.gz"))));
    const oldPartial={...old,decisions:old.decisions.slice(0,2)};
    assert.equal((await open(JSON.stringify(oldPartial),"Partial replay")).can_continue,false);assert.ok(await button.isHidden());
    // Verified files with identical rules but different policy weights cannot be continued.
    if(!guest){
      const other={...original,decisions:[],weights:original.weights.map(w=>w.map(x=>x+.01))};
      assert.equal((await open(JSON.stringify(other),"Partial replay")).can_continue,false);assert.ok(await button.isHidden());
    }
    await open(raw,"Partial replay");
    // The server finishes the POST, but the response arrives after a replacement match starts.
    let arrived,release,settle;
    const reached=new Promise(resolve=>arrived=resolve),gate=new Promise(resolve=>release=resolve),closed=new Promise(resolve=>settle=resolve);
    await page.route("**/api/replays/continue",async route=>{
      try{const response=await route.fetch();arrived();await gate;try{await route.fulfill({response})}catch{}}
      finally{settle()}
    },{times:1});
    await button.click();await reached;assert.ok(await button.isDisabled());
    await page.locator("#fight").click();await page.getByRole("button",{name:"Pause",exact:true}).click();await at("Paused",0);
    const nextId=await page.locator("#replay").getAttribute("href");release();await closed;
    await page.locator("#step").click();await at("Paused",1);assert.equal(await page.locator("#replay").getAttribute("href"),nextId);
    assert.ok(await button.isHidden());
    await open(raw,"Partial replay");await choose("{}");
    await page.getByRole("status").filter({hasText:/Could not open replay/}).waitFor();
    await at("Partial replay",0);assert.ok(await button.isHidden());
    assert.deepEqual(errors,[]);
    console.log((guest?"Gym format 3":"Tiers format 2")+" partial replay continued from recorded end, exported the exact next decision, preserved seat/inspection after reload, rejected ineligible files, and handled replacement during a delayed continuation.");
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
