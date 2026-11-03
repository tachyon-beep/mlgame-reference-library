import { describe, expect, it } from 'vitest';
import { covenantView, crewView, hasDayAction, hudView, rulesText, situationAccessibleName, situationPanel, windowLabel } from './board.ts';
import type { CardData } from './model.ts';

const route = (caps: [string, number][], hard: boolean, closed = false) => ({ capabilities: caps.map(([capability, level]) => ({ capability, level })), hard, closed });
const sitDef = {
  id: 'sit-x', name: 'Test Situation', tier: 'minor', finalPosition: 'III', holdPosition: 'II', holdIncome: true, tightFrom: 'II',
  securedAward: 2, worldAward: 1, securedReward: { holdingName: 'The Ferrymen' },
  positions: [
    { routes: { approach: { A: route([['lore', 2], ['influence', 1]], true), B: route([['lockwork', 2]], false) }, undertaking: { A: route([['magic', 3]], true), B: route([['force', 2]], false) }, securing: { A: route([['stealth', 1]], true), B: route([['lore', 1]], false) } }, panelEffect: null },
    { routes: { approach: { A: route([['lore', 3]], true), B: route([['lockwork', 2]], false, true) }, undertaking: { A: route([['magic', 3]], true), B: route([['force', 2]], false, true) }, securing: { A: route([['stealth', 2]], true), B: route([['lore', 1]], false, true) } }, panelEffect: { text: 'Provisioning (global): Gain Supplies gives 3.' } },
    { routes: {}, panelEffect: null },
  ],
  panelEffects: [],
};
const data: CardData = {
  cards: [], situations: [sitDef],
  byId: {
    'sit-x': sitDef,
    aelia: { id: 'aelia', family: 'crew', capabilities: [{ capability: 'magic', level: 2 }, { capability: 'lore', level: 1 }], effort: 2 },
    gate: { id: 'gate', family: 'holding', hireCost: 1, grogProfile: { name: 'Guard', options: [{ capability: 'force', level: 1 }] } },
    reply: { id: 'reply', family: 'troupePlan', window: { kind: 'reply' } },
    tool: { id: 'tool', family: 'tool' },
    crewcard: { id: 'crewcard', family: 'crew' },
  },
};
const sit = (over: any = {}) => ({ id: 's1', definitionId: 'sit-x', position: 1, seals: [], holdMarker: 'unused', zone: { powerSlot: null, support: [], holding: null }, attached: [], ...over });
const baseState = (over: any = {}) => ({ phase: { kind: 'day', actionsLeft: { troupe: 3, world: 4 } }, activeSeat: 'world', meta: { cycle: 2 }, situations: [sit()], players: { troupe: { creatures: [] }, world: {} }, ...over });

