// Print the local master. PDF folios are filled by print_book.py between passes.
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const {pathToFileURL} = require('node:url');

async function print() {
  const [master, output] = process.argv.slice(2);
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH});
  try {
    const page = await browser.newPage({offline: true});
    await page.goto(pathToFileURL(master).href, {timeout: 120000});
    // Match the A4 content area (210 mm minus two 17 mm margins).
    await page.setViewportSize({width: Math.floor(176 * 96 / 25.4), height: 1000});
    await page.emulateMedia({media: 'print'});
    const problems = await page.evaluate(() => {
      const issues = [];
      for (const table of document.querySelectorAll('table')) {
        const section = table.closest('article').id;
        if (table.getBoundingClientRect().right > document.documentElement.clientWidth + 1) {
          issues.push(section + ': table exceeds the page width');
        }
        const label = table.caption?.textContent || table.tHead?.innerText || 'unnamed table';
        const headers = table.tHead?.querySelectorAll('th');
        if (!headers?.length || Array.from(table.tHead.rows).some(row =>
          Array.from(row.cells).some(cell => cell.tagName !== 'TH' || !['col', 'colgroup'].includes(cell.scope)))) {
          issues.push(section + ': missing scoped column headers in ' + label);
        }
        for (const cell of table.querySelectorAll('th,td')) {
          // Computed print sizes are expressed in CSS pixels (96 px per 72 pt).
          if (parseFloat(getComputedStyle(cell).fontSize) + 0.01 < 9.5 * 96 / 72) {
            issues.push(section + ': table cell below 9.5 pt in ' + label);
          }
          if (cell.scrollWidth > cell.clientWidth + 2) {
            issues.push(section + ': overflowing cell ' + cell.textContent.slice(0, 60));
          }
          if (cell.tagName !== 'TH') continue;
          const walker = document.createTreeWalker(cell, NodeFilter.SHOW_TEXT);
          while (walker.nextNode()) {
            for (const word of walker.currentNode.data.matchAll(/[A-Za-z]+/g)) {
              const range = document.createRange();
              range.setStart(walker.currentNode, word.index);
              range.setEnd(walker.currentNode, word.index + word[0].length);
              const rects = Array.from(range.getClientRects());
              if (rects.some(rect => Math.abs(rect.top - rects[0].top) > 1)) {
                issues.push(section + ': split header word ' + word[0]);
              }
            }
          }
        }
      }
      for (const folio of document.querySelectorAll('.print-topics li > .folio')) {
        const row = folio.parentElement;
        if (folio.scrollWidth > folio.clientWidth + 1 ||
            folio.getBoundingClientRect().right > row.getBoundingClientRect().right + 1) {
          issues.push('Clipped topic folio: ' + row.textContent);
        }
      }
      for (const list of document.querySelectorAll('p.refs')) {
        const label = list.querySelector('strong');
        if (label?.innerText !== 'Related rules · Book pages') issues.push('Missing related-rule list label');
        for (const link of list.querySelectorAll('a')) {
          const folio = link.querySelector('[data-folio]');
          if (!folio || '#' + folio.dataset.folio !== link.hash || !/^\d+$/.test(folio.innerText)) {
            issues.push('Missing or mismatched related-rule locator: ' + link.innerText);
          }
        }
      }
      return issues;
    });
    if (problems.length) throw new Error(problems.length + ' print layout issues: ' + problems.slice(0, 12).join(' / '));
    await page.pdf({path: output, preferCSSPageSize: true, printBackground: true,
      tagged: true, outline: true, timeout: 600000});
  } finally {
    await browser.close();
  }
}

print().catch(error => {console.error(error); process.exitCode = 1;});
