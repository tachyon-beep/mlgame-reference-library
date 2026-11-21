// Add gym-half from experiments/gym_scale_v5/results/checkpoints/gym-scale-0.5.json to the tiers lineup.
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const base=process.argv[2];
async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({viewport:{width:1280,height:720},reducedMotion:"reduce"});
    const cue=page.locator("#round-stakes"), round=page.locator("#round"), result=page.locator("#result");
    const slider=page.getByRole("slider",{name:/Decision/});
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    for(const [opponent,seed,side,total,ending] of [
      ["gym-half",162407559848276,0,110,"Reference wins"],["rookie",272000273,1,122,"Draw · round limit"]
    ]){
      await page.goto(new URL("/?"+new URLSearchParams({opponent,seed,reference_side:side}),base).href);
      await page.getByRole("button",{name:"Start & step"}).click();await at(1);
      assert.ok(await cue.isHidden());
      const replayURL=new URL(await page.locator("#replay").getAttribute("href"),base).href;
      const match=replayURL.replace(/\/replay$/,"");
      for(let seen=1;seen<total-2;seen++){
        const reply=await page.request.post(match+"/step",{data:{after:seen}});assert.ok(reply.ok());
      }
      await page.reload();await at(total-2);
      await page.locator("#step").click();await at(total-1);
      assert.equal(await round.innerText(),"18");assert.ok(await cue.isVisible());
      assert.match(await cue.innerText(),/Final round\s+A draw if both gangs have a fighter on the board at round end\./);
      assert.ok(await result.isHidden());
      for(const [width,height] of [[1280,720],[390,844]]){
        await page.setViewportSize({width,height});
        assert.ok(await page.locator("#ref-squad").isVisible());
        await page.locator("#present").click();
        for(const selector of ["#round-stakes","#round","#step"]){
          const box=await page.locator(selector).boundingBox();
          assert.ok(box&&box.x>=0&&box.y>=0&&box.x+box.width<=width+1&&box.y+box.height<=height+1,selector);
        }
        await page.keyboard.press("Escape");
      }
      await page.locator("#step").click();await at(total);assert.ok(await cue.isHidden());
      assert.equal(await result.innerText(),ending);
      const replay=await(await page.request.get(replayURL)).json();
      const idx=replay.decisions.findIndex(d=>d.state.round===replay.initial.round_limit)+1;
      assert.ok(idx>0&&idx<total);
      await page.getByLabel("Open replay").setInputFiles({name:"outcome.json",mimeType:"application/json",buffer:Buffer.from(JSON.stringify(replay))});
      await page.waitForFunction(()=>document.querySelector("#count").textContent==="0"&&document.querySelector("#mode").textContent.toLowerCase().includes("replay"));
      await slider.fill(String(idx-1));assert.ok(await cue.isHidden());
      await slider.fill(String(idx));assert.ok(await cue.isVisible());
      await slider.fill(String(total));assert.ok(await cue.isHidden());assert.equal(await result.innerText(),ending);
      console.log(opponent,seed,"final round began at",idx,"and ended at",total,ending);
    }
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
