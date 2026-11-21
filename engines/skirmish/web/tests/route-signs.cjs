// python3 scripts/browser_check.py --lineup scales web/tests/route-signs.cjs
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const base=process.argv[2];

// Read the real canvas pen position at the start of each route sign's connector,
// and the translated origin of each painted fighter. All values are in canvas pixels.
function measurePaint(){
  const ctx=CanvasRenderingContext2D.prototype;
  const moveTo=ctx.moveTo,lineTo=ctx.lineTo,stroke=ctx.stroke,fillText=ctx.fillText,clear=ctx.clearRect;
  ctx.clearRect=function(){
    this.canvas.routeRails=[];
    return clear.apply(this,arguments);
  };
  ctx.lineTo=function(x,y){
    this.lastLine=new DOMPoint(x,y).matrixTransform(this.getTransform()).toJSON();
    return lineTo.apply(this,arguments);
  };
  ctx.moveTo=function(x,y){
    this.lastMove=new DOMPoint(x,y).matrixTransform(this.getTransform()).toJSON();
    return moveTo.apply(this,arguments);
  };
  ctx.stroke=function(){
    if(["#7edbd5","#ff9b75"].includes(this.strokeStyle)&&
        [1.3,2.3].some(width=>Math.abs(this.lineWidth-width)<1e-5)&&this.canvas.routeRails.length<2){
      this.canvas.routeRails.push([this.lastMove,this.lastLine]);
    }
    if(Math.abs(this.lineWidth-0.8)<1e-5&&["#e4d78e","#d1dac3"].includes(this.strokeStyle)){
      (this.canvas.signs??={})[this.strokeStyle==="#e4d78e"?"ladder":"stairs"]=this.lastMove;
    }
    return stroke.apply(this,arguments);
  };
  ctx.fillText=function(text){
    if(/^[AB][12]/.test(text)){
      const {e:x,f:y}=this.getTransform();
      (this.canvas.fighterOrigins??={})[text.slice(0,2)]={x,y};
    }
    return fillText.apply(this,arguments);
  };
}
function samePoint(got,want){
  assert.ok(Math.hypot(got.x-want.x,got.y-want.y)<0.01,JSON.stringify({got,want}));
}
async function check(browser,width,height){
  const page=await browser.newPage({viewport:{width,height},reducedMotion:"reduce"});
  try{
    await page.addInitScript(measurePaint);
    const board=page.locator("#board"),step=page.locator("#step"),trail=page.getByLabel("Movement trail");
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    const signs=()=>board.evaluate(c=>c.signs);
    async function open(seed){
      await page.goto(new URL("/?opponent=scale_100&seed="+seed,base).href);
      await page.getByRole("button",{name:"Start & step"}).click();await at(1);
      await page.locator("#present").click();
      await page.waitForFunction(()=>{const c=document.querySelector("#board");return c.width===c.clientWidth&&c.signs?.stairs});
      return await signs();
    }
    async function reach(start,end){
      for(let n=start+1;n<=end;n++){await step.click();await at(n)}
    }
    async function connector(decision,actor,kind){
      await step.click();await at(decision);
      const {signs,routeRails,fighterOrigins}=await board.evaluate(c=>({signs:c.signs,routeRails:c.routeRails,fighterOrigins:c.fighterOrigins}));
      const anchor=signs[kind];
      assert.equal(routeRails.length,2);
      const mid=(p,q)=>({x:(p.x+q.x)/2,y:(p.y+q.y)/2});
      const start=mid(routeRails[0][0],routeRails[1][0]),end=mid(routeRails[0][1],routeRails[1][1]);
      const fighter=fighterOrigins[actor];
      samePoint(fighter,Math.hypot(fighter.x-end.x,fighter.y-end.y)<0.01?end:start);
      samePoint(anchor,mid(start,end));
      return anchor;
    }

    const preview=await open(834120128);
    const east=await connector(2,"B1","ladder");
    assert.ok(east.x>preview.ladder.x);
    await reach(2,3);assert.ok((await signs()).ladder.x<width/2);
    await page.locator("#present").click();await page.locator("#decision-position").fill("2");await at(2);
    await page.locator("#present").click();
    await page.waitForFunction(x=>Math.abs(document.querySelector("#board").signs.ladder.x-x)<0.01,east.x);
    await reach(2,32);await connector(33,"A1","stairs");

    await open(126993041228380);await reach(1,8);
    const west=await connector(9,"A2","ladder");await reach(9,18);
    const eastern=await connector(19,"B2","ladder");
    assert.ok(eastern.x>west.x);
    await trail.selectOption({label:"A2"});assert.ok((await signs()).ladder.x<width/2);
    await trail.selectOption("");assert.ok((await signs()).ladder.x>width/2);
    await reach(19,28);await connector(29,"B2","stairs");
  }finally{await page.close()}
}
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{await check(browser,390,844);await check(browser,1280,720)}
  finally{await browser.close()}
  console.log("Canvas route signs point to the active ladder and stairs on either side, including rewind and selected-trail precedence.");
})().catch(error=>{console.error(error);process.exitCode=1});
