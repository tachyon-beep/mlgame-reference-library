/**
 * Pure board view-models (presentation only). Every value here is read from the viewer's
 * projected state plus the public card/Situation definitions; nothing is computed that the
 * projection hides, and nothing here decides legality (controls are gated by `legal`).
 */
import { cardName, type AnyState, type CardData, type Viewer } from './model.ts';

export const STAGES = ['approach', 'undertaking', 'securing'] as const;
export type Stage = typeof STAGES[number];
export const ROMAN = ['0', 'I', 'II', 'III', 'IV', 'V', 'VI'];
const SEAT: Record<string, string> = { troupe: 'Troupe', world: 'World' };

export function capLabel(c: string): string { return c ? c[0]!.toUpperCase() + c.slice(1) : c; }
export function stageLabel(s: string): string { return capLabel(String(s ?? '')); }
export function romanIndex(label: string | null | undefined): number | null {
  if (!label) return null;
  const i = ROMAN.indexOf(String(label));
  return i > 0 ? i : null;
}

export type RouteStatus = 'open' | 'closed' | 'sealed';
export interface RouteCell {
  route: 'A' | 'B';
  clauses: { capability: string; level: number }[];
  text: string;
  hard: boolean;
  status: RouteStatus;
  /** The other route of this stage is sealed: this one is the stage's only open route at every position. */
  onlyOpen: boolean;
  /** Declared route of the live attempt at this Situation's current stage. */
  declared: boolean;
}
export interface StageRow { stage: Stage; label: string; routes: RouteCell[]; current: boolean; cleared: boolean }
export interface TrackStop { index: number; label: string; current: boolean; past: boolean; hold: boolean; final: boolean; tightFrom: boolean }

export interface SituationPanel {
  positionLabel: string;
  finalLabel: string | null;
  holdLabel: string | null;
  tightFromLabel: string | null;
  track: TrackStop[];
  tight: boolean;
  atFinal: boolean;
  /** At its final position during Night (manual ch. 2 "Due"). */
  due: boolean;
  /** Hold marker text: "Hold at III · unused" / "Hold: none". */
  hold: string;
  holdEligible: boolean;
  securedAward: number | null;
  sealBonus: number;
  worldAward: number | null;
  securedReward: string | null;
  worldReward: string | null;
  effect: string | null;
  stages: StageRow[];
  /** This Situation is the Night's target. */
  nightTarget: boolean;
}

export function clauseText(clauses: { capability: string; level: number }[]): string {
  return clauses.map((c) => `${capLabel(String(c.capability))} ${c.level}`).join(' + ');
}

/** The current panel's printed effect, following `sameAs` references (mirrors situationKeywords). */
export function currentPanelEffect(def: any, position: number): string | null {
  if (!def) return null;
  const labels = ['I', 'II', 'III', 'IV', 'V'];
  let effect: any = def.positions?.[position - 1]?.panelEffect;
  if (!effect || effect.sameAs) {
    const target = effect?.sameAs ?? labels[position - 1];
    const fromDef = (def.panelEffects ?? []).find((e: any) => e.position === target);
    effect = fromDef?.sameAs ? (def.panelEffects ?? []).find((e: any) => e.position === fromDef.sameAs) : (fromDef ?? effect);
  }
  if (!effect || effect.sameAs) return null;
  return effect.text ? String(effect.text) : effect.effectName ? String(effect.effectName) : null;
}

/**
 * The live panel of one Situation as a stage × route grid. Route status follows the rules the
 * engine applies (manual ch. 2): a seal closes its route at every position and makes the other
 * route the stage's only open route; otherwise the current panel's printed `closed` (tight) mark.
 */
