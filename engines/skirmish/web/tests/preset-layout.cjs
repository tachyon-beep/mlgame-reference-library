// Run against the default core viewer with scripts/browser_check.py.
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");

async function measureBoard(page,minSize){
  await page.waitForFunction(expected=>{
    const board=document.querySelector("#board");
    return board.width===board.clientWidth&&board.drawnLabels?.A1?.size>=expected-.01;
  },minSize);
  const labels=await page.locator("#board").evaluate(canvas=>canvas.drawnLabels);
  for(const id of ["A1","A2","B1","B2","LADDER","STAIRS"]){
    const size=id==="LADDER"||id==="STAIRS"?minSize:Math.max(12,minSize);
    assert.ok(labels[id].size>=size-.01,id+" label too small");
  }
  for(const route of ["LADDER","STAIRS"]){
    const a=labels[route];
    for(const [key,b] of Object.entries(labels)){
      if(key===route)continue;
      assert.ok(a.right<=b.left||a.left>=b.right||a.bottom<=b.top||a.top>=b.bottom,route+" covers "+key);
    }
  }
}
async function rehearse(browser,width,height,preset){
  const page=await browser.newPage({viewport:{width,height},reducedMotion:"reduce"});
  try{
    // Record actual painted glyph bounds in canvas coordinates after scaling.
    await page.addInitScript(()=>{
      const ctx=CanvasRenderingContext2D.prototype,original=ctx.fillText;
      ctx.fillText=function(text,x,y,...rest){
        if(/^(A1|A2|B1|B2|LADDER|STAIRS)$/.test(text)){
          const t=this.getTransform(),m=this.measureText(text);
          const p=new DOMPoint(x,y).matrixTransform(t);
          (this.canvas.drawnLabels??={})[text]={size:parseFloat(this.font.match(/[\d.]+px/)[0])*t.d,
            left:p.x-m.actualBoundingBoxLeft*t.a,right:p.x+m.actualBoundingBoxRight*t.a,
            top:p.y-m.actualBoundingBoxAscent*t.d,bottom:p.y+m.actualBoundingBoxDescent*t.d};
        }
        return original.apply(this,[text,x,y,...rest]);
      };
    });
    await page.goto(process.argv[2]);await page.waitForSelector("#fight:enabled");
    const visible=selector=>page.locator(selector).evaluate(el=>{
      const r=el.getBoundingClientRect();
      return r.width>0&&r.top>=0&&r.bottom<=innerHeight&&r.left>=0&&r.right<=innerWidth;
    });
    assert.ok(await visible("#veteran-openings summary"));assert.ok(await visible(".transport"));
    await page.keyboard.press("Tab");await page.keyboard.press("Tab");
    assert.ok(await page.locator("#veteran-openings summary").evaluate(el=>el===document.activeElement&&el.matches(":focus-visible")));
    await page.keyboard.press("Enter");await page.keyboard.press("Tab");
    if(preset==="Ladder")await page.keyboard.press("Tab");
    assert.equal(await page.evaluate(()=>document.activeElement.textContent),preset);
    await Promise.all([page.waitForURL(/opponent=veteran/),page.keyboard.press("Enter")]);
    await page.waitForSelector("#step:enabled");
    // Reach Start & step using ordinary tab order, then advance twice with Enter alone.
    for(let i=0;i<10&&await page.evaluate(()=>document.activeElement.id!=="step");i++)await page.keyboard.press("Tab");
    assert.equal(await page.evaluate(()=>document.activeElement.id),"step");
    for(const n of [1,2]){
      await page.keyboard.press("Enter");
      await page.waitForFunction(n=>document.querySelector("#count").textContent===String(n)&&document.activeElement.id==="step",n);
    }
    assert.ok((await page.locator("#caption").textContent()).includes("via "+preset.toLowerCase()));
    await page.selectOption("#trail-fighter",{label:"B1"});await page.locator("#present").focus();await page.keyboard.press("Enter");
    await measureBoard(page,width>=800?16:11);
    assert.ok((await page.locator("#board").getAttribute("aria-label")).includes("B1"));
    for(const selector of ["#board",".transport","#caption","#trail-picker","#speed","#present"])assert.ok(await visible(selector),selector);
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth===innerWidth&&document.documentElement.scrollHeight===innerHeight));
    await page.keyboard.press("Escape");assert.equal(await page.evaluate(()=>document.activeElement.id),"present");
    assert.equal(await page.locator("#count").textContent(),"2");
    await page.keyboard.press("Enter");await page.keyboard.press("Tab");await page.keyboard.press("Tab");
    assert.ok(await page.locator("#available-actions > summary").evaluate(el=>el===document.activeElement));
    await page.keyboard.press("Tab");
    assert.equal(await page.evaluate(()=>document.activeElement.id),"pause");
    await page.keyboard.press("Space");await page.waitForFunction(()=>document.querySelector("#mode").textContent==="Live");
    await page.keyboard.press("Space");await page.waitForFunction(()=>document.querySelector("#mode").textContent==="Paused");
  }finally{await page.close()}
}
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{await rehearse(browser,1280,720,"Stairs");await rehearse(browser,390,844,"Ladder");
    console.log("Veteran presets, keyboard stepping, readable fighter/route labels and presenter controls passed at 1280×720 and 390×844.");
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
