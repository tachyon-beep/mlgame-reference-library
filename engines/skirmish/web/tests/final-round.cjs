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
      ["gym-half",162407559848276,0,110,"Reference wins"],["rookie",272000273,1,122,"Draw · round limit"],
      ["veteran",2,0,85,"Draw · round limit"],
      ["veteran",26884122844852,1,112,"Draw · round limit"]
    ]){
      await page.goto(new URL("/?"+new URLSearchParams({opponent,seed,reference_side:side}),base).href);
      await page.getByRole("button",{name:"Start & step"}).click();await at(1);
      assert.equal(await round.innerText(),"01");
      assert.equal(await page.locator("#round-limit").textContent(),"of 18");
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
        assert.equal(await page.locator("#round-limit").textContent(),"of 18");
        for(const selector of ["#round-stakes","#round","#round-limit","#step"]){
          const box=await page.locator(selector).boundingBox();
          assert.ok(box&&box.x>=0&&box.y>=0&&box.x+box.width<=width+1&&box.y+box.height<=height+1,selector);
        }
        const bounds=await page.locator(".scoreboard").evaluate(board=>{
          const rect=selector=>board.querySelector(selector).getBoundingClientRect();
          const teams=[rect(".ref"),rect(".opp")].sort((a,b)=>a.left-b.left);
          return {left:teams[0].right,centerLeft:rect(".round").left,
            centerRight:rect(".round").right,right:teams[1].left,
            roundBottom:rect("#round").bottom,limitTop:rect("#round-limit").top,
            limitBottom:rect("#round-limit").bottom,phaseTop:rect("#phase").top};
        });
        assert.ok(bounds.left<=bounds.centerLeft&&bounds.centerRight<=bounds.right);
        assert.ok(bounds.roundBottom<=bounds.limitTop&&bounds.limitBottom<=bounds.phaseTop);
        await page.keyboard.press("Escape");
      }
      await page.locator("#step").click();await at(total);
      const draw=ending.startsWith("Draw");
      assert.equal(await cue.isVisible(),draw);
      if(draw)assert.match(await cue.innerText(),/Round 18 ended\s+Both gangs still had at least one fighter on the board\./);
      assert.equal(await result.innerText(),ending);
      const replay=await(await page.request.get(replayURL)).json();
      const idx=replay.decisions.findIndex(d=>d.state.round===replay.initial.round_limit)+1;
      assert.ok(idx>0&&idx<total);
      await page.getByLabel("Open replay").setInputFiles({name:"outcome.json",mimeType:"application/json",buffer:Buffer.from(JSON.stringify(replay))});
      await page.waitForFunction(()=>document.querySelector("#count").textContent==="0"&&document.querySelector("#mode").textContent.toLowerCase().includes("replay"));
      await slider.fill(String(idx-1));assert.ok(await cue.isHidden());
      await slider.fill(String(idx));assert.ok(await cue.isVisible());
      await slider.fill(String(total));assert.equal(await cue.isVisible(),draw);assert.equal(await result.innerText(),ending);
      if(draw){
        await page.locator("#present").click();
        assert.equal(await page.locator("#ref-on-board").innerText(),opponent==="rookie"?"2 on board · B1, B2":"1 on board · "+(side?"B1":"A2"));
        assert.equal(await page.locator("#opp-on-board").innerText(),side?"2 on board · A1, A2":"1 on board · B1");
        for(const [width,height] of [[1280,720],[390,844]]){
          await page.setViewportSize({width,height});
          for(const item of [cue,result,page.locator("#caption")]){
            const box=await item.boundingBox();
            assert.ok(box&&box.y>=0&&box.y+box.height<=height+1&&box.x>=0&&box.x+box.width<=width+1);
          }
          if(process.argv[3]&&seed===26884122844852)await page.screenshot({path:process.argv[3]+"-"+seed+"-"+width+".png"});
        }
        await page.locator("#present").click();
      }
      console.log(opponent,seed,"final round began at",idx,"and ended at",total,ending);
    }
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