export function situationPanel(data: CardData, state: AnyState, sit: any): SituationPanel | null {
  const def: any = data.byId[sit?.definitionId];
  if (!def || !Array.isArray(def.positions)) return null;
  const pos = Number(sit.position ?? 1);
  const panel = def.positions[pos - 1];
  const finalIdx = romanIndex(def.finalPosition) ?? def.positions.length;
  const holdIdx = romanIndex(def.holdPosition);
  const tightIdx = romanIndex(def.tightFrom);
  const night = state?.night;
  const nightTarget = Boolean(night && night.targetSituationId === sit.id && state?.phase?.kind === 'night');
  const attempt = state?.pending?.attempt;
  const currentStage: Stage | null = nightTarget ? (night.stage ?? 'approach') : null;
  const stageIdx = currentStage ? STAGES.indexOf(currentStage) : -1;
  const stages: StageRow[] = STAGES.map((stage, i) => {
    const seal = (sit.seals ?? []).find((s: any) => s.stage === stage);
    const routes = (['A', 'B'] as const).map((route): RouteCell => {
      const r = panel?.routes?.[stage]?.[route] ?? {};
      const clauses = ((r.capabilities ?? []) as any[]).map((c) => ({ capability: String(c.capability), level: Number(c.level) }));
      const status: RouteStatus = seal ? (seal.route === route ? 'sealed' : 'open') : r.closed ? 'closed' : 'open';
      return {
        route, clauses, text: clauseText(clauses), hard: Boolean(r.hard), status,
        onlyOpen: Boolean(seal && seal.route !== route),
        declared: Boolean(attempt && attempt.kind === 'challenge' && attempt.situationId === sit.id && attempt.stage === stage && attempt.routeId === route),
      };
    });
    return { stage, label: stageLabel(stage), routes, current: currentStage === stage, cleared: stageIdx > i };
  });
  const track: TrackStop[] = [];
  for (let i = 1; i <= finalIdx; i++) {
    track.push({ index: i, label: ROMAN[i] ?? String(i), current: i === pos, past: i < pos, hold: i === holdIdx, final: i === finalIdx, tightFrom: i === tightIdx });
  }
  const atFinal = pos >= finalIdx;
  const holdLabel = holdIdx ? ROMAN[holdIdx]! : null;
  const sealBonus = (sit.seals ?? []).length;
  return {
    positionLabel: ROMAN[pos] ?? String(pos),
    finalLabel: ROMAN[finalIdx] ?? null,
    holdLabel,
    tightFromLabel: tightIdx ? ROMAN[tightIdx]! : null,
    track,
    tight: Boolean(panel?.tight),
    atFinal,
    due: atFinal && state?.phase?.kind === 'night',
    hold: holdLabel && def.holdIncome !== false ? `Hold at ${holdLabel} · ${sit.holdMarker === 'paid' ? 'paid' : 'unused'}` : 'Hold: none',
    holdEligible: Boolean(holdIdx && def.holdIncome !== false && pos >= holdIdx && sit.holdMarker !== 'paid'),
    securedAward: typeof def.securedAward === 'number' ? def.securedAward : null,
    sealBonus,
    worldAward: typeof def.worldAward === 'number' ? def.worldAward : null,
    securedReward: def.securedReward?.holdingName ?? null,
    worldReward: def.worldConcludedReward?.holdingName ?? null,
    effect: currentPanelEffect(def, pos),
    stages,
    nightTarget,
  };
}

/**
 * The Situation zone's full accessible name (UX-A11Y-05 / CLIENT-UX-VEC-97): the printed name,
 * then position, tight/due/target, power slot (Strain, used, broken), support occupancy, holding,
 * Intel, seals and prepared-Plan count — the same public facts the card shows visually. Hidden
 * pieces are named only as "face-down".
 */
