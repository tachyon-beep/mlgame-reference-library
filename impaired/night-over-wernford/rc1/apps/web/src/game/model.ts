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
  if (hostText.includes('Situation')) {
    let sits = liveSituations(state);
    // Standing Arrangements: "a live Situation of the Failing Market, or any live Situation if none is live".
    if (card?.rulesName === 'Standing Arrangements' || card?.id === 'standing-arrangements') {
      const market = sits.filter((s) => data.byId[s.definitionId]?.district?.factionId === 'failing-market');
      if (market.length) sits = market;
    }
    return sits.map((s) => ({ id: s.id, name: situationLabel(data, state, s) }));
  }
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
  gainsCovenantHolding?: boolean;
  createHoldingName?: string;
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
    else { needs.gainsCovenantHolding = true; needs.createHoldingName = create.holdingName; }
  }
  if (gain && Array.isArray(gain.choice)) { needs.holdingNames = gain.choice.map(String); needs.gainsCovenantHolding = true; }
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
  if (attempt?.kind === 'anchor') {
    // An anchor's clauses are its declared grog pair or the target's printed anchor.
    if (attempt.anchorPair) return [String(attempt.anchorPair.a), String(attempt.anchorPair.b)];
    const target = (state?.situations ?? []).flatMap(zonePieces).find((r: any) => r.id === attempt.anchorTargetId);
    const anchor = (target ? data.byId[target.definitionId]?.anchor : undefined) as any[] | undefined;
    if (Array.isArray(anchor)) return [...new Set(anchor.map((c) => String(c.capability)))];
  }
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
export function carriedSourceCapabilities(data: CardData, piece: any, state?: AnyState): string[] {
  if (piece?.kind === 'grog' || Array.isArray(piece?.capabilities)) {
    const caps = (piece.capabilities?.length ? piece.capabilities : (data.byId[piece.definitionId]?.grogProfile?.options ?? [])) as any[];
    const holdings = [...(state?.covenant?.holdings ?? []), ...liveSituations(state).flatMap((s) => s.zone.holding ? [s.zone.holding] : [])];
    const upgrades = holdings.filter((h) => h.controller === piece.controller && h.definitionId === piece.definitionId).flatMap((h) => h.upgrades ?? []);
    return [...new Set([...caps, ...upgrades].filter((c) => Number(c.level ?? 1) > 0).map((c) => String(c.capability)))];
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
    .filter((p: any) => carried.includes(p.id) && !p.used && carriedSourceCapabilities(data, p, state).some((c) => reqs.has(c)))
    .map((p: any) => ({ id: p.id, name: p.rulesName || cardName(data, p.definitionId) }));
}

/** A holding's current capability profile: printed fixed grog options plus earlier upgrades. */
export function holdingProfile(data: CardData, ref: any): Map<string, number> {
  const profile = new Map<string, number>();
  for (const c of ((data.byId[ref?.definitionId]?.grogProfile?.options ?? []) as any[])) profile.set(String(c.capability), Number(c.level ?? 1));
  for (const u of (ref?.upgrades ?? []) as any[]) profile.set(String(u.capability), Math.max(profile.get(String(u.capability)) ?? 0, Number(u.level)));
  return profile;
}

const enhanceChoices = (cap: string): string[] => cap.startsWith('choice') ? cap.replace(/^choice/, '').replace(/Or/g, ',').split(',').map((x) => x.toLowerCase()).filter(Boolean) : [cap];

/**
 * True when at least one printed enhancement option could apply to this holding (mirrors the
 * engine's Enhance checks): an `addAlternative` needs a capability the profile does not list yet;
 * a raise needs a listed capability at an eligible `from` level. No printed options → no filter.
 */
export function enhanceableBy(data: CardData, ref: any, options: any[] | undefined): boolean {
  if (!Array.isArray(options) || options.length === 0) return true;
  const profile = holdingProfile(data, ref);
  return options.some((o) => enhanceChoices(String(o.capability)).some((cap) => {
    const current = profile.get(cap);
    if (o.op === 'addAlternative') return current === undefined;
    const from = Array.isArray(o.from) ? (o.from as number[]) : undefined;
    return current !== undefined && (!from || from.includes(current));
  }));
}

/**
 * Enhance targets: the engine lets a Day Plan enhance either controller's holding by instance id
 * (C2-6), so both seats' holdings are offered, labelled by controller. A printed holding name on
 * the primitive (anything but "anyHolding") narrows the list.
 */
export function enhanceTargets(data: CardData, state: AnyState, card: any, viewer: Viewer): { id: string; name: string }[] {
  const prim = ((card?.behaviour?.primitives ?? []) as any[]).find((p) => p.type === 'enhanceHolding');
  const required = prim?.holdingName && prim.holdingName !== 'anyHolding' ? String(prim.holdingName) : undefined;
  const pool: { ref: any; where: string }[] = [
    ...(state?.covenant?.holdings ?? []).map((ref: any) => ({ ref, where: 'covenant' })),
    ...liveSituations(state).flatMap((s) => s.zone.holding ? [{ ref: s.zone.holding, where: situationName(data, state, s.id) }] : []),
  ];
  return pool
    .filter(({ ref }) => !required || ref.rulesName === required)
    .filter(({ ref }) => enhanceableBy(data, ref, prim?.options))
    .map(({ ref, where }) => {
      const owner = ref.controller === viewer ? 'yours' : ref.controller === 'troupe' ? 'Troupe' : ref.controller === 'world' ? 'World' : 'unknown';
      return { id: String(ref.id), name: `${ref.rulesName ?? 'holding'} (${owner}, ${where})` };
    });
}

/**
 * Stun targets (manual ch. 5, C3-7): a committed non-leader with available effort, or an unused
 * carried tool / carried Troupe grog, offering a positive capability matching the declared route.
 */
export function stunTargets(data: CardData, state: AnyState): { id: string; name: string }[] {
  const attempt = state?.pending?.attempt;
  const reqs = new Set(routeCapabilities(data, state));
  const people = (state?.night?.party ?? [])
    .map((id: string) => (state.players?.troupe?.creatures ?? []).find((c: any) => c.id === id))
    .filter((c: any) => c && c.id !== attempt?.leaderId && (c.effort ?? 0) >= 1 && !c.stunned && printedCapabilities(data, c.definitionId).some((x) => reqs.has(x)))
    .map((c: any) => ({ id: String(c.id), name: `${c.rulesName} (person)` }));
  const carried: string[] = state?.night?.carried ?? [];
  const items = [...(state?.equipment ?? []), ...(state?.covenant?.grogs ?? [])]
    .filter((p: any) => carried.includes(p.id) && !p.used && !p.stunned && carriedSourceCapabilities(data, p, state).some((c) => reqs.has(c)))
    .map((p: any) => ({ id: String(p.id), name: `${p.rulesName || cardName(data, p.definitionId)} (carried ${p.kind === 'grog' ? 'grog' : 'tool'})` }));
  return [...people, ...items];
}

/**
 * External-slot sources at allocation: the engine's own list (`AllocateSources` input.externals)
 * when present, otherwise only the Night's carried, unused tools/grogs (never uncarried equipment)
 * plus a surviving Reply Plan.
 */
export function allocationExternals(data: CardData, state: AnyState, input?: { externals?: string[] }): { id: string; name: string; reply: boolean }[] {
  const attempt = state?.pending?.attempt;
  const replyId = attempt?.reply?.planId as string | undefined;
  const pool = [...(state?.equipment ?? []), ...(state?.covenant?.grogs ?? [])];
  const carried: string[] = state?.night?.carried ?? [];
  const ids: string[] = Array.isArray(input?.externals)
    ? input!.externals!.map(String)
    : [...pool.filter((p: any) => carried.includes(p.id) && !p.used).map((p: any) => String(p.id)), ...(replyId && attempt?.reply?.mode !== 'cancel' && !attempt?.reply?.cancelled ? [replyId] : [])];
  return ids.map((id) => {
    const piece = pool.find((p: any) => p.id === id);
    if (piece) return { id, name: piece.rulesName || cardName(data, piece.definitionId), reply: false };
    return { id, name: `Reply Plan: ${cardName(data, id)}`, reply: true };
  });
}

/** Label for a face-down power deployed from hand: the owner's projection may carry its identity. */
export function faceDownPowerLabel(data: CardData, piece: any): string {
  const def = piece?.definitionId && piece.definitionId !== 'hidden' ? piece.definitionId : undefined;
  return def ? `A face-down power (${cardName(data, def)})` : 'A face-down power';
}

/** A Night person-picker entry: id, label and whether the person is committed (party) or home. */
export type NightPerson = { id: string; name: string; where: 'party' | 'home' };

function nightCreature(c: any, party: string[]): NightPerson {
  const where = party.includes(c.id) ? 'party' : 'home';
  return { id: String(c.id), name: `${c.rulesName} (${where}, effort ${c.effort ?? 0}${c.stunned ? ', Stunned' : ''})`, where };
}

/** Committed persons, in party order (manual ch. 4: Regroup and Withdraw name a committed person). */
export function nightCommittedPeople(state: AnyState): NightPerson[] {
  const party: string[] = state?.night?.party ?? [];
  const creatures: any[] = state?.players?.troupe?.creatures ?? [];
  return party.map((id) => creatures.find((c) => c.id === id)).filter(Boolean).map((c) => nightCreature(c, party));
}

/** Challenge / Work an anchor leaders: committed, not Stunned, with available effort (mirrors the engine). */
export function nightLeaders(state: AnyState): NightPerson[] {
  const creatures: any[] = state?.players?.troupe?.creatures ?? [];
  return nightCommittedPeople(state).filter((p) => { const c = creatures.find((x) => x.id === p.id); return (c?.effort ?? 0) >= 1 && !c?.stunned; });
}

/**
 * Night Reconnoitre: one committed **or home** person with available effort who is not Stunned
 * (manual ch. 4 "At Night, a home crew member can only Reconnoitre"; ch. 9; Stunned cannot spend effort).
 * Committed persons first, then home crew.
 */
export function reconnoitrePeople(state: AnyState): NightPerson[] {
  const party: string[] = state?.night?.party ?? [];
  const eligible = (state?.players?.troupe?.creatures ?? []).filter((c: any) => (c.effort ?? 0) >= 1 && !c.stunned).map((c: any) => nightCreature(c, party));
  return [...eligible.filter((p: NightPerson) => p.where === 'party'), ...eligible.filter((p: NightPerson) => p.where === 'home')];
}
