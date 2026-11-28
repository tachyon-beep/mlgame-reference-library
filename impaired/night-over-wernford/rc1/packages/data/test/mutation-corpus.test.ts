/**
 * Shared mutation corpus for BOTH data gates (CODE-REVIEW-2 N2/N3; grew out of review2/repros/data-validator-mutation.ts).
 *
 * Each case breaks one invariant in a temp copy of systems/data and runs the TypeScript gate (`validateData`) and the
 * python validator (`systems/data/tools/validate.py`, pointed at the copy through RC1_DATA_DIR). The suite fails when:
 *   - a mutation passes BOTH validators (a blind spot), or
 *   - the catcher set differs from the case's declared `caught` (the parity contract: a check silently dropped or
 *     ported shows up here and the declaration must be updated deliberately), or
 *   - python exits with a traceback instead of reporting a named FAIL line.
 * If python3 + jsonschema are unavailable the python half is skipped with a message and only TS expectations are asserted.
 * Canonical data is never modified.
 */
import { spawn, spawnSync } from 'node:child_process';
import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { cpus, tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { validateData } from '../src/validate.ts';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const canonical = join(root, 'systems/data');
const PY = join(canonical, 'tools/validate.py');

type Doc = Record<string, any>;
type Docs = { cards: Doc; sits: Doc };
type Catcher = 'both' | 'ts' | 'py';
interface Case { name: string; caught: Catcher; mutate: (c: Doc[], s: Doc[], d: Docs) => void }

const first = <T,>(arr: T[], pred: (x: T) => boolean): T => { const v = arr.find(pred); if (!v) throw new Error('fixture not found'); return v; };
const prim = (c: Doc[], type: string, pred: (p: Doc) => boolean = () => true): Doc => {
  for (const card of c) for (const p of card.behaviour.primitives) if (p.type === type && pred(p)) return p;
  throw new Error(`no ${type} primitive`);
};

/**
 * `caught` records which gate(s) catch the mutation today. 'ts'/'py' entries are the accepted parity gaps, each
 * justified inline:
 *  - 'py' source.lines: manual.md source-line traceability (and the catalogue / manual-pair checks) live only in the
 *    python validator, which reads the manuals; the TS gate is the runtime data contract and does not read manuals.
 */
const CASES: Case[] = [
  // ---- card fields
  { name: 'card: unknown extra key', caught: 'both', mutate: (c) => { c[0]!.bogus = 1; } },
  { name: 'card: name removed', caught: 'both', mutate: (c) => { delete c[0]!.name; } },
  { name: 'card: rulesName != name (alias drift)', caught: 'both', mutate: (c) => { c[0]!.rulesName = `${c[0]!.name} (drifted)`; } },
  { name: 'card: troupe deck card moved to world deck', caught: 'both', mutate: (c) => { first(c, (x) => x.family === 'tool').deck = 'world'; } },
  { name: 'card: countsToward relabelled (troupe->world)', caught: 'both', mutate: (c) => { first(c, (x) => x.family === 'tool').countsToward = 'worldDeckCopy'; } },
  { name: 'card: reference specialist given 3 copies', caught: 'both', mutate: (c) => { first(c, (x) => x.family === 'specialist').copies = 3; } },
  { name: 'card: holding controller contradicted by side', caught: 'both', mutate: (c) => { first(c, (x) => x.family === 'holding' && x.side === 'troupe').controller = 'world'; } },
  { name: 'card: empty behaviour.primitives', caught: 'both', mutate: (c) => { first(c, (x) => x.family === 'tool').behaviour.primitives = []; } },
  { name: 'card: unknown primitive type', caught: 'both', mutate: (c) => { first(c, (x) => x.family === 'tool').behaviour.primitives.push({ type: 'totally-unknown-primitive', foo: 1 }); } },
  { name: 'card: crew effort = 0', caught: 'both', mutate: (c) => { first(c, (x) => x.family === 'crew').effort = 0; } },
  { name: 'card: specialist payment removed', caught: 'both', mutate: (c) => { delete first(c, (x) => x.family === 'specialist').payment; } },
  { name: 'card: attachedPermanent host replaced by nonsense', caught: 'both', mutate: (c) => { first(c, (x) => x.family === 'attachedPermanent').host = 'does-not-exist'; } },
  { name: 'card: tokenCopy flag removed', caught: 'both', mutate: (c) => { first(c, (x) => x.tokenCopy === true).tokenCopy = false; } },
  { name: 'card: faction swapped while factionId kept', caught: 'both', mutate: (c) => { first(c, (x) => x.factionId === 'river').faction = 'The Commission'; } },
  { name: 'card: tool contribution differs from toolProfile', caught: 'both', mutate: (c) => { first(c, (x) => x.family === 'tool').contribution = [{ capability: 'force', level: 3 }]; } },
  // ---- effect-primitive payloads (DAT-N1)
  { name: 'primitive: adjustSupplies amount "lots"', caught: 'both', mutate: (c) => { prim(c, 'adjustSupplies').amount = 'lots'; } },
  { name: 'primitive: adjustSupplies amount numeric string', caught: 'both', mutate: (c) => { prim(c, 'adjustSupplies').amount = '2'; } },
  { name: 'primitive: toolProfile contribution emptied', caught: 'both', mutate: (c) => { prim(c, 'toolProfile').contribution = []; } },
  { name: 'primitive: unknown payload key', caught: 'both', mutate: (c) => { prim(c, 'drawCards').cuont = 3; } },
  { name: 'primitive: modifyRequirement addAndReduce without reduce', caught: 'both', mutate: (c) => { delete prim(c, 'modifyRequirement', (p) => p.operation === 'addAndReduce').reduce; } },
  { name: 'primitive: contribute clause capability misspelt', caught: 'both', mutate: (c) => { prim(c, 'contribute', (p) => p.options).options[0].capability = 'lockpick'; } },
  { name: 'primitive: forcedChoice option op unknown', caught: 'both', mutate: (c) => { prim(c, 'forcedChoice').options[0].op = 'teleport'; } },
  { name: 'primitive: anchor clauses differ from card anchor', caught: 'both', mutate: (c) => { prim(c, 'anchor').clauses = [{ capability: 'force', level: 3 }]; } },
  // ---- meta
  { name: 'meta: counts.countableCards = 164', caught: 'both', mutate: (_c, _s, d) => { d.cards.meta.counts.countableCards = 164; } },
  { name: 'meta: counts.decks.troupe.toolCopies = 11', caught: 'both', mutate: (_c, _s, d) => { d.cards.meta.counts.decks.troupe.toolCopies = 11; } },
  { name: 'meta: counts.byFamily.tool deleted', caught: 'both', mutate: (_c, _s, d) => { delete d.cards.meta.counts.byFamily.tool; } },
  { name: 'meta: counts.byFamily gains a phantom family', caught: 'both', mutate: (_c, _s, d) => { d.cards.meta.counts.byFamily.ghost = 0; } },
  { name: 'meta: powerTokenDefinitions[0].arrivalSources = []', caught: 'both', mutate: (_c, _s, d) => { d.cards.meta.powerTokenDefinitions[0].arrivalSources = []; } },
  { name: 'meta: powerTokenDefinitions[0].arrivalSources dangling name', caught: 'both', mutate: (_c, _s, d) => { d.cards.meta.powerTokenDefinitions[0].arrivalSources = ['No Such Situation']; } },
  // ---- rewards
  { name: 'reward: holdingId dangling', caught: 'both', mutate: (_c, s) => { first(s, (x) => x.reward).reward.holdingId = 'does-not-exist'; } },
  { name: 'reward: holdingName mismatched (id valid)', caught: 'both', mutate: (_c, s) => { first(s, (x) => x.reward).reward.holdingName = 'Wrong Name'; } },
  { name: 'reward: securedReward convenience id disagrees', caught: 'both', mutate: (_c, s) => { first(s, (x) => x.securedReward).securedReward.holdingId = 'other'; } },
  { name: 'reward: outcome/winner contradiction', caught: 'both', mutate: (_c, s) => { first(s, (x) => x.reward?.outcome === 'secured').reward.winner = 'world'; } },
  // ---- Situations
  { name: 'situation: quiet added to a second Situation', caught: 'both', mutate: (_c, s) => { first(s, (x) => !x.quiet).quiet = true; } },
  { name: 'situation: keywords += Arcane on non-Arcane Situation', caught: 'both', mutate: (_c, s) => { first(s, (x) => !x.keywords.includes('Arcane')).keywords.push('Arcane'); } },
  { name: 'situation: district.factionId swapped to another faction', caught: 'both', mutate: (_c, s) => { first(s, (x) => x.district.factionId === 'river').district.factionId = 'commission'; } },
  { name: 'situation: securedAward = 5 (out of printed range)', caught: 'both', mutate: (_c, s) => { s[0]!.securedAward = 5; } },
  { name: 'situation: worldAward = -1', caught: 'both', mutate: (_c, s) => { s[0]!.worldAward = -1; } },
  { name: 'situation: source.lines moved to line 1', caught: 'py', mutate: (_c, s) => { s[0]!.source.lines = [1, 2]; } },
  { name: 'situation: hardRoutes key removed', caught: 'both', mutate: (_c, s) => { delete s[0]!.hardRoutes.approach; } },
  { name: 'situation: holdEffects position invalid', caught: 'both', mutate: (_c, s) => { first(s, (x) => x.holdEffects.length > 0).holdEffects[0].position = 'VII'; } },
  // ---- escalation
  { name: 'escalation: position beyond finalPosition', caught: 'both', mutate: (_c, s) => { first(s, (x) => x.escalation.length > 0 && x.finalPosition === 'IV').escalation[0].position = 'V'; } },
  { name: 'escalation: grog factionId unknown id', caught: 'both', mutate: (_c, s) => { first(s, (x) => x.escalation.some((y: Doc) => y.type === 'grog')).escalation.find((y: Doc) => y.type === 'grog').factionId = 'nowhere'; } },
  { name: 'escalation: grog factionId swapped to another valid faction', caught: 'both', mutate: (_c, s) => { const e = first(s, (x) => x.escalation.some((y: Doc) => y.type === 'grog' && y.factionId !== 'river')).escalation.find((y: Doc) => y.type === 'grog' && y.factionId !== 'river'); e.factionId = 'river'; } },
  { name: 'escalation: atFinalPosition on a non-final entry', caught: 'both', mutate: (_c, s) => { const sit = first(s, (x) => x.escalation.some((e: Doc) => e.position !== x.finalPosition)); sit.escalation.find((e: Doc) => e.position !== sit.finalPosition).atFinalPosition = true; } },
  { name: 'escalation: duplicate muster row on one Situation', caught: 'both', mutate: (_c, s) => { const sit = first(s, (x) => x.escalation.some((e: Doc) => e.type === 'musterPoint')); sit.escalation.push({ ...sit.escalation.find((e: Doc) => e.type === 'musterPoint') }); } },
  // ---- panels
  { name: 'panel: route hard flag flipped', caught: 'both', mutate: (_c, s) => { const p = s[0]!.positions[0].routes.approach; p.A.hard = !p.A.hard; } },
  { name: 'panel: capability level 4', caught: 'both', mutate: (_c, s) => { s[0]!.positions[0].routes.approach.A.capabilities[0].level = 4; } },
  { name: 'panel: final flag removed', caught: 'both', mutate: (_c, s) => { s[0]!.positions[s[0]!.positions.length - 1].final = false; } },
  { name: 'panel: positions row deleted (shaped gap)', caught: 'both', mutate: (_c, s) => { s[0]!.positions.pop(); } },
  { name: 'panel: routes object removed (shaped gap)', caught: 'both', mutate: (_c, s) => { delete s[0]!.positions[0].routes; } },
];

// RC1_SKIP_PYTHON=1 simulates a machine without python (used to test the skip path).
const pythonOk = !process.env.RC1_SKIP_PYTHON && spawnSync('python3', ['-c', 'import jsonschema'], { encoding: 'utf8' }).status === 0;

interface Outcome { ts: string[]; py: string[]; pyStatus: number | null; pyStderr: string }
const outcomes = new Map<string, Outcome>();
let tmp = '';

function runPython(dataDir: string): Promise<{ status: number | null; stdout: string; stderr: string }> {
  return new Promise((resolveRun) => {
    const child = spawn('python3', [PY], { env: { ...process.env, RC1_DATA_DIR: dataDir } });
    let stdout = ''; let stderr = '';
    child.stdout.on('data', (b) => { stdout += b; });
    child.stderr.on('data', (b) => { stderr += b; });
    child.on('close', (status) => resolveRun({ status, stdout, stderr }));
  });
}

describe('data mutation corpus — TS validateData and python validate.py', () => {
  beforeAll(async () => {
    if (!pythonOk) console.warn('[mutation-corpus] python3 with jsonschema not available: python half SKIPPED (pip install -r systems/data/tools/requirements.txt)');
    tmp = mkdtempSync(join(tmpdir(), 'rc1-mutation-corpus-'));
    const pristine = (): Docs => ({ cards: JSON.parse(readFileSync(join(canonical, 'cards.json'), 'utf8')), sits: JSON.parse(readFileSync(join(canonical, 'situations.json'), 'utf8')) });
    const dirs: [string, string][] = [];
    for (const [i, c] of [{ name: 'baseline', caught: 'both' as Catcher, mutate: () => {} }, ...CASES].entries()) {
      const dir = join(tmp, String(i));
      cpSync(join(canonical, 'schema'), join(dir, 'schema'), { recursive: true });
      const d = pristine();
      c.mutate(d.cards.cards, d.sits.situations, d);
      writeFileSync(join(dir, 'cards.json'), JSON.stringify(d.cards));
      writeFileSync(join(dir, 'situations.json'), JSON.stringify(d.sits));
      let ts: string[];
      try { ts = validateData({ dataDir: dir, schemaDir: join(dir, 'schema') }).checks.filter((x) => !x.ok).map((x) => x.name); }
      catch (e) { ts = [`TS THREW ${(e as Error).message}`]; }
      outcomes.set(c.name, { ts, py: [], pyStatus: null, pyStderr: '' });
      dirs.push([c.name, dir]);
    }
    if (!pythonOk) return;
    const queue = [...dirs];
    const worker = async () => {
      for (let next = queue.shift(); next; next = queue.shift()) {
        const [name, dir] = next;
        const r = await runPython(dir);
        const o = outcomes.get(name)!;
        o.py = (r.stdout.match(/^FAIL {2}.*$/gm) ?? []).map((l) => l.slice(6).split('  [')[0]!);
        o.pyStatus = r.status; o.pyStderr = r.stderr;
      }
    };
    await Promise.all(Array.from({ length: Math.max(2, Math.min(8, cpus().length)) }, worker));
  }, 180_000);
  afterAll(() => { if (tmp) rmSync(tmp, { recursive: true, force: true }); });

  it('baseline (unmutated copy) passes both validators', () => {
    const o = outcomes.get('baseline')!;
    expect(o.ts).toEqual([]);
    if (pythonOk) { expect(o.py).toEqual([]); expect(o.pyStatus).toBe(0); }
  });

  it.each(CASES.map((c) => [c.name, c.caught] as const))('%s (caught by %s)', (name, caught) => {
    const o = outcomes.get(name)!;
    const detail = `TS: ${o.ts.join(' / ') || '-'} | PY: ${o.py.join(' / ') || '-'}`;
    expect(o.ts.length > 0, `TS gate ${caught === 'py' ? 'now catches (update the declaration to both)' : 'missed'} — ${detail}`).toBe(caught !== 'py');
    if (!pythonOk) return;
    expect(o.pyStderr, 'python must report a FAIL line, not crash').not.toMatch(/Traceback/);
    expect(o.pyStatus === 0, `python exit ${o.pyStatus}`).toBe(o.py.length === 0);
    expect(o.py.length > 0, `python gate ${caught === 'ts' ? 'now catches (update the declaration to both)' : 'missed'} — ${detail}`).toBe(caught !== 'ts');
  });

  it('no mutation passes both gates', () => {
    // Without python, cases only python catches cannot be judged here (their python half is skipped).
    const judged = pythonOk ? CASES : CASES.filter((c) => c.caught !== 'py');
    const blind = judged.filter((c) => { const o = outcomes.get(c.name)!; return o.ts.length === 0 && (!pythonOk || o.py.length === 0); }).map((c) => c.name);
    expect(blind).toEqual([]);
  });
});
