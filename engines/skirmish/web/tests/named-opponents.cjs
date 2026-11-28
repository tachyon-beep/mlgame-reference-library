// Use scripts/browser_check.py --add-opponent NAME PATH [KEY] twice, then -- web/tests/named-opponents.cjs.
const assert=require("node:assert/strict");
const {readFile}=require("node:fs/promises");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const base=process.argv[2];
const url=path=>new URL(path,base).href;
const file=(name,buffer)=>({name,mimeType:"application/json",buffer});
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const context=await browser.newContext({reducedMotion:"reduce"});
    const page=await context.newPage();
    const errors=[];page.on("pageerror",e=>errors.push(e.message));
    const catalog=await(await page.request.get(url("/api/policies"))).json();
    const [first,second]=catalog.named_opponents;
    assert.notEqual(first,second);assert.ok(first&&second);
    await page.goto(base);await page.waitForSelector("#fight:enabled");
    const picker=page.getByLabel("Opponent policy");
    assert.equal(await picker.inputValue(),catalog.local_opponent??first);
    for(const name of [first,second]){
      const row=catalog.opponents.find(p=>p.id===name);
      await picker.selectOption(name);
      assert.equal(await page.locator("#opp-name").innerText(),name);
      assert.equal(await page.locator("#rate").innerText(),"—");
      assert.match(await page.locator("#sample").innerText(),/No held-out evaluation|measure this pairing/);
      const card=page.locator("#learner-provenance");
      assert.ok((await card.innerText()).includes(row.checkpoint.file+" · "+row.checkpoint.key));
      assert.ok((await card.getAttribute("title")).includes(row.checkpoint.file_sha256));
    }
    const presets=page.locator("#veteran-openings");
    if(["tiers","midpoints"].includes(catalog.lineup)&&!catalog.reference.checkpoint){
      await presets.locator("summary").click();
      for(const href of await presets.locator("a").evaluateAll(links=>links.map(a=>a.href))){
        const q=new URL(href).searchParams;
        assert.equal(q.get("opponent"),"veteran");assert.equal(q.get("series_identity"),catalog.series_identity);
      }
    }else assert.ok(await presets.isHidden());
    await page.getByRole("link",{name:"Match series"}).click();await page.waitForSelector("#run:enabled");
    assert.equal(await page.getByLabel("First opponent").inputValue(),first);
    assert.equal(await page.getByLabel("Second opponent").inputValue(),second);
    assert.doesNotMatch(await page.locator(".series-intro").innerText(),/same trained Veteran|same Gymnasium learner/);
    await page.getByLabel("Number of seeds").fill("1");await page.getByLabel("Starting seed").fill("11");
    await page.locator("#run").focus();await page.keyboard.press("Enter");
    const links=page.locator(".game-result");await links.nth(3).waitFor();
    const urls=await links.evaluateAll(list=>list.map(a=>a.href));
    const savedEvent=page.waitForEvent("download");await page.locator("#download-results").click();
    const raw=await readFile(await(await savedEvent).path()),series=JSON.parse(raw);
    assert.deepEqual(series.opponents,[first,second]);assert.equal(series.completed_games,4);
    for(const name of ["reference",first,second]){
      assert.deepEqual(series.policies[name],catalog.policy_provenance[name]);
    }
    await page.reload();await links.nth(3).waitFor();
    assert.deepEqual(await links.evaluateAll(list=>list.map(a=>a.href)),urls);
    await page.locator("#reset").click();
    await page.getByLabel("Open results").setInputFiles(file("series.json",raw));await links.nth(3).waitFor();
    assert.deepEqual(await links.evaluateAll(list=>list.map(a=>a.href)),urls);
    const altered=structuredClone(series);altered.policies[first].checkpoint_sha256="0".repeat(64);
    await page.getByLabel("Open results").setInputFiles(file("changed.json",Buffer.from(JSON.stringify(altered))));
    await page.waitForFunction(()=>document.querySelector("#error").textContent.includes("Could not open results"));
    assert.equal(await links.count(),4);
    for(const [i,name] of [first,first,second,second].entries()){
      const q=new URL(urls[i]).searchParams;
      assert.equal(q.get("opponent"),name);assert.equal(q.get("reference_side"),String(i%2));
      assert.equal(q.get("series_identity"),catalog.series_identity);
      const battle=await page.context().newPage();
      await battle.goto(urls[i]);await battle.getByRole("button",{name:"Start & step",exact:true}).click();
      await battle.waitForFunction(()=>document.querySelector("#count").textContent==="1");
      assert.equal(await battle.locator("#opp-name").innerText(),name);
      assert.equal(await battle.locator("#deploy-note").isVisible(),i%2===1);
      const replayURL=url(await battle.locator("#replay").getAttribute("href"));
      const replay=await(await battle.request.get(replayURL)).body();
      const verified=battle.waitForResponse(res=>res.url().endsWith("/api/replays/inspect"));
      await battle.getByLabel("Open replay").setInputFiles(file("partial.json",replay));
      const archive=await(await verified).json();
      await battle.waitForFunction(()=>document.querySelector("#mode").textContent==="Partial replay");
      const source=catalog.policy_provenance[name],who=archive.policy_provenance.opponent;
      assert.equal(archive.can_continue,true);assert.equal(archive.opponent,name);
      assert.equal(who.seat,1-i%2);assert.equal(who.model_sha256,source.model_sha256);
      // Format-2 linear replays contain coefficients only. Gym replays also embed the original file hash.
      assert.equal(who.checkpoint_sha256,source.type==="linear"?null:source.checkpoint_sha256);
      const title=await battle.locator("#recorded-opponent").getAttribute("title");
      assert.ok(title.includes(who.model_sha256));if(who.checkpoint_sha256)assert.ok(title.includes(who.checkpoint_sha256));
      assert.equal(await battle.locator("#opp-name").innerText(),name);
      await battle.getByRole("button",{name:"Continue live"}).click();
      await battle.waitForFunction(()=>document.querySelector("#mode").textContent==="Paused");
      await battle.reload();await battle.waitForFunction(()=>document.querySelector("#count").textContent==="1");
      assert.equal(await battle.locator("#opp-name").innerText(),name);
      await battle.close();
    }
    assert.deepEqual(errors,[]);
    console.log("Named checkpoints verified in setup, imported and refreshed four-game series, both seats, paused replays and source digests.");
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
