// Vector coverage report + CI gate.
//
//   node scripts/vector-coverage.mjs           regenerate systems/testing/VECTOR-COVERAGE.md
//   node scripts/vector-coverage.mjs --check   regenerate in memory; exit 1 if any suite's covered count is below its
//                                              floor in scripts/vector-floors.json, if a test claims an ID that no spec
//                                              defines, or if the committed VECTOR-COVERAGE.md is stale
//
// What counts as covered (no substring/comment matching):
//   - engine vector: an object literal { id: '<ID>', title, run } in the VECTORS array of
//     packages/engine/test/vectors/registry.ts (vector-harness.test.ts executes every entry);
//   - client vector: the exact ID appears in the TITLE string of a Playwright test(...) or test.describe(...) call
//     (skip/fixme variants excluded) in a spec file that a Playwright project run by CI executes. CI projects are
//     read from the test:e2e / playwright invocations in ci-disabled/ci.yml (the RC1.0 CI, kept disabled in the library); project -> file mapping from the
//     testMatch/testIgnore regexes in playwright.config.ts.
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { basename, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import ts from 'typescript';

const root = fileURLToPath(new URL('..', import.meta.url));
const read = (p) => readFileSync(join(root, p), 'utf8');
const check = process.argv.includes('--check');
const OUT = 'systems/testing/VECTOR-COVERAGE.md';
const FLOORS = 'scripts/vector-floors.json';
const VECTOR_DIR = 'systems/testing/vectors';
const SUITE_NAMES = { 'core-loop.md': 'core', 'creatures-holdings.md': 'creatures-holdings', 'aftermath.md': 'aftermath', 'client-ux.md': 'client' };
const HEADING = /^### ((?:[A-Z]+-)+[A-Z]*\d+)\b/gm;
const CLIENT_ID = /\bCLIENT-UX-VEC-\d+\b/g;

const parse = (file) => ts.createSourceFile(file, read(file), ts.ScriptTarget.Latest, true, ts.ScriptKind.TS);
const literal = (node) => (node && (ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node)) ? node.text : undefined);
const walk = (node, visit) => { visit(node); ts.forEachChild(node, (child) => walk(child, visit)); };

// ---- spec suites (auto-discovered so a new vectors file cannot be silently left out of the denominator)
const suites = readdirSync(join(root, VECTOR_DIR)).filter((f) => f.endsWith('.md')).sort((a, b) => {
  const order = Object.keys(SUITE_NAMES);
  return (order.indexOf(a) + 1 || 99) - (order.indexOf(b) + 1 || 99) || a.localeCompare(b);
}).map((f) => {
  const file = `${VECTOR_DIR}/${f}`;
  const ids = [...new Set([...read(file).matchAll(HEADING)].map((m) => String(m[1])))];
  return { name: SUITE_NAMES[f] ?? basename(f, '.md'), file, ids, client: ids.length > 0 && ids.every((id) => id.startsWith('CLIENT-UX-VEC-')) };
});
const specIds = new Set(suites.flatMap((s) => s.ids));

// ---- engine registry entries: object literals { id, run } in the VECTORS initializer, passed to VECTORS.push(...),
// or in an array literal spread into VECTORS.push(...name) (the registry appends blocks as `VECTORS.push(...extra)`).
const engine = new Map(); // id -> title
{
  const registry = parse('packages/engine/test/vectors/registry.ts');
  const entryArrays = []; // array literals whose elements are registry entries
  const entryObjects = [];
  const spreadNames = new Set();
  const arraysByName = new Map(); // variable name -> [array literal initializers]
  walk(registry, (node) => {
    if (ts.isVariableDeclaration(node) && node.initializer && ts.isArrayLiteralExpression(node.initializer)) {
      const name = node.name.getText();
      if (name === 'VECTORS') entryArrays.push(node.initializer);
      else arraysByName.set(name, [...(arraysByName.get(name) ?? []), node.initializer]);
    }
    if (ts.isCallExpression(node) && ts.isPropertyAccessExpression(node.expression) && node.expression.name.text === 'push'
      && node.expression.expression.getText() === 'VECTORS') {
      for (const arg of node.arguments) {
        if (ts.isSpreadElement(arg) && ts.isIdentifier(arg.expression)) spreadNames.add(arg.expression.text);
        else if (ts.isSpreadElement(arg) && ts.isArrayLiteralExpression(arg.expression)) entryArrays.push(arg.expression);
        else if (ts.isObjectLiteralExpression(arg)) entryObjects.push(arg);
      }
    }
  });
  for (const name of spreadNames) entryArrays.push(...(arraysByName.get(name) ?? []));
  for (const el of [...entryArrays.flatMap((a) => a.elements), ...entryObjects]) {
    if (!ts.isObjectLiteralExpression(el)) continue;
    const props = new Map(el.properties.flatMap((p) => (p.name ? [[p.name.getText(), p]] : [])));
    const id = props.get('id');
    if (!id || !props.has('run') || !ts.isPropertyAssignment(id) || literal(id.initializer) === undefined) continue;
    const title = props.get('title');
    engine.set(literal(id.initializer), title && ts.isPropertyAssignment(title) ? literal(title.initializer) ?? '' : '');
  }
}