export function situationAccessibleName(data: CardData, state: AnyState, sit: any, name: string): string {
  const panel = situationPanel(data, state, sit);
  const parts: string[] = [name];
  parts.push(`${sit.tier ?? data.byId[sit.definitionId]?.tier ?? ''} Situation`.trim());
  parts.push(`position ${ROMAN[Number(sit.position)] ?? sit.position}${panel?.finalLabel ? ` of ${panel.finalLabel}` : ''}`);
  if (panel?.tight) parts.push('tight');
  if (panel?.due) parts.push('due');
  if (panel?.nightTarget) parts.push("tonight's target");
  if (panel) parts.push(panel.hold.replace(' · ', ', '));
  const p = sit.zone?.powerSlot;
  if (p) {
    const hidden = p.face === 'down' && (p.definitionId === 'hidden' || p.rulesName === 'Hidden');
    parts.push(`power slot: ${hidden ? 'face-down power' : String(p.rulesName ?? 'power')}${!hidden && p.face === 'down' ? ' (face down)' : ''}, Strain ${p.strain ?? 0}${p.used ? ', used' : ''}${p.broken ? ', broken' : ''}`);
  } else parts.push('power slot empty');
  const support = sit.zone?.support ?? [];
  parts.push(`support ${support.length} of 4 occupied${support.length ? ` (${support.map((r: any) => {
    const hidden = r.face === 'down' && (r.definitionId === 'hidden' || r.rulesName === 'Hidden');
    // The owner sees its own face-down piece's identity, still marked face down (as the power slot is).
    return (hidden ? `face-down ${r.kind}` : String(r.rulesName ?? r.kind)) + (!hidden && r.face === 'down' ? ' (face down)' : '') + (r.used ? ' used' : '');
  }).join(', ')})` : ''}`);
  parts.push(sit.zone?.holding ? `holding: ${sit.zone.holding.rulesName} (${sit.zone.holding.controller})` : 'no holding');
  const intel = state?.players?.troupe?.resources?.intelBySituation?.[sit.id] ?? 0;
  if (intel) parts.push(`Intel ${intel}`);
  for (const seal of sit.seals ?? []) parts.push(`${seal.stage} route ${seal.route} sealed`);
  const plans = (['troupe', 'world'] as const).reduce((n, s) => n + (state?.players?.[s]?.preparedPlans ?? []).filter((x: any) => x.mode === 'placed' && x.situationId === sit.id).length, 0);
  if (plans) parts.push(`${plans} prepared Plan${plans === 1 ? '' : 's'}`);
  return parts.join(', ');
}

export interface CrewMember {
  id: string; name: string;
  capabilities: { capability: string; level: number }[];
  effort: number; maxEffort: number;
  fatigue: 'new' | 'old' | null; stunned: boolean;
  /** At Night: committed to the party or at home; null outside Night. */
  where: 'party' | 'home' | null;
}

/** The six Troupe creatures (public), with printed capabilities and live effort/Fatigue/Stun. */
export function crewView(data: CardData, state: AnyState): CrewMember[] {
  const party: string[] = state?.night && state?.phase?.kind === 'night' ? (state.night.party ?? []) : [];
  const atNight = Boolean(state?.night && state?.phase?.kind === 'night');
  return ((state?.players?.troupe?.creatures ?? []) as any[]).map((c) => {
    const def = data.byId[c.definitionId];
    const caps = ((c.capabilities?.length ? c.capabilities : def?.capabilities) ?? []) as any[];
    return {
      id: String(c.id),
      name: String(c.rulesName ?? cardName(data, c.definitionId)),
      capabilities: caps.map((x) => ({ capability: String(x.capability), level: Number(x.level ?? 1) })),
      effort: Number(c.effort ?? 0),
      maxEffort: Number(c.printedEffort ?? def?.effort ?? 2),
      fatigue: c.fatigue === 'new' || c.fatigue === 'old' ? c.fatigue : null,
      stunned: Boolean(c.stunned),
      where: atNight ? (party.includes(c.id) ? 'party' : 'home') : null,
    };
  });
}

export interface CovenantItem { id: string; name: string; detail: string; badges: string[] }
export interface CovenantView { holdings: CovenantItem[]; grogs: CovenantItem[]; equipment: CovenantItem[] }

function profileText(caps: any[] | undefined): string {
  return (caps ?? []).map((c: any) => `${capLabel(String(c.capability))} ${c.level ?? 1}`).join(' or ');
}

