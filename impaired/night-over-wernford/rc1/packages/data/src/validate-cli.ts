/** CLI entry for the data-validation gate (`npm run validate:data`). The checks live in validate.ts. */
import { validateData } from './validate.ts';

const result = validateData();
for (const c of result.checks) console.log(`${c.ok ? 'PASS' : 'FAIL'}  ${c.name}${c.detail ? ' (' + c.detail + ')' : ''}`);
console.log(`\n${result.checks.filter((c) => c.ok).length}/${result.checks.length} checks passed`);
if (!result.ok) {
  console.error('FAILED');
  process.exit(1);
}
console.log('RESULT: PASS');
