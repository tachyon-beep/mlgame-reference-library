// Print the local master. PDF folios are filled by print_book.py between passes.
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const {pathToFileURL} = require('node:url');

async function print() {
  const [master, output] = process.argv.slice(2);
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH});
  try {
    const page = await browser.newPage({offline: true});
    await page.goto(pathToFileURL(master).href, {timeout: 120000});
    await page.pdf({path: output, preferCSSPageSize: true, printBackground: true,
      tagged: true, outline: true, timeout: 600000});
  } finally {
    await browser.close();
  }
}

print().catch(error => {console.error(error); process.exitCode = 1;});