/** Covenant holdings (with current grog profile), waiting grogs and deployed equipment. */
export function covenantView(data: CardData, state: AnyState): CovenantView {
  const carried: string[] = state?.phase?.kind === 'night' ? (state?.night?.carried ?? []) : [];
  const badges = (r: any) => [
    ...(carried.includes(r.id) || r.carried ? ['carried'] : []),
    ...(r.used ? ['used'] : []),
    ...(r.stunned ? ['stunned'] : []),
  ];
  const holdings = ((state?.covenant?.holdings ?? []) as any[]).map((h) => {
    const def = data.byId[h.definitionId];
    const opts = [...((def?.grogProfile?.options ?? []) as any[])];
    for (const u of (h.upgrades ?? []) as any[]) {
      const at = opts.findIndex((o) => o.capability === u.capability);
      if (at >= 0) opts[at] = { ...opts[at], level: Math.max(Number(opts[at].level ?? 1), Number(u.level)) }; else opts.push(u);
    }
    const choice = def?.grogProfile?.capabilityChoice ? 'any capability 1' : profileText(opts);
    return { id: String(h.id), name: String(h.rulesName), detail: `${def?.grogProfile?.name ?? 'grog'}${choice ? `: ${choice}` : ''}${def?.hireCost != null ? ` · Hire ${def.hireCost}` : ''}`, badges: badges(h) };
  });
  const grogs = ((state?.covenant?.grogs ?? []) as any[]).map((g) => ({
    id: String(g.id), name: String(g.rulesName ?? 'grog'),
    detail: profileText(g.capabilities?.length ? g.capabilities : data.byId[g.definitionId]?.grogProfile?.options),
    badges: badges(g),
  }));
  const equipment = ((state?.equipment ?? []) as any[]).map((t) => {
    const prims = (data.byId[t.definitionId]?.behaviour?.primitives ?? []) as any[];
    const contrib = prims.filter((p) => p.type === 'toolProfile').flatMap((p) => (p.contribution ?? []) as any[]);
    return { id: String(t.id), name: String(t.rulesName ?? cardName(data, t.definitionId)), detail: profileText(contrib), badges: badges(t) };
  });
  return { holdings, grogs, equipment };
}

const STEP_TEXT: Record<string, { n: number; text: string }> = {
  '1b': { n: 1, text: 'Troupe may spend Intel' },
  '2': { n: 2, text: 'World may intervene' },
  '2b': { n: 2, text: 'Troupe makes the forced choice' },
  '3': { n: 3, text: 'Troupe may Reply' },
  '4': { n: 4, text: 'resolving the intervention' },
  '5': { n: 5, text: 'Troupe allocates sources and pays' },
  '6': { n: 6, text: 'reading requirements' },
  '7': { n: 7, text: 'Troupe concedes or fails' },
};

export interface Hud { headline: string; detail: string; mine: boolean }

const plural = (n: number, w: string) => `${n} ${w}${n === 1 ? '' : 's'}`;

