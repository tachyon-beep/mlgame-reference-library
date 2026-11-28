// scripts/browser_check.py --lineup tiers web/tests/played-shot-odds.cjs
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
 try{
  const p=await b.newPage({reducedMotion:"reduce",viewport:{width:390,height:844}}),base=process.argv[2];
  p.setDefaultTimeout(5000);
  const summary=p.locator("#choice-content > .decision-pick").first();
  const at=n=>p.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
  async function game(seed,n){
   await p.goto(new URL("/?opponent=regular&reference_side=0&seed="+seed,base).href);
   await p.getByRole("button",{name:"Start & step"}).click();await at(1);
   const replay=new URL(await p.locator("#replay").getAttribute("href"),base).href;
   for(let i=1;i<n-1;i++)assert.ok((await p.request.post(replay.replace(/replay$/,"step"),{data:{after:i}})).ok());
   await p.reload();await at(n-1);await p.locator("#step").click();await at(n);
   await p.locator("#decisions summary").click();
   return (await p.request.get(replay)).body();
  }
  async function inspectReplay(bytes,n){
   await p.getByLabel("Open replay").setInputFiles({name:"record.json",mimeType:"application/json",buffer:bytes});
   await at(0);await p.locator("#decision-position").fill(String(n));await p.locator("#decisions summary").click();
  }
  const bytes=await game(3409217000,18);
  const check=async(expected)=>{
   const t=await summary.innerText();console.log(t);
   assert.ok(expected.every(fragment=>t.includes(fragment)));assert.ok(!(await p.locator("#caption").innerText()).includes("chance to hit"));
  };
  await check(["chance of choosing this shot was 34.2%.","chance to hit was 50%."]);
  assert.match(await p.locator("#caption-dice").textContent(),/Hit roll 3 \(needs 4\+\)/);
  await inspectReplay(bytes,18);await check(["chance of choosing this shot was 34.2%.","chance to hit was 50%."]);
  for(const mode of ["missing","wrong target","invalid","forced"]){
   await p.route("**/api/replays/inspect",async r=>{
    const res=await r.fetch(),d=await res.json(),f=d.decisions[17];
    if(mode==="missing")delete f.shots;
    if(mode==="invalid")f.shots.forEach(s=>s.hit_probability=1.5);
    if(mode==="wrong target")f.shots.forEach(s=>s.target=99);
    if(mode==="forced"){const action=f.legal.find(a=>a.kind===f.event.kind&&a.fighter===f.event.fighter&&a.target===f.event.target);f.legal=[action];f.choices=[{action,probability:1}]}
    await r.fulfill({json:d});
   },{times:1});
   await inspectReplay(bytes,18);
   if(mode==="forced")await check(["It was the only legal action.","chance to hit was 50%."]);
   else{assert.match(await summary.innerText(),/chance of choosing this shot was 34.2%/);assert.doesNotMatch(await summary.innerText(),/chance to hit/)}
  }
  await game(1,75);await check(["chance of choosing this shot was 18.3%.","chance to hit was 8.3%."]);
  assert.match(await p.locator("#caption-dice").textContent(),/Improbable shot 6 \(needs 6\).*Hit roll 6 \(needs 4\+\)/);
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
