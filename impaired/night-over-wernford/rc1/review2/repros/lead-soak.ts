/**
 * Lead soak: play seeded legal walks through the engine and report health/termination stats.
 * Evidence for the "deterministic engine + invariant checker" claims and for bot/AI enhancement sizing.
 * Run: npx tsx review2/repros/lead-soak.ts [games] [maxCommands]
 */
import { walk } from '../../packages/testkit/src/index.ts';

const games = Number(process.argv[2] ?? 40);
const maxCommands = Number(process.argv[3] ?? 400);

const problems: string[] = [];
const ended: number[] = [];
const commands: number[] = [];
const phaseAtStop = new Map<string, number>();
const eventTotals = new Map<string, number>();
let stuck = 0;
const t0 = Date.now();

for (let i = 0; i < games; i++) {
  const w = walk({ seed: `soak-${i}`, botSeed: i * 7919 + 13, maxCommands });
  if (w.problems.length) problems.push(...w.problems.slice(0, 3));
  if (w.steps.length >= maxCommands) stuck++;
  if (w.ended) ended.push(i);
  commands.push(w.steps.length);
  const key = w.ended ? 'ended' : `${w.final.phase.kind}`;
  phaseAtStop.set(key, (phaseAtStop.get(key) ?? 0) + 1);
  for (const [k, v] of w.stats.events) eventTotals.set(k, (eventTotals.get(k) ?? 0) + v);
}

const ms = Date.now() - t0;
const avg = (xs: number[]) => (xs.reduce((a, b) => a + b, 0) / (xs.length || 1)).toFixed(1);
console.log(`games=${games} maxCommands=${maxCommands} in ${ms} ms (${(ms / games).toFixed(0)} ms/game)`);
console.log(`ended=${ended.length}/${games}  hit-max-commands=${stuck}  avg commands/game=${avg(commands)}`);
console.log('stop phase:', Object.fromEntries([...phaseAtStop].sort((a, b) => b[1] - a[1])));
console.log('invariant problems:', problems.length, problems.slice(0, 5));
const top = [...eventTotals].sort((a, b) => b[1] - a[1]).slice(0, 20);
console.log('top events:', Object.fromEntries(top));