// ---- Playwright projects run by CI, and the spec files each runs
function playwrightProjects() {
  const projects = [];
  walk(parse('playwright.config.ts'), (node) => {
    if (!ts.isPropertyAssignment(node) || node.name.getText() !== 'projects' || !ts.isArrayLiteralExpression(node.initializer)) return;
    for (const el of node.initializer.elements) {
      if (!ts.isObjectLiteralExpression(el)) continue;
      const get = (k) => {
        const prop = el.properties.find((p) => ts.isPropertyAssignment(p) && p.name.getText() === k);
        return prop && ts.isPropertyAssignment(prop) ? prop.initializer : undefined;
      };
      const regex = (k) => {
        const n = get(k);
        if (!n) return undefined;
        if (n.kind !== ts.SyntaxKind.RegularExpressionLiteral) throw new Error(`playwright.config.ts: ${k} must be a regex literal for vector-coverage`);
        const src = n.getText();
        return new RegExp(src.slice(1, src.lastIndexOf('/')), src.slice(src.lastIndexOf('/') + 1));
      };
      projects.push({ name: literal(get('name')), testMatch: regex('testMatch'), testIgnore: regex('testIgnore') });
    }
  });
  return projects;
}
const projects = playwrightProjects();
const ciYml = read('ci-disabled/ci.yml');
const ciProjects = new Set();
for (const line of ciYml.split('\n').filter((l) => /test:e2e|playwright test/.test(l) && !/playwright install/.test(l) && !/^\s*#/.test(l))) {
  const named = [...line.matchAll(/--project[= ](\S+)/g)].map((m) => m[1]);
  for (const p of named.length ? named : projects.map((x) => x.name)) ciProjects.add(p);
}
const specFiles = readdirSync(join(root, 'e2e')).filter((f) => /\.(spec|test)\.[cm]?[jt]sx?$/.test(f)).map((f) => `e2e/${f}`);
const filesFor = (p) => specFiles.filter((f) => (p.testMatch ? p.testMatch.test(f) : true) && !(p.testIgnore && p.testIgnore.test(f)));
const ciFiles = new Set(projects.filter((p) => ciProjects.has(p.name)).flatMap(filesFor));

// ---- client IDs from Playwright test / describe titles
const SKIPPED = new Set(['skip', 'fixme']);
/** Returns the [test|describe] title of a Playwright call, or undefined (also for skip/fixme variants). */
function playwrightTitle(call) {
  const chain = [];
  let e = call.expression;
  while (ts.isPropertyAccessExpression(e)) { chain.unshift(e.name.text); e = e.expression; }
  if (!ts.isIdentifier(e) || e.text !== 'test') return undefined;
  if (chain.some((c) => SKIPPED.has(c))) return undefined;
  const isTest = chain.length === 0 || (chain.length === 1 && chain[0] === 'only');
  const isDescribe = chain[0] === 'describe' && chain.slice(1).every((c) => ['serial', 'parallel', 'only'].includes(c));
  if (!isTest && !isDescribe) return undefined;
  const title = literal(call.arguments[0]);
  return title === undefined ? undefined : { kind: isTest ? 'test' : 'describe', title };
}
const clientHits = new Map(); // id -> [{file, title}]
const nonCi = new Map(); // id -> [file] (claimed only in files CI does not run)
for (const file of specFiles) {
  walk(parse(file), (node) => {
    if (!ts.isCallExpression(node)) return;
    const t = playwrightTitle(node);
    if (!t) return;
    // A describe title only counts when it wraps at least one runnable test.
    if (t.kind === 'describe') {
      let hasTest = false;
      walk(node.arguments[node.arguments.length - 1], (inner) => { if (ts.isCallExpression(inner) && playwrightTitle(inner)?.kind === 'test') hasTest = true; });
      if (!hasTest) return;
    }
    for (const id of t.title.match(CLIENT_ID) ?? []) {
      const into = ciFiles.has(file) ? clientHits : nonCi;
      if (!into.has(id)) into.set(id, []);
      into.get(id).push(ciFiles.has(file) ? { file, title: t.title } : file);
    }
  });
}

// ---- report
const covered = (suite, id) => (suite.client ? clientHits.has(id) : engine.has(id));
const rows = suites.map((s) => ({ ...s, hit: s.ids.filter((id) => covered(s, id)), missing: s.ids.filter((id) => !covered(s, id)) }));
const total = rows.reduce((n, r) => n + r.ids.length, 0);
const coveredTotal = rows.reduce((n, r) => n + r.hit.length, 0);
const pct = (a, b) => (b ? Math.round((100 * a) / b) : 0);
const phantoms = [...[...engine.keys()].filter((id) => !specIds.has(id)).map((id) => `registry: ${id}`),
  ...[...clientHits.keys(), ...nonCi.keys()].filter((id) => !specIds.has(id)).map((id) => `e2e title: ${id}`)];

let md = `# Vector coverage\n\nGenerated by \`node scripts/vector-coverage.mjs\` (CI runs it with \`--check\`: per-suite floors in \`${FLOORS}\`, no phantom IDs, this file up to date).\n\n`;
md += `“Covered” means: **engine** vectors have an entry \`{ id, title, run }\` in the \`VECTORS\` array of \`packages/engine/test/vectors/registry.ts\` (executed by \`vector-harness.test.ts\`); **client** vectors have their exact ID in the title of a Playwright \`test(...)\`/\`test.describe(...)\` in a spec file run by a CI Playwright project (CI projects: ${[...ciProjects].map((p) => `\`${p}\``).join(', ') || 'none'}; files: ${[...ciFiles].map((f) => `\`${f}\``).join(', ') || 'none'}). IDs in comments do not count.\n\n`;
md += `| Suite | Vectors | Covered | % |\n|---|---:|---:|---:|\n`;
for (const r of rows) md += `| ${r.name} | ${r.ids.length} | ${r.hit.length} | ${pct(r.hit.length, r.ids.length)}% |\n`;
md += `| **total** | **${total}** | **${coveredTotal}** | **${pct(coveredTotal, total)}%** |\n\n`;
for (const r of rows) {
  md += `## ${r.name}\n\n`;
  md += `Covered: ${r.hit.length ? r.hit.join(', ') : '—'}\n\n`;
  md += `Missing (${r.missing.length}): ${r.missing.length ? r.missing.join(', ') : '—'}\n\n`;
  if (r.client) {
    const notRun = r.missing.filter((id) => nonCi.has(id));
    if (notRun.length) md += `Claimed only in Playwright projects CI does not run (not counted): ${notRun.map((id) => `${id} (${[...new Set(nonCi.get(id))].join(', ')})`).join(', ')}\n\n`;
  }
}
if (phantoms.length) md += `## Phantom IDs (claimed but not defined in ${VECTOR_DIR})\n\n${phantoms.join(', ')}\n\n`;

