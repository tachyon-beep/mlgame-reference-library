// --lineup scales --reference-checkpoint experiments/external_gym/results/actors.json --reference-key 516101:trained
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({viewport:{width:1280,height:720},reducedMotion:"reduce"});
    await page.addInitScript(()=>{
      const ctx=CanvasRenderingContext2D.prototype,fill=ctx.fillText;
      ctx.fillText=function(text,x,y){
        if(text==="LADDER"||text==="STAIRS"){
          const r=this.canvas.getBoundingClientRect(),m=this.measureText(text);
          (this.canvas.routeText??={})[text]={left:r.left+x,right:r.left+x+m.width,top:r.top+y-m.actualBoundingBoxAscent,bottom:r.top+y+m.actualBoundingBoxDescent};
        }
        return fill.apply(this,arguments);
      };
    });
    const picker=page.getByLabel("Movement trail"),badge=page.locator("#result");
    const rect=el=>el.getBoundingClientRect().toJSON();
    const overlaps=(a,b)=>a.left<b.right&&b.left<a.right&&a.top<b.bottom&&b.top<a.bottom;
    for(const [seed,end,title] of [[262445509669853,121,"Draw · round limit"],[2,68,"Reference wins"]]){
      await page.goto(new URL("/?opponent=scale_0&reference_side=0&seed="+seed,process.argv[2]).href);
      await page.getByRole("button",{name:"Start & step"}).click();await page.waitForSelector("#decision-link[href]");
      const replay=new URL(await page.locator("#replay").getAttribute("href"),process.argv[2]);
      for(let i=1;i<end;i++)assert.ok((await page.request.post(replay.href.replace(/replay$/,"step"),{data:{after:i}})).ok());
      await page.reload();await badge.waitFor();assert.equal(await badge.innerText(),title);
      await page.locator("#present").click();
      for(const [width,height] of [[1280,720],[390,844]]){
        await page.setViewportSize({width,height});await picker.selectOption({label:"A2"});
        await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
        const canvas=page.locator("#board"),stage=await canvas.evaluate(rect),b=await badge.evaluate(rect);
        const signs=await canvas.evaluate(el=>el.routeText);
        assert.equal(Object.keys(signs).length,2);
        if(process.env.TRAIL_GEOMETRY)console.log(width,seed,JSON.stringify({badge:b,signs}));
        assert.ok(!Object.values(signs).some(s=>overlaps(b,s)),"Result covers a route sign");
        assert.ok(!overlaps(stage,b),"Result covers the selected movement trail");
        assert.ok(b.left>=0&&b.right<=width&&b.bottom<=height);
        if(process.env.TRAIL_CAPTURE)await page.screenshot({path:process.env.TRAIL_CAPTURE+"-"+width+"-"+seed+".png"});
        await picker.selectOption("");assert.equal(await badge.innerText(),title);
        assert.ok(overlaps(await canvas.evaluate(rect),await badge.evaluate(rect)),"Original result placement when trail is off");
      }
    }
    console.log("Verified single result badge clear of the selected trail and both route labels, draw and elimination at 390px and 1280px.");
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
