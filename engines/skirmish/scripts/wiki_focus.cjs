// node scripts/wiki_focus.cjs [path to the standalone reader]
const assert=require("node:assert/strict");
const path=require("node:path");
const {pathToFileURL}=require("node:url");
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||"playwright");
const url=pathToFileURL(path.resolve(process.argv[2]||"rules/neutral/wiki/index.html")).href;

async function run(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try{
    const context=await browser.newContext({offline:true,hasTouch:true});
    const page=await context.newPage(), errors=[];
    page.on("pageerror",e=>errors.push(e.message));
    const focus=()=>page.evaluate(()=>({tag:document.activeElement.tagName,href:document.activeElement.getAttribute("href")}));
    const article=async id=>page.waitForFunction(expected=>!document.querySelector("#article").hidden&&document.querySelector(".infobox code")?.textContent===expected,id);
    await page.goto(url);
    await page.locator("#query").fill("recovery");
    await page.locator("#next").focus();await page.keyboard.press("Enter");
    const range=await page.locator("#count").innerText();
    assert.match(range,/^31–60 of /);
    const entries=await page.locator("#results a").evaluateAll(links=>links.map(a=>a.hash.slice(1)));
    const selected=await page.evaluate(entries=>{
      const rules=JSON.parse(document.querySelector("#data").textContent);
      return entries.find(id=>rules.find(r=>r.id===id)?.related.some(r=>r!==id));
    },entries);
    assert.ok(selected);
    const origin=page.locator('#results a[href="#'+selected+'"]');
    await origin.focus();await page.keyboard.press("Enter");await article(selected);
    console.log("Opening page-two result:",await focus());
    assert.equal((await focus()).tag,"H1");
    const related=page.locator('#article > ul a:not([href="#'+selected+'"])').first();
    const target=await related.getAttribute("href");
    await related.focus();await page.keyboard.press("Enter");await article(target.slice(1));
    assert.equal((await focus()).tag,"H1");
    await page.goBack();await article(selected);
    assert.equal((await focus()).href,target,"Back restores the related-rule link in the article");
    await page.goBack();await page.locator("#catalog").waitFor();
    assert.equal((await focus()).href,"#"+selected);
    assert.equal(await page.locator("#query").inputValue(),"recovery");
    assert.equal(await page.locator("#count").innerText(),range);
    await page.keyboard.press("Enter");await article(selected);assert.equal((await focus()).tag,"H1");
    // A fresh direct entry must not inherit this tab's old focus or filtered results.
    const direct=await context.newPage();
    await direct.goto(url+target);await direct.waitForFunction(id=>document.querySelector(".infobox code")?.textContent===id,target.slice(1));
    assert.equal(await direct.evaluate(()=>document.activeElement.tagName),"H1");
    await direct.setViewportSize({width:390,height:844});
    await direct.getByRole("link",{name:"Library",exact:true}).tap();
    await direct.locator("#catalog").waitFor();assert.equal(await direct.locator("#query").inputValue(),"");
    await direct.locator("#results a").first().tap();await direct.locator("#article h1").waitFor();
    assert.deepEqual(errors,[]);
    console.log("Verified offline search, page-two results, related-link round trip, direct hash entry, keyboard and touch.");
  }finally{await browser.close();}
}
run().catch(error=>{console.error(error);process.exitCode=1});