console.log(`vector coverage: ${coveredTotal}/${total} (${pct(coveredTotal, total)}%)  [CI Playwright projects: ${[...ciProjects].join(', ') || 'none'}]`);
for (const r of rows) console.log(`  ${r.name}: ${r.hit.length}/${r.ids.length}`);

if (!check) {
  writeFileSync(join(root, OUT), md);
  console.log(`wrote ${OUT}`);
} else {
  const problems = [];
  const floors = existsSync(join(root, FLOORS)) ? JSON.parse(read(FLOORS)) : null;
  if (!floors) problems.push(`${FLOORS} missing`);
  else {
    for (const r of rows) {
      const floor = floors[r.name];
      if (typeof floor !== 'number') problems.push(`no floor for suite "${r.name}" in ${FLOORS}`);
      else if (r.hit.length < floor) problems.push(`${r.name}: ${r.hit.length} covered < floor ${floor}`);
      else if (r.hit.length > floor) console.log(`  note: ${r.name} is above its floor (${r.hit.length} > ${floor}); raise it in ${FLOORS}`);
    }
    for (const name of Object.keys(floors)) if (!rows.some((r) => r.name === name)) problems.push(`floor for unknown suite "${name}"`);
  }
  for (const p of phantoms) problems.push(`phantom vector ID (${p})`);
  if (!existsSync(join(root, OUT)) || read(OUT) !== md) problems.push(`${OUT} is stale; run \`npm run vectors:coverage\` and commit it`);
  if (problems.length) {
    for (const p of problems) console.error(`FAIL  ${p}`);
    process.exit(1);
  }
  console.log('vector coverage check: PASS');
}
