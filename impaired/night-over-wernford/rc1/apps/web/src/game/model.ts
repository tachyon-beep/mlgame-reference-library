/**
 * Pure view-model helpers for the game client. Presentation only: nothing here decides a
 * rules outcome — every command still goes to the server, which runs the engine. These
 * helpers only narrow pickers to plausible targets and resolve ids to printed names.
 */

export type AnyState = any;
export type Viewer = 'troupe' | 'world' | 'observer';

export interface CardData { cards: any[]; situations: any[]; byId: Record<string, any> }

export const CAPS = ['lockwork', 'stealth', 'influence', 'force', 'lore', 'magic'] as const;

export function cardName(data: CardData, id: string | undefined | null): string {
  if (!id) return '—';
  if (id === 'hidden') return 'a hidden card';
  return data.byId[id]?.rulesName ?? data.byId[id]?.name ?? 'an unknown card';
}

/** Printed Situation name for a Situation instance id or definition id. */
export function situationName(data: CardData, state: AnyState | null, id: string | undefined | null): string {
  if (!id) return '—';
  const inst = state?.situations?.find((s: any) => s.id === id);
  const defId = inst ? inst.definitionId : id;
  return data.byId[defId]?.name ?? data.byId[defId]?.rulesName ?? 'an unknown Situation';
}

const ROMAN = ['0', 'I', 'II', 'III', 'IV', 'V'];
export function situationLabel(data: CardData, state: AnyState, sit: any): string {
  return `${situationName(data, state, sit.definitionId)} @ ${ROMAN[sit.position] ?? sit.position}`;
}

export function liveSituations(state: AnyState): any[] {
  return (state?.situations ?? []).filter((s: any) => s.live !== false);
}

export function zonePieces(sit: any): any[] {
  return [...(sit.zone.powerSlot ? [sit.zone.powerSlot] : []), ...sit.zone.support];
}

/** Every piece the viewer can see on the board, keyed by instance id (for naming in the log). */
export function pieceIndex(state: AnyState): Map<string, any> {
  const map = new Map<string, any>();
  const add = (r: any) => { if (r?.id) map.set(String(r.id), r); };
  for (const s of state?.situations ?? []) { zonePieces(s).forEach(add); add(s.zone.holding); (s.attached ?? []).forEach(add); }
  for (const r of state?.reserve ?? []) add(r);
  for (const r of state?.equipment ?? []) add(r);
  for (const r of state?.covenant?.grogs ?? []) add(r);
  for (const r of state?.covenant?.holdings ?? []) add(r);
  for (const seat of ['troupe', 'world']) for (const c of state?.players?.[seat]?.creatures ?? []) add(c);
  return map;
}

export function pieceName(r: any): string {
  if (!r) return 'a piece';
  if (r.face === 'down' && (r.definitionId === 'hidden' || r.rulesName === 'Hidden')) return 'a face-down piece';
  return String(r.rulesName ?? 'a piece');
}

/** D2: prepared Plans belong to the viewing seat, never the other seat's list. */
export function myPreparedPlans(state: AnyState, seat: Viewer): any[] {
  if (seat === 'observer') return [];
  return state?.players?.[seat]?.preparedPlans ?? [];
}

export function planKey(p: any): string { return String(p.instanceId ?? p.cardId); }

export function planLabel(data: CardData, state: AnyState, p: any): string {
  const name = p.cardId && p.cardId !== 'hidden' ? cardName(data, p.cardId) : `prepared Plan #${p.marker}`;
  const where = p.mode === 'placed' && p.situationId ? ` at ${situationName(data, state, p.situationId)}` : p.mode === 'unbound' ? ' (unbound)' : '';
  return `${name}${where}`;
}

/** D3: one resolved Situation drives both the Intel picker value and its item list. */
export function resolveSituationId(state: AnyState, ...candidates: (string | undefined | null)[]): string {
  const live = liveSituations(state);
  for (const c of candidates) if (c && live.some((s) => s.id === c)) return c;
  return live[0]?.id ?? '';
}

/**
 * Face-down items at a Situation that the Troupe could reveal (Intel, Reconnoitre reveal,
 * reveal effects): face-down pieces it does not control and unknown World prepared Plans there.
 */
