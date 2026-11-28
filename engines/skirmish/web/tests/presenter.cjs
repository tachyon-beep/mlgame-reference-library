// Run with scripts/browser_check.py on the tiers or gym lineup.
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const base=process.argv[2];
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({viewport:{width:1280,height:720},reducedMotion:"reduce"});
    const errors=[];page.on("pageerror",e=>errors.push(e.message));
    const cat=await(await page.request.get(new URL("/api/policies",base).href)).json();
    const gym=cat.lineup==="gym",opponent=gym?"trained":"veteran",fighter=gym?"B2":"B1";
    const url=new URL("/?opponent="+opponent+"&seed=269000061",base);
    await page.goto(url.href);await page.waitForSelector("#fight:enabled");
    assert.ok(await page.locator("#present").isHidden());
    await page.getByLabel("Match seed").focus();await page.keyboard.press("Escape");
    assert.equal(await page.getByLabel("Match seed").inputValue(),"269000061");
    await page.locator("#fight").click();await page.getByRole("button",{name:"Pause",exact:true}).click();
    const id=await page.evaluate(()=>sessionStorage.getItem("underhive.live-match"));
    const stage=page.getByRole("button",{name:"Presenter view",exact:true});
    const leave=page.getByRole("button",{name:"Exit presenter view",exact:true});
    const step=async n=>{await page.getByRole("button",{name:"Step",exact:true}).click();await page.waitForFunction(n=>Number(document.querySelector("#count").textContent)===n,n)};
    const layout=async()=>page.evaluate(()=>{
      const visible=id=>{
        const rect=document.getElementById(id).getBoundingClientRect();
        return rect.width>0&&rect.height>0&&rect.top>=0&&rect.bottom<=innerHeight+.5&&rect.left>=0&&rect.right<=innerWidth+.5;
      };
      return {fits:document.documentElement.scrollWidth<=innerWidth&&document.documentElement.scrollHeight<=innerHeight&&scrollY===0,
        elements:["board","caption","ref-name","opp-name","round","step","pause","present"].every(visible),
        caption:parseFloat(getComputedStyle(document.querySelector("#caption")).fontSize),height:document.querySelector("#board").clientHeight};
    });
    await page.getByLabel("Movement trail").selectOption({label:fighter});await step(1);
    await stage.click();const start=await layout();
    assert.ok(start.fits&&start.elements);assert.ok(start.caption>=32&&start.height>400);
    assert.ok(await page.locator(".side").isHidden());assert.equal(await page.locator("#mode").textContent(),"Paused");
    await step(2);
    assert.ok((await page.locator("#caption-byline").textContent()).includes(cat.opponents.find(o=>o.id===opponent).label));
    assert.ok(await page.locator("#caption-action").isVisible());
    assert.equal(await page.getByLabel("Movement trail").inputValue(),gym?"3":"2");
    if(process.env.PRESENTER_SCREENSHOT)await page.screenshot({path:process.env.PRESENTER_SCREENSHOT});
    // Editable controls own their keys, including a native select's dismissal key.
    await page.locator("#speed").focus();await page.keyboard.press("Escape");assert.ok(await leave.isVisible());
    await leave.focus();await page.keyboard.press("Escape");assert.ok(await stage.isVisible());
    assert.ok(await page.locator(".side").isVisible());assert.equal(await page.locator("#count").textContent(),"2");
    assert.equal(await page.getByLabel("Movement trail").inputValue(),gym?"3":"2");
    // Switching views during playback keeps it running.
    await page.getByRole("button",{name:"Resume",exact:true}).click();await stage.click();
    assert.equal(await page.locator("#mode").textContent(),"Live");await page.getByRole("button",{name:"Pause",exact:true}).click();
    assert.equal(await page.evaluate(()=>sessionStorage.getItem("underhive.live-match")),id);
    await page.setViewportSize({width:360,height:640});
    let n=Number(await page.locator("#count").textContent());
    while(!await page.locator("#caption-dice").textContent()&&n<65){await step(++n)}
    assert.ok(await page.locator("#caption-dice").textContent(),"exercise multi-line dice detail on phone");
    const small=await layout();assert.ok(small.fits&&small.elements);assert.ok(small.caption>=22&&small.height>=230);
    if(process.env.PRESENTER_MOBILE_SCREENSHOT)await page.screenshot({path:process.env.PRESENTER_MOBILE_SCREENSHOT});
    await leave.click();assert.ok(await page.locator(".side").isVisible());assert.equal(await page.locator("#count").textContent(),String(n));
    assert.deepEqual(errors,[]);
    console.log((gym?"Gymnasium":"Tier")+" presenter view passed at 1280×720 and 360×640: score/caption/controls fit, paused/live flow, responsive dice, keyboard exit, trail and match identity.");
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
