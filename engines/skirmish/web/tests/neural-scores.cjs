// --lineup scales --reference-checkpoint experiments/external_gym/results/actors.json --reference-key 516101:trained
const assert=require("node:assert/strict");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const page=await browser.newPage({viewport:{width:390,height:844},reducedMotion:"reduce"});
    const area=page.locator("#score-details"),scores=page.locator("#score-toggle");
    const at=n=>page.waitForFunction(i=>document.querySelector("#count").textContent===String(i),n);
    async function inspect(n,archived=false){
      const panel=page.locator("#decisions");
      if(!await panel.evaluate(e=>e.open))await panel.locator("summary").click();
      const response=page.waitForResponse(r=>r.url().endsWith("/breakdown"));
      await scores.click();
      const res=await response,data=await res.json();
      assert.equal(res.request().method(),archived?"POST":"GET");
      assert.equal(data.method,"integrated_gradients");
      const tbl=area.getByRole("table");await tbl.waitFor();
      assert.match(await area.innerText(),n===2?/Selected — A1 · Move to West barricade .*29.1%/:/Selected — A1 · Move to West stairwell .*9.1%/);
      assert.match(await area.innerText(),n===2?/alternative — A1 · Move to West gantry .*21.9%/:/alternative — A1 · Aim · 17.9%/);
      assert.equal(Math.sign(data.gap),n===2?1:-1);
      assert.deepEqual(await tbl.locator("th").allTextContents(),["Feature","Selected input","Alternative input","Contribution"]);
      const rows=await tbl.locator("tbody tr").all();
      assert.equal(rows.length,data.terms.length);
      for(const [i,term] of data.terms.entries()){
        const cells=await rows[i].locator("td").allTextContents();
        assert.deepEqual(cells.slice(1,3),[String(term.chosen_value),String(term.alternative_value)]);
        assert.ok(Math.abs(Number(cells[3].replace("−","-"))-term.contribution)<0.00051);
      }
      const wrapper=area.getByRole("region",{name:"Neural score contributions"});
      assert.ok(await wrapper.evaluate(e=>e.getBoundingClientRect().right<=innerWidth&&
        (e.scrollWidth<=e.clientWidth+1||getComputedStyle(e).overflowX==="auto")));
      await scores.click();
    }
    await page.goto(new URL("/?opponent=scale_0&seed=131736972230440&reference_side=0",process.argv[2]).href);
    await page.getByRole("button",{name:"Start & step"}).click();await at(1);
    for(let i=2;i<=8;i++){await page.locator("#step").click();await at(i);if(i===2||i===8)await inspect(i)}
    const url=new URL(await page.locator("#replay").getAttribute("href"),process.argv[2]);
    const buffer=await(await page.request.get(url.href)).body();
    await page.getByLabel("Open replay").setInputFiles({name:"neural.json",mimeType:"application/json",buffer});
    await at(0);await page.locator("#decision-position").fill("2");await inspect(2,true);
    await page.locator("#decision-position").fill("8");await inspect(8,true);
    console.log("Verified neural score contributions and raw inputs for live and archived #2 and #8 at 390px.");
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