describe('situationPanel', () => {
  it('builds the live stage × route grid with clauses and hard marks', () => {
    const p = situationPanel(data, baseState(), sit())!;
    expect(p.positionLabel).toBe('I');
    expect(p.stages.map((s) => s.label)).toEqual(['Approach', 'Undertaking', 'Securing']);
    expect(p.stages[0]!.routes[0]).toMatchObject({ route: 'A', text: 'Lore 2 + Influence 1', hard: true, status: 'open' });
    expect(p.stages[0]!.routes[1]).toMatchObject({ route: 'B', text: 'Lockwork 2', hard: false, status: 'open' });
    expect(p.tight).toBe(false);
    expect(p.track.map((t) => t.label)).toEqual(['I', 'II', 'III']);
    expect(p.track[1]!.hold).toBe(true);
    expect(p.track[2]!.final).toBe(true);
    expect(p.hold).toBe('Hold at II · unused');
    expect(p.securedReward).toBe('The Ferrymen');
  });
  it('reads the current panel: tight closes the non-hard route and shows the panel effect', () => {
    const p = situationPanel(data, baseState(), sit({ position: 2 }))!;
    expect(p.stages[0]!.routes[1]!.status).toBe('closed');
    expect(p.stages[0]!.routes[0]!.text).toBe('Lore 3');
    expect(p.effect).toMatch(/Provisioning/);
    expect(p.holdEligible).toBe(true);
  });
  it('a seal closes its route and leaves the other as the only open route, overriding tight', () => {
    const s = sit({ position: 2, seals: [{ stage: 'approach', route: 'A' }] });
    const p = situationPanel(data, baseState(), s)!;
    expect(p.stages[0]!.routes[0]).toMatchObject({ status: 'sealed', onlyOpen: false });
    expect(p.stages[0]!.routes[1]).toMatchObject({ status: 'open', onlyOpen: true });
    expect(p.stages[1]!.routes[1]!.status).toBe('closed');
    expect(p.sealBonus).toBe(1);
  });
  it('marks due, current/cleared stages and the declared route at the Night target', () => {
    const s = sit({ position: 3 });
    const state = baseState({ phase: { kind: 'night' }, situations: [s], night: { targetSituationId: 's1', stage: 'undertaking', party: [], carried: [] }, pending: { attempt: { kind: 'challenge', situationId: 's1', stage: 'undertaking', routeId: 'B', step: 2 } } });
    const p = situationPanel(data, state, s)!;
    expect(p.due).toBe(true);
    expect(p.nightTarget).toBe(true);
    expect(p.stages[0]!.cleared).toBe(true);
    expect(p.stages[1]!.current).toBe(true);
    expect(p.stages[1]!.routes[1]!.declared).toBe(true);
    expect(p.stages[1]!.routes[0]!.declared).toBe(false);
  });
  it('a paid Hold or Hold: none', () => {
    expect(situationPanel(data, baseState(), sit({ holdMarker: 'paid', position: 2 }))!.hold).toBe('Hold at II · paid');
    const none = { ...sitDef, id: 'sit-n', holdPosition: null };
    expect(situationPanel({ ...data, byId: { ...data.byId, 'sit-n': none } }, baseState(), sit({ definitionId: 'sit-n' }))!.hold).toBe('Hold: none');
  });
  it('returns null without a definition', () => {
    expect(situationPanel(data, baseState(), sit({ definitionId: 'missing' }))).toBeNull();
  });
});

describe('crewView / covenantView', () => {
  it('shows printed capabilities and live effort, Fatigue, Stun and party/home at Night', () => {
    const creatures = [{ id: 'c1', definitionId: 'aelia', rulesName: 'Aelia', effort: 1, fatigue: 'new', stunned: true }, { id: 'c2', definitionId: 'aelia', rulesName: 'Twin', effort: 2 }];
    const day = crewView(data, baseState({ players: { troupe: { creatures }, world: {} } }));
    expect(day[0]).toMatchObject({ name: 'Aelia', effort: 1, maxEffort: 2, fatigue: 'new', stunned: true, where: null });
    expect(day[0]!.capabilities).toEqual([{ capability: 'magic', level: 2 }, { capability: 'lore', level: 1 }]);
    const night = crewView(data, baseState({ phase: { kind: 'night' }, night: { party: ['c2'], carried: [] }, players: { troupe: { creatures }, world: {} } }));
    expect(night.map((c) => c.where)).toEqual(['home', 'party']);
  });
  it('lists holdings with their current grog profile, grogs and equipment with carried/used badges', () => {
    const state = baseState({
      phase: { kind: 'night' }, night: { party: [], carried: ['t1'] },
      covenant: { holdings: [{ id: 'h1', definitionId: 'gate', rulesName: 'Gatehouse', upgrades: [{ capability: 'force', level: 2 }] }], grogs: [{ id: 'g1', rulesName: 'Guard', capabilities: [{ capability: 'force', level: 1 }] }] },
      equipment: [{ id: 't1', definitionId: 'tool', rulesName: 'Lantern', used: true }],
    });
    const v = covenantView(data, state);
    expect(v.holdings[0]!.detail).toBe('Guard: Force 2 · Hire 1');
    expect(v.grogs[0]!.detail).toBe('Force 1');
    expect(v.equipment[0]!.badges).toEqual(['carried', 'used']);
  });
});

