import type { CardDefinition } from '@rc1/data';
import type { AttemptState, Clause } from './types.ts';

/**
 * Printed-window checker for Night interventions and Replies (C2-10).
 *
 * Every Night Plan, World power and specialist prints its window as prose. Rather than a
 * per-card table, the phrases used across the card data are parsed into conditions and
 * checked against the attempt. The vocabulary is closed: `packages/engine/test/windows.test.ts`
 * exercises every card's window with one legal and one illegal case, so a new phrase that this
 * parser does not understand shows up there rather than silently passing.
 *
 * Only the first sentence of a window states the window; later sentences describe the effect.
 * `unknownWindowWording` reports any wording outside the vocabulary below, so new phrasing fails
 * the vocabulary test instead of silently leaving the window open.
 */

const CAP = '(lockwork|stealth|influence|force|lore|magic)';
const STAGE = '(approach|undertaking|securing)';
type Stage = 'approach' | 'undertaking' | 'securing';

/** Facts about the attempt that the window phrases can test. Computed by the caller. */
export interface WindowEnv {
  attempt: AttemptState;
  /** Requirements the window reads: the declared route for interventions; including any pending
   * World modifier for Replies (manual ch. 4 "One intervention, one Reply"). */
  requirements: Clause[];
  troupeSupplies: number;
  worldSupplies: number;
  remoteStrainedPower: boolean;
  otherSituationBelowFinal: boolean;
  /** A carried, unused tool or grog with a positive capability matching `requirements`. */
  carriedUnusedMatching: boolean;
  /** An eligible committed nonleader (effort, not Stunned) with a positive capability in `requirements`. */
  nonleaderCouldContribute: boolean;
  /** The surviving pending intervention adds a clause or raises a level. */
  pendingAddsOrRaises: boolean;
  /** A World intervention was made and has not been cancelled. */
  interventionSurvives: boolean;
}

/** The text(s) that state a card's Night window. Powers print the default window plus an
 * "only on …" clause at the start of their intervention text; both must hold. */
export function windowTexts(card: CardDefinition | undefined): string[] {
  if (!card) return [];
  const out: string[] = [];
  const w = card.window as unknown;
  if (typeof w === 'string') out.push(w);
  else if (w && typeof (w as any).text === 'string') out.push((w as any).text);
  if (card.family === 'worldPower' && typeof (card as any).intervention === 'string') {
    const first = firstSentence((card as any).intervention);
    if (/^(only )?on /.test(first)) out.push(first);
  }
  return out.map(firstSentence).filter(Boolean);
}

function firstSentence(text: string): string {
  // Split on full stops only: a semicolon joins a second window condition (Our People Need Time,
  // Shelter on Their Terms) or a trailing "once per Night".
  return String(text).toLowerCase().split(/\.(?:\s|$)/)[0]!.trim();
}

const has = (reqs: Clause[], cap: string) => reqs.find((c) => c.capability === cap);

/** Return a player-facing reason the window is closed, or null when it is open. */
export function windowProblem(card: CardDefinition | undefined, env: WindowEnv): string | null {
  for (const text of windowTexts(card)) {
    const problem = checkText(text, env);
    if (problem) return problem;
  }
  return null;
}

