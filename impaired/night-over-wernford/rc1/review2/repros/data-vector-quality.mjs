// Independent audit of vector/test quality at HEAD.
//   node review2/repros/data-vector-quality.mjs
// No workspace writes; read-only analysis of the registry + e2e specs.
import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import ts from 'typescript';

const root = new URL('../..', import.meta.url).pathname;
const read = (p) => readFileSync(join(root, p), 'utf8');
const parse = (p) => ts.createSourceFile(p, read(p), ts.ScriptTarget.Latest, true, ts.ScriptKind.TS);
const walk = (node, visit) => { visit(node); ts.forEachChild(node, (c) => walk(c, visit)); };

// ---------- 1. spec headings (the denominator)
const VECTOR_DIR = 'systems/testing/vectors';
const suites = readdirSync(join(root, VECTOR_DIR)).filter((f) => f.endsWith('.md')).sort();
const specIds = new Set(); const dupes = [];
for (const f of suites) {
  const ids = [...read(`${VECTOR_DIR}/${f}`).matchAll(/^### ((?:[A-Z]+-)+[A-Z]*\d+)/gm)].map((m) => m[1]);
  for (const id of ids) { if (specIds.has(id)) dupes.push(id); specIds.add(id); }
  console.log(`spec ${f}: ${ids.length} headings`);
}
console.log(`spec total: ${specIds.size} ids, duplicate headings: ${dupes.length ? dupes.join(',') : 'none'}`);

// ---------- 2. registry AST (every object literal with id + run in the registry file)
const registry = parse('packages/engine/test/vectors/registry.ts');
const entries = [];
walk(registry, (node) => {
  if (!ts.isObjectLiteralExpression(node)) return;
  const props = new Map(node.properties.flatMap((p) => (p.name ? [[p.name.getText(), p]] : [])));
  const idProp = props.get('id');
  const run = props.get('run');
  if (!idProp || !run || !ts.isPropertyAssignment(idProp)) return;
  const body = ts.isPropertyAssignment(run) ? run.initializer : ts.isMethodDeclaration(run) ? run : undefined;
  if (!body) return;
  const id = idProp.initializer.getText().replace(/^['"`]|['"`]$/g, '');
  entries.push({ id, body, el: node });
});
console.log(`registry entries parsed: ${entries.length}`);

// count assertions inside one expression, with conditionality tracking
const countCalls = (node, fnName, conditional) => {
  let n = 0;
  const visit = (n2, cond) => {
    if (ts.isCallExpression(n2)) {
      let e = n2.expression;
      if (ts.isPropertyAccessExpression(e) && e.name.text === fnName) n++;
      else if (ts.isIdentifier(e) && e.text === fnName) n++;
      n += countArgs(n2, fnName, cond);
    }
    ts.forEachChild(n2, (c) => visit(c, cond || ts.isIfStatement(n2) || ts.isConditionalExpression(n2)));
  };
  const countArgs = (call, fn, cond) => {
    let m = 0;
    if (call.arguments.some((a) => ts.isArrowFunction(a) || ts.isFunctionExpression(a))) {
      for (const a of call.arguments) walk(a, (x) => { if (ts.isCallExpression(x)) {
        const ex = x.expression;
        if ((ts.isPropertyAccessExpression(ex) && ex.name.text === fn) || (ts.isIdentifier(ex) && ex.text === fn)) m++;
        if (ts.isArrowFunction(x) || ts.isFunctionExpression(x)) m += countCalls(x, fn, cond);
      } });
    }
    return m;
  };
  visit(node, conditional);
  return n;
};

const stats = entries.map((e) => {
  let expects = 0, rejected = 0, rejectedNoMessage = 0, conditional = 0, throws_ = 0, bareBad = 0;
  const visit = (n, cond) => {
    if (ts.isCallExpression(n)) {
      const ex = n.expression;
      const name = ts.isPropertyAccessExpression(ex) ? ex.name.text : ts.isIdentifier(ex) ? ex.text : '';
      if (name === 'expect' || name === 'expectRejected') {
        expects++;
        const isCond = cond || ts.isIfStatement(n.parent) || ts.isConditionalExpression(n.parent);
        if (isCond) conditional++;
        if (name === 'expectRejected') {
          rejected++;
          if (n.arguments.length < 3) rejectedNoMessage++;
        }
      }
      if (name === 'toBe' && n.arguments.length && n.arguments[0].getText() === 'false' && ts.isPropertyAccessExpression(ex)) {
        // expect(x).toBe(false) - bare-ish rejection style
        const target = ex.expression.getText();
        if (/\.ok$/.test(target)) bareBad++;
      }
    }
    ts.forEachChild(n, (c) => visit(c, cond || ts.isIfStatement(n) || ts.isConditionalExpression(n)));
  };
  visit(e.body, false);
  return { ...e, expects, rejected, rejectedNoMessage, conditional, bareBad };
});

const zero = stats.filter((s) => s.expects === 0);
const one = stats.filter((s) => s.expects === 1);
console.log(`vectors with 0 assertions: ${zero.length}${zero.length ? ' -> ' + zero.map((z) => z.id).join(',') : ''}`);
console.log(`vectors with exactly 1 assertion: ${one.length}${one.length ? ' -> ' + one.map((z) => z.id).join(',') : ''}`);
console.log(`vectors with conditional assertions: ${stats.filter((s) => s.conditional).length} -> ${stats.filter((s) => s.conditional).map((s) => `${s.id}(${s.conditional})`).join(',')}`);
console.log(`total expect calls in registry: ${stats.reduce((n, s) => n + s.expects, 0)}; expectRejected: ${stats.reduce((n, s) => n + s.rejected, 0)}; expectRejected without message: ${stats.reduce((n, s) => n + s.rejectedNoMessage, 0)}; bare expect(ok).toBe(false): ${stats.reduce((n, s) => n + s.bareBad, 0)}`);

// direct state mutation heuristic: assignments/calls rooted at the vector's state variable
const mutationPatterns = [
  /\.players\.(troupe|world)\.(hand|deck|discard|preparedPlans|creatures|recordedPoints)\.(push|splice|shift|pop|unshift)\(/g,
  /\.situations\[[^\]]*\]\.\w+\s*=/g,
  /\.players\.(troupe|world)\.\w+\s*=/g,
  /\.covenant\.holdings\.(push|splice)\(/g,
  /\.reserve\.(push|splice)\(/g,
  /\.log\.events\.(push|splice)\(/g,
];
const direct = new Map();
for (const s of stats) {
  const src = s.body.getText();
  let n = 0;
  for (const p of mutationPatterns) n += (src.match(p) ?? []).length;
  if (n) direct.set(s.id, n);
}
console.log(`vectors with direct state mutation heuristics: ${direct.size} (${[...direct.values()].reduce((a, b) => a + b, 0)} hits) e.g. ${[...direct.entries()].slice(0, 8).map(([k, v]) => `${k}:${v}`).join(',')}`);

// early returns (fixture guards) inside run bodies
const earlyReturn = stats.filter((s) => /\breturn\b/.test(s.body.getText().replace(/return\s+expectRejected[^;]*;/g, '')));
console.log(`vectors containing a return statement: ${earlyReturn.length}${earlyReturn.length ? ' -> ' + earlyReturn.map((s) => s.id).join(',') : ''}`);

// skipped / todo / only anywhere
const testFiles = [];
const collectTestFiles = (dir) => {
  for (const e of readdirSync(join(root, dir), { withFileTypes: true })) {
    if (e.isDirectory()) { if (!['node_modules', 'dist', '.git'].includes(e.name)) collectTestFiles(`${dir}/${e.name}`); }
    else if (/\.(test|spec)\.[cm]?[jt]sx?$/.test(e.name)) testFiles.push(`${dir}/${e.name}`);
  }
};
for (const d of ['packages', 'apps', 'e2e']) collectTestFiles(d);
for (const f of testFiles) {
  const src = read(f);
  const kinds = [];
  for (const k of ['skip', 'todo', 'only', 'fixme', 'fails']) {
    const re = new RegExp(`\\.(${k})\\(`, 'g');
    const n = (src.match(re) ?? []).length;
    if (n) kinds.push(`${k === 'fails' ? 'test.fails' : k}:${n}`);
  }
  if (kinds.length) console.log(`markers ${f}: ${kinds.join(', ')}`);
}

// registry IDs vs spec IDs
const regIds = new Set(stats.map((s) => s.id));
const missing = [...specIds].filter((id) => !regIds.has(id));
const phantom = [...regIds].filter((id) => !specIds.has(id));
console.log(`engine spec ids: ${specIds.size}, registry: ${regIds.size}, unbound: ${missing.length} -> ${missing.join(',')}`);
console.log(`registry ids not in spec: ${phantom.length} -> ${phantom.join(',')}`);
const dupReg = stats.map((s) => s.id).filter((id, i, a) => a.indexOf(id) !== i);
console.log(`duplicate registry ids: ${dupReg.length}`);

// ---------- 3. e2e title binding
const e2eDir = join(root, 'e2e');
for (const file of readdirSync(e2eDir).filter((f) => /\.spec\.ts$/.test(f))) {
  const ast = ts.createSourceFile(file, readFileSync(join(e2eDir, file), 'utf8'), ts.ScriptTarget.Latest, true, ts.ScriptKind.TS);
  const titleIds = new Set(), allIds = new Set(), skippedIds = new Set();
  const idRe = /CLIENT-UX-VEC-\d+/g;
  const visit = (node) => {
    if (ts.isCallExpression(node)) {
      const chain = [];
      let e = node.expression;
      while (ts.isPropertyAccessExpression(e)) { chain.unshift(e.name.text); e = e.expression; }
      if (ts.isIdentifier(e) && e.text === 'test' && node.arguments.length) {
        const arg = node.arguments[0];
        if (ts.isStringLiteral(arg) || ts.isNoSubstitutionTemplateLiteral(arg)) {
          const ids = arg.text.match(idRe) ?? [];
          const skip = chain.some((c) => ['skip', 'fixme'].includes(c));
          for (const id of ids) (skip ? skippedIds : titleIds).add(id);
        }
      }
    }
    ts.forEachChild(node, visit);
  };
  visit(ast);
  const src = readFileSync(join(e2eDir, file), 'utf8');
  for (const m of src.matchAll(idRe)) allIds.add(m[0]);
  const commentOnly = [...allIds].filter((id) => !titleIds.has(id) && !skippedIds.has(id));
  console.log(`e2e ${file}: titles ${titleIds.size}, skipped-titles ${skippedIds.size}, any-mention ${allIds.size}, not-in-title ${commentOnly.length} -> ${commentOnly.join(',')}`);
}