export function faceDownItemsAt(state: AnyState, sitId: string, viewer: Viewer = 'troupe'): { id: string; name: string }[] {
  const sit = state?.situations?.find((s: any) => s.id === sitId);
  if (!sit) return [];
  const pieces = zonePieces(sit)
    .filter((r: any) => r.face === 'down' && r.controller !== viewer)
    .map((r: any) => ({ id: String(r.id), name: `face-down ${r.kind ?? 'piece'}${r.rulesName && r.rulesName !== 'Hidden' ? ` (${r.rulesName})` : ''}` }));
  const otherSeat = viewer === 'world' ? 'troupe' : 'world';
  const plans = (state.players?.[otherSeat]?.preparedPlans ?? [])
    .filter((p: any) => p.mode === 'placed' && p.situationId === sit.id && !p.knownIdentity)
    .map((p: any) => ({ id: planKey(p), name: `prepared Plan #${p.marker}` }));
  return [...pieces, ...plans];
}

/** Intel targets also include the Troupe's own unknown placed Plans (engine handleSpendIntel). */
export function intelItemsAt(data: CardData, state: AnyState, sitId: string): { id: string; name: string }[] {
  const own = (state?.players?.troupe?.preparedPlans ?? [])
    .filter((p: any) => p.mode === 'placed' && p.situationId === sitId && !p.knownIdentity)
    .map((p: any) => ({ id: planKey(p), name: `your ${planLabel(data, state, p)}` }));
  return [...faceDownItemsAt(state, sitId, 'troupe'), ...own];
}

/** D1: World specialists, grogs and attached permanents at any live Situation. */
export function dispersableTargets(data: CardData, state: AnyState): { situationId: string; label: string; items: { id: string; name: string }[] }[] {
  return liveSituations(state).map((sit) => ({
    situationId: sit.id,
    label: situationLabel(data, state, sit),
    items: [
      ...sit.zone.support.filter((r: any) => r.controller === 'world' && (r.kind === 'specialist' || r.kind === 'grog' || r.kind === 'attachedPermanent')),
      ...(sit.attached ?? []).filter((r: any) => r.controller === 'world'),
    ].map((r: any) => ({ id: String(r.id), name: pieceName(r) })),
  })).filter((g) => g.items.length > 0);
}

/** Recruit needs a live Situation whose zone holds a World holding and has a free support place (manual :436). */
export function recruitSituations(state: AnyState): any[] {
  return liveSituations(state).filter((s) => s.zone.holding?.controller === 'world' && s.zone.support.length < 4);
}

/** The sixteen standing World specialist profiles (module-only profiles excluded). */
export function recruitProfiles(data: CardData): any[] {
  return data.cards.filter((c: any) => c.family === 'specialist' && c.countsToward !== 'moduleOnly' && !c.moduleOnly);
}

/** Host candidates for an attached permanent from hand, from its printed host line. */
export function attachmentHosts(data: CardData, state: AnyState, card: any): { id: string; name: string }[] {
  const hostText = String(card?.host ?? '');
  if (hostText.includes('Situation')) return liveSituations(state).map((s) => ({ id: s.id, name: situationLabel(data, state, s) }));
  return liveSituations(state).flatMap((s) => zonePieces(s)
    .filter((r: any) => r.face === 'up' && r.kind !== 'holding')
    .map((r: any) => ({ id: String(r.id), name: `${pieceName(r)} at ${situationName(data, state, s.id)}` })));
}

export function emptyHoldingZones(state: AnyState): any[] {
  return liveSituations(state).filter((s) => !s.zone.holding);
}

export function emptyPowerSlots(state: AnyState): any[] {
  return liveSituations(state).filter((s) => !s.zone.powerSlot);
}

/** Legal-looking destinations for a reserved permanent at recovery. */
export function reserveDestinations(state: AnyState, piece: any): any[] {
  return liveSituations(state).filter((s) => {
    if (piece.kind === 'power') return !s.zone.powerSlot;
    if (piece.kind === 'holding') return !s.zone.holding;
    if (piece.kind === 'specialist' || piece.kind === 'grog') return s.zone.support.length < 4;
    return false;
  });
}

/**
 * World reward placement: each reward goes to a distinct free live zone; the reserve is allowed
 * only for rewards beyond the number of free zones (engine handleAftermathChoice).
 */
