/**
 * Scenario builders for Night-window tests: put the committed endeavour on a real panel route
 * with the wanted requirements, place World pieces at the active Situation, and declare.
 */
import { apply, card, committed, db } from './vectors/harness.ts';
import type { Clause, GameState, PermanentRef } from '../src/index.ts';

export type Stage = 'approach' | 'undertaking' | 'securing';
const STAGES: Stage[] = ['approach', 'undertaking', 'securing'];

/** Find a real panel route at `stage` whose requirements satisfy `pred`. */
export function findRoute(stage: Stage, pred: (reqs: Clause[]) => boolean): { definitionId: string; position: number; route: 'A' | 'B'; reqs: Clause[] } {
  for (const def of db.situations) {
    for (let i = 0; i < def.positions.length; i++) {
      for (const route of ['A', 'B'] as const) {
        const r = def.positions[i]!.routes[stage][route];
        if (r.closed) continue;
        const reqs = r.capabilities.map((c) => ({ capability: c.capability, level: c.level }));
        if (pred(reqs)) return { definitionId: def.id, position: i + 1, route, reqs };
      }
    }
  }
  throw new Error(`No ${stage} route matches`);
}

/** Exact requirement set, e.g. reqs('lore 2, influence 1'). */
export function exactly(spec: string): (reqs: Clause[]) => boolean {
  const want = spec.split(',').map((x) => x.trim()).filter(Boolean).map((x) => { const [c, l] = x.split(/\s+/); return `${c}:${l}`; }).sort().join('|');
  return (reqs) => reqs.map((c) => `${c.capability}:${c.level}`).sort().join('|') === want;
}

export const PARTY = ['tomas', 'bran', 'caterina'];

export interface NightSetup {
  stage?: Stage;
  /** Route predicate for a stage Challenge. */
  route?: (reqs: Clause[]) => boolean;
  /** Work an anchor on a local World grog with this declared pair instead. */
  anchorPair?: { a: string; b: string };
  party?: string[];
  leader?: string;
}

/** A committed endeavour moved onto the wanted route and stage; not yet declared. */
export function nightAt(setup: NightSetup = {}): { s: GameState; route: 'A' | 'B'; reqs: Clause[] } {
  const s = committed(setup.party ?? PARTY);
  const stage = setup.stage ?? 'approach';
  const sit = s.situations.find((x) => x.id === s.night!.targetSituationId)!;
  const found = findRoute(stage, setup.route ?? (() => true));
  sit.definitionId = found.definitionId;
  sit.position = found.position;
  sit.seals = [];
  s.night!.stage = stage;
  s.night!.stageIndex = STAGES.indexOf(stage);
  s.phase = { ...s.phase, stage };
  s.players.world.resources.supplies = 10;
  s.players.troupe.resources.supplies = 10;
  return { s, route: found.route, reqs: found.reqs };
}

export function activeSit(s: GameState) {
  return s.situations.find((x) => x.id === s.night!.targetSituationId)!;
}

function piece(kind: PermanentRef['kind'], name: string, id: string): PermanentRef {
  const def = card(name);
  return { kind, id, definitionId: def.id, rulesName: def.rulesName, controller: 'world', owner: 'world', face: 'up', isToken: true, used: false, strain: kind === 'power' ? 0 : undefined, broken: kind === 'power' ? false : undefined, attached: [] } as PermanentRef;
}

export function placePower(s: GameState, name: string, id = 'test-power'): string {
  activeSit(s).zone.powerSlot = piece('power', name, id);
  return id;
}
export function placeSpecialist(s: GameState, name: string, id = 'test-spec'): string {
  activeSit(s).zone.support.push(piece('specialist', name, id));
  return id;
}
/** A World grog hired from the named World holding (its definitionId is the holding's). */
export function placeWorldGrog(s: GameState, holdingName: string, id = 'test-grog'): string {
  const holding = db.cards.find((c) => c.family === 'holding' && c.rulesName === holdingName)!;
  activeSit(s).zone.support.push({ kind: 'grog', id, definitionId: holding.id, rulesName: String((holding.grogProfile as any)?.name ?? 'grog'), controller: 'world', owner: 'world', face: 'up', isToken: true, used: false, boundTo: activeSit(s).id });
  return id;
}

export function partyId(s: GameState, defId: string): string {
  return s.players.troupe.creatures.find((c) => c.definitionId === defId)!.id;
}

/** Declare the attempt and close step 1b: the World's intervention window is open. */
export function declare(setup: NightSetup = {}, before?: (s: GameState) => void): GameState {
  const { s, route } = nightAt(setup);
  before?.(s);
  const leader = partyId(s, setup.leader ?? 'tomas');
  let next: GameState;
  if (setup.anchorPair) {
    const grogId = 'anchor-grog';
    if (!activeSit(s).zone.support.some((r) => r.id === grogId)) placeWorldGrog(s, 'The Common Hall', grogId);
    next = apply(s, { type: 'NightAction', action: { kind: 'WorkAnchor', targetId: grogId, leaderId: leader, grogPair: setup.anchorPair } }, 'troupe');
  } else {
    next = apply(s, { type: 'NightAction', action: { kind: 'Challenge', route, leaderId: leader } }, 'troupe');
  }
  return apply(next, { type: 'FinishStep1bIntel' }, 'troupe');
}

/** Deploy a tool into shared equipment and carry it on this endeavour. */
export function carryTool(s: GameState, name: string, id = 'test-tool'): string {
  const def = card(name);
  s.equipment.push({ kind: 'tool', id, definitionId: def.id, rulesName: def.rulesName, controller: 'troupe', owner: 'troupe', face: 'up', isToken: false, used: false });
  s.night!.carried.push(id);
  return id;
}
