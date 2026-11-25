const fs = require('node:fs');
const {execFileSync} = require('node:child_process');
const {pathToFileURL} = require('node:url');
const path = require('node:path');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
(async()=>{
 const [input,output]=process.argv.slice(2);
 const browser=await chromium.launch({executablePath:process.env.PRINT_CHROMIUM || undefined});
 try {
  const page=await browser.newPage();
  await page.route(/^https?:/,route=>route.abort());
  await page.goto(pathToFileURL(path.resolve(input)).href);
  await page.emulateMedia({media:'print'});await page.evaluate(()=>document.fonts.ready);
  const pdf=()=>page.pdf({path:output,preferCSSPageSize:true,printBackground:true,outline:true,tagged:true});
  function destinations(){return Object.fromEntries(Array.from(execFileSync('pdfinfo',['-dests',output],{encoding:'utf8'}).matchAll(/^\s*(\d+)\s+\[.*?\]\s+"([^"]+)"$/gm),m=>[m[2],m[1]]));}
  await pdf();const before=destinations();
  await page.evaluate(mapping=>document.querySelectorAll('.entry').forEach(link=>{
   const number=mapping[decodeURIComponent(link.hash.slice(1))];
   if(!number)throw Error('No destination '+link.hash);
   link.querySelector('b').textContent=number;
  }),before);
  await pdf(); if(JSON.stringify(before)!==JSON.stringify(destinations()))throw Error('Contents pagination changed');
  execFileSync('python3',[path.join(__dirname,'bookmarks.py'),input,output]);
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
