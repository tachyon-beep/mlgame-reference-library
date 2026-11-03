import { readdirSync, readFileSync } from 'node:fs';
import ts from 'typescript';
import { describe, expect, it } from 'vitest';
import { VECTORS } from './vectors/registry.ts';
import { attempt, committed, openRoute } from '@rc1/testkit';
import { expectRejected } from '@rc1/testkit/vitest';

/**
 * Assertion floors (CODE-REVIEW-2 N5). A vector used to pass on "did not throw"; now it must also
 *  1. make >= RUNTIME_FLOOR runtime assertions while it runs (vitest assertionCalls around `run()`; counts expect calls
 *     in expectRejected and shared helpers such as the worked-example players), and
 *  2. contain >= 1 own assertion lexically in registry.ts (its `run` body, or the registry-local helper it names),
 *     unless DELEGATES lists it with the external helper that asserts on its behalf (floor 1 still applies at runtime).
 * Exemption entries are checked for staleness. The floor is deliberately 1: 28 vectors make exactly one assertion today;
 * raising it means strengthening the 28 single-assertion vectors one by one (tracked in systems/AUDIT-FIX-LOG.md, Round 5).
 */
const RUNTIME_FLOOR = 1;
const DELEGATES: Record<string, string> = {
  'V-CORE-055': 'plays worked-examples.ts sealBeforeThreshold() + example3() (Worked Example 3), which assert every step',
  'V-CORE-056': 'plays worked-examples.ts example1() (Worked Example 1), which asserts every step',
  'V-CORE-057': 'plays worked-examples.ts example2() (Worked Example 2), which asserts every step',
  'AFT-VEC-040': 'plays worked-examples.ts example2Conformance() (event order, alternative caps, end check)',
};

/** Own (lexical) expect/expectRejected calls per registry entry, from the registry AST. */
function ownAssertions(): Map<string, number> {
  const file = new URL('./vectors/registry.ts', import.meta.url);
  const src = ts.createSourceFile('registry.ts', readFileSync(file, 'utf8'), ts.ScriptTarget.Latest, true);
  const helpers = new Map<string, ts.Node>();
  const counts = new Map<string, number>();
  const count = (node: ts.Node): number => {
    let n = 0;
    const visit = (x: ts.Node) => {
      if (ts.isCallExpression(x)) {
        const name = ts.isIdentifier(x.expression) ? x.expression.text : ts.isPropertyAccessExpression(x.expression) && ts.isIdentifier(x.expression.expression) ? x.expression.expression.text : '';
        if (name === 'expect' || name === 'expectRejected') n++;
      }
      ts.forEachChild(x, visit);
    };
    visit(node);
    return n;
  };
  const walk = (node: ts.Node) => {
    if (ts.isFunctionDeclaration(node) && node.name) helpers.set(node.name.text, node);
    ts.forEachChild(node, walk);
  };
  walk(src);
  const entries = (node: ts.Node) => {
    if (ts.isObjectLiteralExpression(node)) {
      const prop = (k: string) => node.properties.find((p) => p.name && ts.isIdentifier(p.name) && p.name.text === k);
      const id = prop('id'); const run = prop('run');
      if (id && run && ts.isPropertyAssignment(id) && ts.isStringLiteralLike(id.initializer)) {
        const body = ts.isPropertyAssignment(run) && ts.isIdentifier(run.initializer) ? helpers.get(run.initializer.text) : run;
        counts.set(id.initializer.text, body ? count(body) : 0);
      }
    }
    ts.forEachChild(node, entries);
  };
  entries(src);
  return counts;
}

describe('executable specification vectors', () => {
  it('registry is non-empty and IDs are unique', () => {
    expect(VECTORS.length).toBeGreaterThan(0);
    expect(new Set(VECTORS.map((v) => v.id)).size).toBe(VECTORS.length);
  });
  it('every vector ID is a conforming spec ID defined in systems/testing/vectors', () => {
    const FORMAT = /^(V-CORE-\d{3}|AFT-VEC-\d{3}|SCORE-VEC-\d{3}|SETUP-VEC-\d{3}|CRE-V\d{2}|HOLD-V\d{2}|INTEL-V\d{2})$/;
    const dir = new URL('../../../systems/testing/vectors/', import.meta.url);
    const spec = readdirSync(dir).filter((f) => f.endsWith('.md')).map((f) => readFileSync(new URL(f, dir), 'utf8')).join('\n');
    const defined = new Set(spec.match(/\b(?:V-CORE|AFT-VEC|SCORE-VEC|SETUP-VEC|CRE-V|HOLD-V|INTEL-V)-?\d+\b/g) ?? []);
    expect(VECTORS.map((v) => v.id).filter((id) => !FORMAT.test(id))).toEqual([]);
    expect(VECTORS.map((v) => v.id).filter((id) => !defined.has(id))).toEqual([]);
  });
  for (const vector of VECTORS) {
    it(`${vector.id} — ${vector.title}`, () => {
      const before = expect.getState().assertionCalls;
      vector.run();
      const made = expect.getState().assertionCalls - before;
      expect(made, `${vector.id} made no assertion while running (floor ${RUNTIME_FLOOR})`).toBeGreaterThanOrEqual(RUNTIME_FLOOR);
    });
  }
  it('every vector has an own assertion in registry.ts, or a DELEGATES entry naming the helper that asserts', () => {
    const own = ownAssertions();
    expect([...own.keys()].sort()).toEqual(VECTORS.map((v) => v.id).sort());
    const hollow = VECTORS.filter((v) => (own.get(v.id) ?? 0) === 0 && !DELEGATES[v.id]).map((v) => v.id);
    expect(hollow, 'vectors with zero own assertions').toEqual([]);
    for (const [id, reason] of Object.entries(DELEGATES)) {
      expect(own.has(id), `${id} delegated but not registered`).toBe(true);
      expect(own.get(id), `${id} now has own assertions — drop its DELEGATES entry`).toBe(0);
      expect(reason.length).toBeGreaterThan(20);
    }
  });
});

describe('vector harness helpers', () => {
  it('openRoute honours a World seal on the current stage', () => {
    const s = committed();
    const before = openRoute(s).route;
    const sit = s.situations.find((x) => x.id === s.night!.targetSituationId)!;
    sit.seals = [{ stage: s.night!.stage, route: before }];
    const after = openRoute(s).route;
    expect(after).not.toBe(before);
    expectRejected(attempt(s, { type: 'NightAction', action: { kind: 'Challenge', route: before, leaderId: s.night!.party[0]! } }, 'troupe'), 'ILLEGAL_COMMAND', 'Route is sealed');
  });
});
