/**
 * CLI entry for the data-validation gate (`npm run validate:data`). The checks live in validate.ts.
 * Validates the canonical source of truth (systems/data); the packages/data copies are proven byte-identical by
 * `node scripts/sync-data.mjs --check` and validated by packages/data/test/data.test.ts.
 */
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { validateData } from './validate.ts';

const source = resolve(dirname(fileURLToPath(import.meta.url)), '../../../systems/data');
const result = validateData({ dataDir: source, schemaDir: resolve(source, 'schema') });
console.log(`validating ${source}`);
for (const c of result.checks) console.log(`${c.ok ? 'PASS' : 'FAIL'}  ${c.name}${c.detail ? ' (' + c.detail + ')' : ''}`);
console.log(`\n${result.checks.filter((c) => c.ok).length}/${result.checks.length} checks passed`);
if (!result.ok) {
  console.error('FAILED');
  process.exit(1);
}
console.log('RESULT: PASS');