describe('hudView', () => {
  it('Day: who acts and actions left in plain words', () => {
    const h = hudView(data, baseState(), 'troupe');
    expect(h.headline).toBe('World to act — Day, 4 actions left');
    expect(h.mine).toBe(false);
    expect(hudView(data, baseState(), 'world').mine).toBe(true);
    expect(hudView(data, baseState({ phase: { kind: 'day', actionsLeft: { troupe: 1, world: 0 } }, activeSeat: 'troupe' }), 'troupe').headline).toBe('Troupe to act — Day, 1 action left');
  });
  it('Night: beats left, stage and Challenge step', () => {
    const night = { targetSituationId: 's1', stage: 'approach', beatsRemaining: 5, party: [], carried: [] };
    const plain = hudView(data, baseState({ phase: { kind: 'night' }, activeSeat: 'troupe', night }), 'troupe');
    expect(plain.headline).toBe('Troupe to act — Night, 5 beats left');
    expect(plain.detail).toContain('Night at Test Situation · Approach stage');
    const step = hudView(data, baseState({ phase: { kind: 'night' }, activeSeat: 'world', night, pending: { attempt: { kind: 'challenge', step: 2 } } }), 'world');
    expect(step.headline).toBe('World to act — Challenge step 2 of 7: World may intervene');
  });
  it('Dusk discard and game over', () => {
    expect(hudView(data, baseState({ phase: { kind: 'dusk', stage: 'discard' }, activeSeat: null, pending: { dusk: { submitted: { troupe: true } } } }), 'troupe').mine).toBe(false);
    expect(hudView(data, baseState({ phase: { kind: 'ended', result: { winner: 'world', troupeScore: 3, worldScore: 9 } } }), 'troupe').headline).toBe('Game over — World wins');
  });
});

describe('hand tile helpers', () => {
  it('labels windows and knows which cards have a Day composer', () => {
    expect(windowLabel(data.byId.reply)).toBe('Reply');
    expect(windowLabel(data.byId.tool)).toBe('Deploy (Day)');
    expect(hasDayAction(data.byId.reply)).toBe(true);
    expect(hasDayAction(data.byId.tool)).toBe(true);
    expect(hasDayAction(data.byId.crewcard)).toBe(false);
    expect(rulesText({ bodyText: 'Body.' })).toBe('Body.');
    expect(rulesText({ contributionText: 'Magic 2', extraText: 'Not a spell.' })).toBe('Contributes Magic 2 when carried.\nNot a spell.');
  });
});

describe('situationAccessibleName (UX-A11Y-05)', () => {
  it('names position, tight, power Strain, support occupancy, seals and Intel; hidden pieces stay face-down', () => {
    const s = sit({ position: 2, tier: 'minor', seals: [{ stage: 'approach', route: 'A' }], zone: { powerSlot: { id: 'p1', face: 'down', definitionId: 'hidden', rulesName: 'Hidden', strain: 2, used: true }, support: [{ id: 'x', kind: 'specialist', face: 'down', rulesName: 'Hidden' }, { id: 'y', kind: 'grog', face: 'up', rulesName: 'Guard' }], holding: null } });
    const st = baseState({ situations: [s], players: { troupe: { creatures: [], resources: { intelBySituation: { s1: 1 } }, preparedPlans: [{ mode: 'placed', situationId: 's1' }] }, world: {} } });
    const name = situationAccessibleName(data, st, s, 'Test Situation');
    expect(name).toBe('Test Situation, minor Situation, position II of III, Hold at II, unused, power slot: face-down power, Strain 2, used, support 2 of 4 occupied (face-down specialist, Guard), no holding, Intel 1, approach route A sealed, 1 prepared Plan');
  });
  it("marks the owner's own face-down support specialist as face down", () => {
    const s = sit({ zone: { powerSlot: null, support: [{ id: 'x', kind: 'specialist', face: 'down', definitionId: 'spec-a', rulesName: 'The Moneylender' }], holding: null } });
    expect(situationAccessibleName(data, baseState({ situations: [s] }), s, 'Test Situation')).toContain('support 1 of 4 occupied (The Moneylender (face down))');
  });
});
