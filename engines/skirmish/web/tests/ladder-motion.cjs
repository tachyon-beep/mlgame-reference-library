// --lineup scales --reference-checkpoint experiments/external_gym/results/actors.json --reference-key 516101:trained
const assert=require("node:assert/strict");
const fs=require("node:fs/promises");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    for(const [width,height] of [[390,844],[1280,720]]){
      const page=await browser.newPage({viewport:{width,height},reducedMotion:"no-preference"});
      try{
        async function open(seed){
          await page.goto(new URL("/?opponent=scale_0&reference_side=0&seed="+seed,process.argv[2]).href);
          await page.getByRole("button",{name:"Start & step"}).click();await at(1);await page.locator("#present").click();
          await page.evaluate(async()=>{
            const {Board}=await import("/board.js"),draw=Board.prototype.draw;
            const c=CanvasRenderingContext2D.prototype,move=c.moveTo,line=c.lineTo,stroke=c.stroke,text=c.fillText;
            c.moveTo=function(x,y){this.beginXY=[x,y];return move.apply(this,arguments)};
            c.lineTo=function(x,y){this.endXY=[x,y];return line.apply(this,arguments)};
            c.stroke=function(){
              if(this.limbs&&Math.abs(this.lineWidth-3.1)<.001)this.limbs.push([this.beginXY,this.endXY]);
              return stroke.apply(this,arguments);
            };
            c.fillText=function(name,x,y){
              if(this.limbs&&/^[AB][12]/.test(name)){
                const m=this.getTransform(),id=new DOMPoint(x,y).matrixTransform(m);
                this.canvas.figures[name.slice(0,2)]={limbs:this.limbs,id:[id.x,id.y],origin:[m.e,m.f]};this.limbs=[];
              }
              return text.apply(this,arguments);
            };
            Board.prototype.draw=function(now){
              this.canvas.figures={};this.ctx.limbs=[];window.paintProgress=p=>{window.fraction=p;this.draw(now)};
              draw.call(this,window.fraction==null?now:this.start+this.duration*window.fraction);
            };
            window.fraction=.5;
          });
        }
        const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
        async function reach(from,to){for(let n=from+1;n<=to;n++){await page.locator("#step").click();await at(n)}}
        async function pose(id,fraction,filename){
          const data=await page.locator("#board").evaluate((canvas,[id,fraction,save])=>{
            window.paintProgress(fraction);const shape=canvas.figures[id];
            if(save){
              const crop=document.createElement("canvas");crop.width=220;crop.height=170;
              crop.getContext("2d").drawImage(canvas,shape.origin[0]-55,shape.origin[1]-58,110,85,0,0,220,170);
              shape.image=crop.toDataURL("image/png").split(",")[1];
            }
            return shape;
          },[id,fraction,Boolean(filename&&process.env.POSE_CAPTURE)]);
          if(data.image){await fs.writeFile(process.env.POSE_CAPTURE+"-"+width+"-"+filename+".png",Buffer.from(data.image,"base64"));delete data.image}
          return data;
        }
        await open(131736972230440);await reach(1,2);
        const flat=await pose("A1",.5,"flat");assert.deepEqual(flat.limbs,(await pose("A1",1)).limbs);
        await open(58728128733119);await reach(1,4);
        const mid=await pose("A1",.5,"ascent"),earlier=await pose("A1",.25),settled=await pose("A1",1);
        assert.notDeepEqual(mid.limbs,flat.limbs,"ladder ascent has a distinct silhouette");
        assert.notDeepEqual(mid.limbs,earlier.limbs,"climber changes grip during the movement");
        assert.deepEqual(settled.limbs,flat.limbs);
        assert.ok(mid.id[1]<mid.origin[1]&&mid.id[1]>0);
        await reach(4,20);
        const descent=await pose("A2",.5,"descent");assert.notDeepEqual(descent.limbs,flat.limbs);
        assert.notDeepEqual(descent.limbs,mid.limbs,"descending reverses the grip cycle on the same ladder");
        await reach(20,48);
        const east=await pose("B2",.5,"east"),eastSettled=await pose("B2",1);
        assert.notDeepEqual(east.limbs,eastSettled.limbs);assert.ok(east.id[1]<east.origin[1]);
        await page.emulateMedia({reducedMotion:"reduce"});await open(58728128733119);await reach(1,4);
        assert.deepEqual(await pose("A1",.5),await pose("A1",1));
      }finally{await page.close()}
    }
    console.log("Verified ladder ascent/descent, both teams, distinct animated grips, upright labels and reduced motion at 390px and 1280px.");
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