function checkText(t: string, env: WindowEnv): string | null {
  const a = env.attempt;
  const reqs = env.requirements;

  // Replies to a Night action, not to an attempt.
  if (/^reply to (?:a )?(regroup|reconnoitre)/.test(t)) return 'That Plan replies to a Regroup or Reconnoitre, not to an attempt.';
  if (/^reply to an intervention/.test(t) && !env.interventionSurvives) return 'That Plan needs an intervention to answer.';

  // Attempt kind.
  const mentionsAnchor = /anchor/.test(t);
  const mentionsChallenge = /\bstage (?:challenge|route)\b|\bchallenge\b/.test(t);
  if (mentionsChallenge && !mentionsAnchor && a.kind !== 'challenge') return 'That window is a stage Challenge, not an anchor attempt.';
  if (mentionsAnchor && !mentionsChallenge && a.kind !== 'anchor') return 'That window is an anchor attempt, not a stage Challenge.';

  // Stage. "<Stage> [or <Stage>] stage Challenge/route" restricts stage Challenges only;
  // "while the endeavour is at <Stage>" restricts every attempt.
  const endeavourAt = t.match(new RegExp(`while the endeavour is at ${STAGE}`));
  if (endeavourAt && endeavourAt[1] !== a.stage) return `That window is only open while the endeavour is at ${endeavourAt[1]}.`;
  const stageList = t.match(new RegExp(`(${STAGE}(?:\\s+or\\s+${STAGE})*)\\s+stage\\s+(?:challenge|route)`));
  if (stageList && a.kind === 'challenge') {
    const stages = stageList[1]!.split(/\s+or\s+/) as Stage[];
    if (!stages.includes(a.stage)) return `That window is only open at ${stages.join(' or ')}.`;
  }

  // Capability conditions on the current requirements.
  for (const m of t.matchAll(new RegExp(`(?:requiring|contain(?:s|ing)?)\\s+${CAP}`, 'g'))) {
    if (!has(reqs, m[1]!)) return `The attempt does not currently require ${m[1]}.`;
  }
  for (const m of t.matchAll(new RegExp(`(?:existing|current) ${CAP}(?: or ${CAP})? clause below (?:level )?3`, 'g'))) {
    const caps = [m[1]!, ...(m[2] ? [m[2]] : [])];
    if (!caps.some((c) => (has(reqs, c)?.level ?? 3) < 3)) return `The attempt has no ${caps.join(' or ')} clause below 3.`;
  }
  for (const m of t.matchAll(new RegExp(`(?:existing|current) ${CAP} clause at level 1 or 2`, 'g'))) {
    const lvl = has(reqs, m[1]!)?.level ?? 0;
    if (lvl < 1 || lvl > 2) return `The attempt has no ${m[1]} clause at level 1 or 2.`;
  }
  for (const m of t.matchAll(new RegExp(`with ${CAP} 2 or 3`, 'g'))) {
    const lvl = has(reqs, m[1]!)?.level ?? 0;
    if (lvl < 2) return `The attempt has no ${m[1]} clause at 2 or 3.`;
  }
  if (/at least one current requirement below 3/.test(t) && !reqs.some((c) => c.level < 3)) return 'No current requirement is below 3.';
  if (/at least two clauses/.test(t) && reqs.length < 2) return 'The attempt needs at least two clauses.';
  if (/two clauses of different levels/.test(t) && new Set(reqs.map((c) => c.level)).size < 2) return 'The attempt has no two clauses of different levels.';
  if (/a level-1 clause and an absent capability/.test(t) && (!reqs.some((c) => c.level === 1) || reqs.length >= 6)) return 'The attempt has no level-1 clause to replace.';

  // Resource and board conditions.
  if (/troupe has at least 1 supply/.test(t) && env.troupeSupplies < 1) return 'The Troupe has no Supplies.';
  if (/world has fewer than 12 supplies/.test(t) && env.worldSupplies >= 12) return 'The World already has 12 Supplies.';
  if (/power at a different situation must have at least 1 strain/.test(t) && !env.remoteStrainedPower) return 'No power at another Situation has Strain.';
  if (/another live situation must be below its final position/.test(t) && !env.otherSituationBelowFinal) return 'No other live Situation is below its final position.';
  if (/carries an unused tool with a positive capability matching/.test(t) && !env.carriedUnusedMatching) return 'The Troupe carries no unused tool or grog matching the route.';
  if (/committed nonleader could contribute/.test(t) && !env.nonleaderCouldContribute) return 'No eligible committed nonleader could contribute to those clauses.';
  if (/surviving pending intervention that will add or raise a requirement/.test(t) && !env.pendingAddsOrRaises) return 'No surviving intervention adds or raises a requirement.';
  return null;
}

/** True when a Reply's printed window answers a Night action of this kind. */
export function nightActionWindowMatches(card: CardDefinition | undefined, action: { kind: 'regroup' | 'reconnoitre'; mode?: 'intel' | 'reveal' }): boolean {
  const t = windowTexts(card)[0] ?? '';
  if (action.kind === 'regroup') return /^reply to regroup/.test(t);
  if (!/^reply to (?:a )?reconnoitre/.test(t)) return false;
  if (/to gain intel/.test(t) && action.mode !== 'intel') return false;
  return true;
}

/**
 * Window vocabulary: every condition phrase `checkText` tests, then the structural words that
 * carry no condition. Any wording left after removing these is unknown to the checker.
 */
const VOCABULARY: RegExp[] = [
  new RegExp(`while the endeavour is at ${STAGE}`, 'g'),
  new RegExp(`(?:currently )?requiring ${CAP}`, 'g'),
  new RegExp(`(?:whose )?(?:current requirements )?contain(?:s|ing)? ${CAP}`, 'g'),
  new RegExp(`(?:an? )?(?:existing|current) ${CAP}(?: or ${CAP})? clause below (?:level )?3`, 'g'),
  new RegExp(`(?:an? )?(?:existing|current) ${CAP} clause at level 1 or 2`, 'g'),
  new RegExp(`${CAP} 2 or 3`, 'g'),
  /at least one current requirement below 3/g,
  /at least two clauses/g,
  /two clauses of different levels/g,
  /a level-1 clause and an absent capability/g,
  /the troupe has at least 1 supply/g,
  /the world has fewer than 12 supplies before paying for this invocation/g,
  /a power at a different situation must have at least 1 strain/g,
  /another live situation must be below its final position/g,
  /the troupe carries an unused tool with a positive capability matching the declared route/g,
  /an eligible committed nonleader could contribute a positive value in one of those capabilities/g,
  /a surviving pending intervention that will add or raise a requirement/g,
  // Gossip With Two Voices: enforced by the must-change simulation in handleDeclareIntervention.
  /that can legally receive influence 1/g,
  // Structure (attempt kind and stage words are read by checkText; the rest carry no condition).
  /reply to (?:a )?(?:regroup|reconnoitre)(?: declared to gain intel)?/g,
  /reply to an intervention/g,
  /\(default window, chapter 4\)/g,
  /once per night/g,
  /stage (?:challenge|route)/g, /work an anchor/g, /anchor attempt/g, /\banchor\b/g, /\ban attempt\b/g,
  new RegExp(STAGE, 'g'),
  /\b(?:local|intervention|only|on|reply|to|a|an|any|or|with|while)\b/g,
];

/** Words of a window sentence that the checker does not understand (empty when fully known). */
export function unknownWindowWording(sentence: string): string[] {
  let rest = sentence.toLowerCase();
  for (const re of VOCABULARY) rest = rest.replace(re, ' ');
  return rest.replace(/[,;]/g, ' ').split(/\s+/).filter(Boolean);
}