export function worldRewardProblem(state: AnyState, rewards: string[], placements: (string | null | undefined)[]): string | null {
  if (placements.length !== rewards.length || placements.some((p) => p === undefined)) return 'Choose a destination for every reward.';
  const free = emptyHoldingZones(state).map((s) => s.id);
  const zones = placements.filter((p): p is string => typeof p === 'string');
  if (new Set(zones).size !== zones.length) return 'Two rewards cannot share a zone.';
  if (zones.some((z) => !free.includes(z))) return 'A chosen zone is no longer free.';
  const toReserve = placements.filter((p) => p === null).length;
  if (toReserve > Math.max(0, rewards.length - free.length)) return 'Use every free live zone before the reserve.';
  return null;
}

/** D5: step 3 Reply sources — prepared Plans at the active Situation plus Reply cards in hand. */
export function attemptReplyOptions(data: CardData, state: AnyState): { value: string; label: string; cardId: string }[] {
  const attempt = state?.pending?.attempt;
  if (!attempt) return [];
  const plans = (state.players.troupe.preparedPlans ?? [])
    .filter((p: any) => p.mode === 'placed' && p.situationId === attempt.situationId && data.byId[p.cardId]?.window?.kind === 'reply')
    .map((p: any) => ({ value: planKey(p), label: `prepared: ${cardName(data, p.cardId)}`, cardId: String(p.cardId) }));
  const hand = (state.players.troupe.hand ?? [])
    .filter((c: string) => data.byId[c]?.window?.kind === 'reply')
    .filter((c: string, i: number, all: string[]) => all.indexOf(c) === i)
    .map((c: string) => ({ value: c, label: `hand: ${cardName(data, c)} (${Number(data.byId[c]?.cost ?? 0)} Supplies)`, cardId: c }));
  return [...plans, ...hand];
}

/** Night Regroup/Reconnoitre Reply sources (window text names the action). */
export function nightActionReplyOptions(data: CardData, state: AnyState): { value: string; label: string; cardId: string }[] {
  const na = state?.pending?.nightAction;
  if (!na) return [];
  const matches = (cardId: string) => { const w = data.byId[cardId]?.window; return w?.kind === 'reply' && String(w.text ?? '').toLowerCase().includes(na.kind); };
  const plans = (state.players.troupe.preparedPlans ?? []).filter((p: any) => matches(p.cardId))
    .map((p: any) => ({ value: planKey(p), label: `prepared: ${cardName(data, p.cardId)}`, cardId: String(p.cardId) }));
  const hand = (state.players.troupe.hand ?? []).filter((c: string, i: number, all: string[]) => matches(c) && all.indexOf(c) === i)
    .map((c: string) => ({ value: c, label: `hand: ${cardName(data, c)} (${Number(data.byId[c]?.cost ?? 0)} Supplies)`, cardId: c }));
  return [...plans, ...hand];
}

/** Capabilities a source card prints (for capability pickers). */
export function printedCapabilities(data: CardData, definitionId: string | undefined): string[] {
  const caps = (data.byId[definitionId ?? '']?.capabilities ?? []) as any[];
  return caps.map((c) => String(c.capability));
}

/** Choices a Day-only Plan needs, derived from its behaviour primitives. */
export interface DayPlanNeeds {
  holdingNames?: string[];
  holdingZone?: boolean;
  mode?: boolean;
  enhanceHolding?: boolean;
  enhanceCapabilities?: string[];
  discardCount?: number;
  revealCount?: number;
  movePower?: boolean;
  movePlan?: boolean;
}

