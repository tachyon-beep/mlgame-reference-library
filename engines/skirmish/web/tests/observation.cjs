// Run on either lineup using scripts/browser_check.py web/tests/observation.cjs.
const assert=require("node:assert/strict");
const fs=require("node:fs/promises");
const path=require("node:path");
const os=require("node:os");
const {gunzipSync}=require("node:zlib");
const {execFileSync}=require("node:child_process");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const base=process.argv[2];
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({reducedMotion:"reduce"}),errors=[];
    page.on("pageerror",e=>errors.push(e.message));
    const cat=await(await page.request.get(new URL("/api/policies",base).href)).json();
    const guest=cat.lineup==="gym",opponent=guest?"trained":"veteran",seed=269000061;
    await page.goto(new URL("/?opponent="+opponent+"&seed="+seed,base).href);
    const observation=page.getByRole("link",{name:"Save observation",exact:true});
    const slider=page.getByRole("slider",{name:/Decision/});
    const count=n=>page.waitForFunction(n=>Number(document.querySelector("#count").textContent)===n,n);
    await page.getByRole("button",{name:"Fight",exact:true}).click();await page.getByRole("button",{name:"Pause",exact:true}).click();
    assert.ok(await observation.isHidden());
    const frames=[];
    for(let n=1;n<=2;n++){
      const received=page.waitForResponse(r=>r.url().endsWith("/step"));await page.locator("#step").click();
      frames.push(await(await received).json());await count(n);
    }
    await page.locator("#decisions summary").click();
    const compare=page.getByLabel("Compare policies here");
    const choice=guest?"initial":"rookie";
    await compare.selectOption(choice);await page.locator(".policy-table").waitFor();
    async function download(sequence,expectedSeed=seed){
      await observation.focus();
      const save=page.waitForEvent("download");await page.keyboard.press("Enter");
      const file=await save;assert.equal(file.suggestedFilename(),"decision-"+expectedSeed+"-"+sequence+".json");
      const obs=JSON.parse(await fs.readFile(await file.path(),"utf8"));
      assert.ok(await observation.evaluate(el=>el===document.activeElement));await count(sequence);
      return obs;
    }
    async function live(sequence){
      assert.ok((await observation.getAttribute("href")).endsWith("/decisions/"+sequence+"/observation"));
      const obs=await download(sequence),frame=frames[sequence-1];
      assert.equal(obs.format,"underhive-observation-v1");assert.equal(obs.decision,sequence);
      assert.equal(obs.side,frame.event.team);assert.equal(obs.rules_version,cat.rules_version);
      assert.deepEqual(obs.actions,frame.legal);assert.equal(obs.features.length,48);
      assert.ok(obs.features.every(row=>row.length===obs.feature_names.length));
      assert.deepEqual(obs.action_mask.map(Number),Array.from({length:48},(_,i)=>Number(i<frame.legal.length)));
      return obs;
    }
    const latest=await live(2);assert.ok(await page.locator(".policy-table").isVisible());
    await slider.fill("1");await count(1);const earlier=await live(1);
    assert.notDeepEqual(earlier.actions,latest.actions);assert.notDeepEqual(earlier.features,latest.features);
    await slider.fill("0");await count(0);assert.ok(await observation.isHidden());
    assert.equal(await page.locator("#observation").getAttribute("href"),null);
    const replay=await(await page.request.get(new URL(await page.locator("#replay").getAttribute("href"),base).href)).body();
    let posts=0,downloads=0;
    const isExport=url=>/\/api\/replays\/decisions\/\d+\/observation$/.test(url);
    page.on("request",r=>{if(isExport(r.url()))posts++});page.on("download",()=>downloads++);
    async function open(raw,mode){
      const inspected=page.waitForResponse(r=>r.url().endsWith("/api/replays/inspect"));
      await page.getByLabel("Open replay").setInputFiles({name:"archive.json",mimeType:"application/json",buffer:raw});
      const result=await inspected;assert.ok(result.ok());await count(0);
      await page.getByText(mode,{exact:true}).first().waitFor();
      return result.json();
    }
    await open(replay,"Partial replay");await slider.fill("2");await count(2);
    await page.locator("#decisions summary").click();
    assert.ok(await page.locator(".choices-list").isVisible());assert.equal(posts,0);
    assert.deepEqual(await download(2),latest);assert.equal(posts,1);
    // A failed replacement leaves the verified source available for downloads.
    await page.getByLabel("Open replay").setInputFiles({name:"bad.json",mimeType:"application/json",buffer:Buffer.from("{}")});
    await page.locator("#replay-message").filter({hasText:/Could not open replay/}).waitFor();
    assert.ok(await page.locator("#continue-live").isHidden());
    await slider.fill("1");assert.deepEqual(await download(1),earlier);
    // Delay delivery, then leave and revisit the same decision. A stale click cannot save.
    let arrived,release,settle;
    const requested=new Promise(resolve=>arrived=resolve),gate=new Promise(resolve=>release=resolve),closed=new Promise(resolve=>settle=resolve);
    await page.route("**/api/replays/decisions/1/observation",async route=>{
      try{const response=await route.fetch();arrived();await gate;try{await route.fulfill({response})}catch{}}
      finally{settle()}
    },{times:1});
    await observation.click();await requested;await slider.fill("2");await count(2);await slider.fill("1");await count(1);
    release();await closed;
    const old=gunzipSync(await fs.readFile(path.join(__dirname,"../../testdata/v2-veteran-79.json.gz")));
    const inspected=await open(old,"Saved replay");assert.equal(inspected.can_continue,false);
    assert.equal(downloads,2);assert.equal(posts,3);assert.ok(await page.locator("#continue-live").isHidden());
    const seq=inspected.decisions.length;await slider.fill(String(seq));await count(seq);await page.locator("#decisions summary").click();
    const downloaded=await download(seq,inspected.seed);
    const tmp=await fs.mkdtemp(path.join(os.tmpdir(),"replay-observation-"));
    try{
      const file=path.join(tmp,"historical.json");await fs.writeFile(file,old);
      const cli=args=>execFileSync(process.env.PYTHON||"python3",[path.join(__dirname,"../../demo.py"),...args],{encoding:"utf8"});
      const expected=(file,n)=>JSON.parse(cli(["--verify",file,"--observation",String(n)]));
      assert.deepEqual(downloaded,expected(file,seq));
      const otherPath=path.join(tmp,"other.json");
      cli(["--play","veteran","--seed","688544","--reference-side","1","--reference-checkpoint",
        path.join(__dirname,"../../experiments/local_checkpoint_v5/results/candidate.json"),"--output",otherPath]);
      const foreign=JSON.parse(await fs.readFile(otherPath,"utf8"));foreign.decisions=foreign.decisions.slice(0,6);
      const raw=Buffer.from(JSON.stringify(foreign));await fs.writeFile(otherPath,raw);
      const foreignView=await open(raw,"Partial replay");assert.equal(foreignView.rules_version,cat.rules_version);
      assert.equal(foreignView.can_continue,false);assert.ok(await page.locator("#continue-live").isHidden());
      await slider.fill("1");await count(1);await page.locator("#decisions summary").click();
      let started,unblock;
      const inFlight=new Promise(resolve=>started=resolve),resume=new Promise(resolve=>unblock=resolve);
      await page.route("**/api/replays/decisions/1/observation",async route=>{
        const response=await route.fetch();started();await resume;await route.fulfill({response});
      },{times:1});
      const transfer=page.waitForEvent("download");await observation.click();await inFlight;
      await page.getByRole("button",{name:"Play replay",exact:true}).click();await count(2);unblock();
      const traveling=await transfer;assert.equal(traveling.suggestedFilename(),"decision-688544-1.json");
      assert.deepEqual(JSON.parse(await fs.readFile(await traveling.path(),"utf8")),expected(otherPath,1));
    }finally{await fs.rm(tmp,{recursive:true,force:true})}
    assert.equal(posts,5);assert.equal(downloads,4);assert.deepEqual(errors,[]);
    console.log((guest?"Gymnasium":"Tier")+" live and imported observation downloads match, including CLI results at a historical terminal decision and during playback with a foreign reference. No exports on scrub or stale downloads.");
  }finally{await browser.close()}
}
run().catch(error=>{console.error(error);process.exitCode=1});