/** Plain-language phase HUD from the public phase fields of the viewer's projection. */
export function hudView(data: CardData, state: AnyState, viewer: Viewer): Hud {
  if (!state) return { headline: 'Waiting for the game to start', detail: '', mine: false };
  const phase = state.phase ?? {};
  const active: string | null = state.activeSeat ?? null;
  const who = active ? `${SEAT[active] ?? active} to act` : 'Resolving';
  const mine = Boolean(active && active === viewer);
  const cycle = `Cycle ${state.meta?.cycle ?? 1}`;
  const sitName = (id: string) => data.byId[(state.situations ?? []).find((s: any) => s.id === id)?.definitionId]?.name ?? 'a Situation';
  switch (phase.kind) {
    case 'setup': return { headline: `${who} — Setup`, detail: `${cycle} · World places up to ${state.pending?.setup?.placementsLeft ?? 0} more opening specialists`, mine };
    case 'dawn': return { headline: `${who} — Dawn${phase.stage ? `, ${stageLabel(phase.stage).toLowerCase()}` : ''}`, detail: cycle, mine };
    case 'day': {
      const left = active ? Number(phase.actionsLeft?.[active] ?? 0) : 0;
      return { headline: `${who} — Day, ${plural(left, 'action')} left`, detail: `${cycle} · Troupe ${phase.actionsLeft?.troupe ?? 0} · World ${phase.actionsLeft?.world ?? 0} actions left${state.players?.world?.dailySteerUsed ? ' · World has Steered today' : ''}`, mine };
    }
    case 'dusk': {
      if (phase.stage === 'discard') return { headline: 'Both players — Dusk, discard down to seven', detail: cycle, mine: !state.pending?.dusk?.submitted?.[viewer] && viewer !== 'observer' };
      return { headline: `${who} — Dusk, commit an endeavour or decline`, detail: cycle, mine };
    }
    case 'night': {
      const night = state.night ?? {};
      const attempt = state.pending?.attempt;
      const beats = Number(night.beatsRemaining ?? phase.beatsLeft ?? 0);
      const base = `${cycle} · Night at ${sitName(night.targetSituationId)} · ${stageLabel(night.stage ?? 'approach')} stage · ${plural(beats, 'beat')} left`;
      if (attempt) {
        const st = STEP_TEXT[String(attempt.step)];
        const kind = attempt.kind === 'anchor' ? 'Anchor' : 'Challenge';
        return { headline: `${who} — ${kind} step ${st?.n ?? attempt.step} of 7: ${st?.text ?? 'resolving'}`, detail: base, mine };
      }
      if (state.pending?.nightAction) return { headline: `${who} — Troupe may Reply to ${state.pending.nightAction.kind === 'regroup' ? 'Regroup' : 'Reconnoitre'}`, detail: base, mine };
      return { headline: `${who} — Night, ${plural(beats, 'beat')} left`, detail: base, mine };
    }
    case 'aftermath': return { headline: `${who} — Aftermath step ${state.aftermath?.step ?? 1} of 8`, detail: cycle, mine };
    case 'ended': {
      const r = phase.result ?? {};
      return { headline: r.winner === 'draw' ? 'Game over — draw' : r.winner ? `Game over — ${SEAT[r.winner]} wins` : 'Game over', detail: `Troupe ${r.troupeScore ?? 0} — World ${r.worldScore ?? 0}`, mine: false };
    }
    default: return { headline: who, detail: cycle, mine };
  }
}

/** Window label for a hand card tile (short, readable). */
export function windowLabel(card: any): string {
  const w = card?.window;
  // World powers print an intervention, but from hand they are Deployed (manual ch. 3).
  if (card?.family === 'worldPower') return 'Deploy (Day)';
  if (!w) {
    if (card?.family === 'tool') return 'Deploy (Day)';
    if (card?.family === 'attachedPermanent') return 'Attach (Day)';
    return '';
  }
  switch (w.kind) {
    case 'reply': return 'Reply';
    case 'intervention': return 'Intervention';
    case 'dayOnly': return 'Day only';
    case 'dayAction': return 'Day action';
    default: return capLabel(String(w.kind ?? ''));
  }
}

const FAMILY: Record<string, string> = {
  troupePlan: 'Troupe Plan', worldPlan: 'World Plan', worldPower: 'World power', tool: 'Tool',
  attachedPermanent: 'Attachment', specialist: 'Specialist', holding: 'Holding', crew: 'Crew',
};
export function familyLabel(card: any): string { return FAMILY[String(card?.family)] ?? capLabel(String(card?.family ?? 'card')); }

/** Full rules text of a card definition (body text, else behaviour summary). */
export function rulesText(card: any): string {
  if (card?.bodyText) return String(card.bodyText);
  const parts: string[] = [];
  if (card?.contributionText) parts.push(`Contributes ${card.contributionText} when carried.`);
  if (card?.extraText) parts.push(String(card.extraText));
  if (card?.effectText) parts.push(String(card.effectText));
  if (card?.dayPassive) parts.push(`Day: ${card.dayPassive}`);
  if (parts.length) return parts.join('\n');
  return card?.behaviour?.trigger ? String(card.behaviour.trigger) : '';
}

/** True when a hand card has a Day composer (Prepare / Play / Deploy) — mirrors HandCardActions' branches. */
export function hasDayAction(card: any): boolean {
  const k = card?.window?.kind;
  if (k === 'dayOnly' || k === 'dayAction' || k === 'reply' || k === 'intervention') return true;
  return ['tool', 'worldPower', 'attachedPermanent'].includes(String(card?.family));
}