export function dayPlanNeeds(card: any): DayPlanNeeds {
  const prims = (card?.behaviour?.primitives ?? []) as any[];
  const needs: DayPlanNeeds = {};
  const create = prims.find((p) => p.type === 'createHolding');
  const enhance = prims.find((p) => p.type === 'enhanceHolding');
  const gain = prims.find((p) => p.type === 'gainHolding');
  if (create) {
    if (Array.isArray(create.choice)) needs.holdingNames = create.choice.map(String);
    if (create.destination !== 'covenant') needs.holdingZone = true;
  }
  if (gain && Array.isArray(gain.choice)) needs.holdingNames = gain.choice.map(String);
  if (create && enhance) needs.mode = true;
  if (enhance) {
    const caps = new Set<string>();
    for (const o of enhance.options ?? []) {
      const cap = String(o.capability ?? '');
      if (cap.startsWith('choice')) for (const c of cap.replace(/^choice/, '').split('Or')) { if (c) caps.add(c.toLowerCase()); }
      else if (cap) caps.add(cap);
    }
    needs.enhanceCapabilities = [...caps];
    if (!create) needs.enhanceHolding = true;
  }
  const discard = prims.find((p) => p.type === 'discardCards');
  if (discard) needs.discardCount = Number(discard.count ?? 1);
  const reveal = prims.find((p) => p.type === 'reveal');
  if (reveal) needs.revealCount = Number(reveal.count ?? 1);
  if (prims.some((p) => p.type === 'movePower')) needs.movePower = true;
  if (prims.some((p) => p.type === 'movePreparedPlan')) needs.movePlan = true;
  return needs;
}

/** Requirement clauses of the active route at the current stage (for clause pickers). */
export function routeCapabilities(data: CardData, state: AnyState): string[] {
  const attempt = state?.pending?.attempt;
  if (attempt?.requirements?.length) return [...new Set<string>(attempt.requirements.map((c: any) => String(c.capability)))];
  const sit = state?.situations?.find((s: any) => s.id === (attempt?.situationId ?? state?.night?.targetSituationId));
  const def: any = sit ? data.byId[sit.definitionId] : undefined;
  const panel = def?.positions?.[sit.position - 1];
  const stage = attempt?.stage ?? state?.night?.stage ?? 'approach';
  const caps = panel?.routes?.[stage]?.[attempt?.routeId ?? 'A']?.capabilities;
  return Array.isArray(caps) ? caps.map((c: any) => String(c.capability)) : [...CAPS];
}

/** Keywords a Situation's current panel gives it (cumulative grant/remove up to its position). */
export function situationKeywords(data: CardData, sit: any): Set<string> {
  const out = new Set<string>();
  const def: any = sit ? data.byId[sit.definitionId] : undefined;
  if (!def) return out;
  const labels = ['I', 'II', 'III', 'IV', 'V'];
  for (let pos = 1; pos <= Number(sit.position ?? 0); pos++) {
    let effect: any = def.positions?.[pos - 1]?.panelEffect;
    if (!effect || effect.sameAs) {
      const target = effect?.sameAs ?? labels[pos - 1];
      const fromDef = (def.panelEffects ?? []).find((e: any) => e.position === target);
      effect = fromDef?.sameAs ? (def.panelEffects ?? []).find((e: any) => e.position === fromDef.sameAs) : (fromDef ?? effect);
    }
    if (!effect) continue;
    if (effect.removesKeyword) out.delete(String(effect.removesKeyword));
    if (effect.grantsKeyword) out.add(String(effect.grantsKeyword));
  }
  return out;
}

/** Positive capabilities a carried tool or covenant grog can contribute (for target pickers). */
export function carriedSourceCapabilities(data: CardData, piece: any): string[] {
  if (piece?.kind === 'grog' || Array.isArray(piece?.capabilities)) {
    const caps = (piece.capabilities?.length ? piece.capabilities : (data.byId[piece.definitionId]?.grogProfile?.options ?? [])) as any[];
    return caps.filter((c) => Number(c.level ?? 1) > 0).map((c) => String(c.capability));
  }
  const prims = (data.byId[piece?.definitionId]?.behaviour?.primitives ?? []) as any[];
  return prims.filter((p) => p.type === 'toolProfile').flatMap((p) => (p.contribution ?? []) as any[]).filter((c) => Number(c.level ?? 1) > 0).map((c) => String(c.capability));
}

/** Carried, unused tools/grogs with a positive capability matching the active route. */
export function carriedMatchingSources(data: CardData, state: AnyState): { id: string; name: string }[] {
  const reqs = new Set(routeCapabilities(data, state));
  const carried: string[] = state?.night?.carried ?? [];
  const pool = [...(state?.equipment ?? []), ...(state?.covenant?.grogs ?? [])];
  return pool
    .filter((p: any) => carried.includes(p.id) && !p.used && carriedSourceCapabilities(data, p).some((c) => reqs.has(c)))
    .map((p: any) => ({ id: p.id, name: p.rulesName || cardName(data, p.definitionId) }));
}
