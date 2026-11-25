const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL}=require('node:url');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
(async()=>{
 const [input,output]=process.argv.slice(2);
 const browser=await chromium.launch({executablePath:process.env.PRINT_CHROMIUM || undefined});
 try{
 for(const name of fs.readdirSync(input).filter(n=>n.endsWith('.html')).sort()){
  const page=await browser.newPage();await page.route(/^https?:/,route=>route.abort());
  await page.goto(pathToFileURL(path.resolve(input,name)).href);await page.emulateMedia({media:'print'});
  await page.evaluate(()=>document.fonts.ready);
  const stats=await page.evaluate(()=>{
   const sizes=[];for(const el of document.querySelectorAll('.fit')){
    const box=el.parentNode;const space=box.clientHeight-parseFloat(getComputedStyle(box).paddingTop)-parseFloat(getComputedStyle(box).paddingBottom);
    let pt=parseFloat(getComputedStyle(el).fontSize)*.75;
    while(el.getBoundingClientRect().height>space-1 && pt>5){pt-=.15;el.style.fontSize=pt+'pt';}
    if(el.getBoundingClientRect().height>space || pt<6.9)throw Error(el.querySelector('h2').textContent+' at '+pt);
    sizes.push(pt);
   }return [sizes.length,sizes.length?Math.min(...sizes):null];
  });
  for(const paper of ['A4','Letter']){
   const dir=path.join(output,paper);fs.mkdirSync(dir,{recursive:true});
   const book=name.startsWith('07');const margin=book?'14mm 15mm 17mm': '6mm';
   const style=await page.addStyleTag({content:'@page{size:'+paper+';margin:'+margin+';'+(book?'@bottom-center{content:counter(page);font:9pt Lato}':'')+'}'});
   await page.pdf({path:path.join(dir,name.replace('.html','.pdf')),preferCSSPageSize:true,printBackground:true,outline:book});
   await style.evaluate(el=>el.remove());
  }
  console.log(name,stats);await page.close();
 }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
