/**
 * Seeded random bot shared by the play-driven suites (hidden-information sweep, legalCommands
 * property test). `candidates` proposes plausible commands for every seat that may act; callers
 * try them through `reduce` and keep the first accepted one.
 */
import { CardDatabase } from '@rc1/data';
import type { Command, GameState, PermanentRef, Seat } from '@rc1/engine';

const db = CardDatabase.load();
const SEATS: Seat[] = ['troupe', 'world'];

export function rng(seed: number) {
  let x = seed >>> 0 || 1;
  return () => { x ^= x << 13; x >>>= 0; x ^= x >>> 17; x ^= x << 5; x >>>= 0; return x / 0x100000000; };
}
export function shuffle<T>(rand: () => number, items: T[]): T[] {
  const a = [...items];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [a[i], a[j]] = [a[j]!, a[i]!]; }
  return a;
}
export const pick = <T,>(rand: () => number, items: T[]): T | undefined => items.length ? items[Math.floor(rand() * items.length)] : undefined;
export const CAPS = ['lockwork', 'stealth', 'influence', 'force', 'lore', 'magic'];
export type Cand = { seat: Seat; command: Command };

export function liveSits(s: GameState) { return s.situations.filter((x) => x.live); }
export function worldPieces(s: GameState): PermanentRef[] {
  return liveSits(s).flatMap((x) => [...(x.zone.powerSlot ? [x.zone.powerSlot] : []), ...x.zone.support]);
}
export function faceDownAt(s: GameState, sitId: string): string[] {
  const sit = s.situations.find((x) => x.id === sitId);
  if (!sit) return [];
  const items = [...(sit.zone.powerSlot ? [sit.zone.powerSlot] : []), ...sit.zone.support].filter((r) => r.face === 'down').map((r) => r.id);
  for (const seat of SEATS) for (const p of s.players[seat].preparedPlans) if (p.situationId === sitId && !p.knownIdentity) items.push(p.instanceId ?? p.cardId);
  return items;
}
function genericChoices(rand: () => number, s: GameState): Record<string, unknown> {
  const sits = liveSits(s).map((x) => x.id);
  const plans = SEATS.flatMap((seat) => s.players[seat].preparedPlans.map((p) => p.instanceId ?? p.cardId));
  const pieces = worldPieces(s).map((r) => r.id);
  const powers = worldPieces(s).filter((r) => r.kind === 'power').map((r) => r.id);
  const party = s.night?.party ?? s.players.troupe.creatures.map((c) => c.id);
  return {
    planId: pick(rand, plans), situationId: pick(rand, sits), powerId: pick(rand, powers), pieceId: pick(rand, pieces),
    targetId: pick(rand, [...pieces, ...party]), itemId: pick(rand, pieces), capability: pick(rand, CAPS),
    firstCapability: pick(rand, CAPS), secondCapability: pick(rand, CAPS), replaceCapability: pick(rand, CAPS), newCapability: pick(rand, CAPS),
    destinationSituationId: pick(rand, sits),
  };
}

export function candidates(rand: () => number, s: GameState): Cand[] {
  const out: Cand[] = [];
  const sits = liveSits(s);
  const phase = s.phase;
  if (phase.kind === 'setup') {
    const left = s.pending.setup?.placementsLeft ?? 0;
    const specs = db.cardsByFamily('specialist');
    if (left > 0) for (let i = 0; i < 4; i++) out.push({ seat: 'world', command: { type: 'PlaceOpeningSpecialist', situationId: pick(rand, sits)!.id, profileId: pick(rand, specs)!.id, face: rand() < 0.8 ? 'down' : 'up' } });
    out.push({ seat: 'world', command: { type: 'FinishOpeningPlacement' } });
    return out;
  }
  if (phase.kind === 'day' && s.activeSeat) {
    const seat = s.activeSeat; const p = s.players[seat];
    const day = (action: any): Cand => ({ seat, command: { type: 'DayAction', action } });
    const own = p.creatures;
    for (let i = 0; i < 3; i++) {
      const sit = pick(rand, sits)!; const handCard = pick(rand, p.hand);
      if (handCard) {
        out.push(day({ kind: 'PreparePlan', cardId: handCard, situationId: sit.id }));
        out.push(day({ kind: 'PlayDayPlan', cardId: handCard, choices: genericChoices(rand, s) }));
        out.push(day({ kind: 'DeployCard', cardId: handCard, situationId: sit.id, targetId: pick(rand, worldPieces(s).map((r) => r.id)) }));
      }
      const creature = pick(rand, own);
      if (creature) {
        const fd = faceDownAt(s, sit.id);
        out.push(day({ kind: 'Reconnoitre', creatureId: creature.id, situationId: sit.id, mode: fd.length && rand() < 0.6 ? 'reveal' : 'intel', itemId: pick(rand, fd) }));
        out.push(day({ kind: 'Disperse', creatureId: creature.id, targetId: pick(rand, worldPieces(s).map((r) => r.id)) ?? '' }));
        out.push(day({ kind: 'Rest', creatureId: creature.id }));
      }
      const piece = pick(rand, worldPieces(s).concat(s.reserve));
      if (piece) out.push(day({ kind: 'RelocatePiece', pieceId: piece.id, destinationSituationId: sit.id }));
      out.push(day({ kind: 'RecruitSpecialist', situationId: sit.id, profileId: pick(rand, db.cardsByFamily('specialist'))!.id, faceDown: rand() < 0.8 }));
      if (seat === 'troupe') { const fd = faceDownAt(s, sit.id); if (fd.length) out.push({ seat, command: { type: 'SpendIntel', situationId: sit.id, itemId: pick(rand, fd)! } }); }
      const plan = pick(rand, p.preparedPlans);
      if (plan && rand() < 0.2) out.push(day({ kind: 'ReclaimPlan', planId: plan.instanceId ?? plan.cardId }));
    }
    out.push(day({ kind: 'GainSupplies' }));
    if (s.queue.length) out.push(day({ kind: 'IntroduceSituation', queueCardId: s.queue[0]! }));
    // Day-only Plans in hand are played eagerly (they move/reveal hidden material, e.g. Transfer Preparations).
    const dayPlans: Cand[] = [];
    for (const id of p.hand) if (['dayOnly', 'dayAction'].includes(String((db.getCard(id).window as any)?.kind))) for (let i = 0; i < 6; i++) dayPlans.push(day({ kind: 'PlayDayPlan', cardId: id, choices: genericChoices(rand, s) }));
    // Drawing often enough that both seats exceed 7 cards at Dusk (simultaneous hidden discards).
    const shuffled = [...(rand() < 0.6 ? dayPlans : []), ...(rand() < 0.4 ? [day({ kind: 'DrawCard' }), ...shuffle(rand, out)] : shuffle(rand, [...out, day({ kind: 'DrawCard' })]))];
    return rand() < 0.15 ? [{ seat, command: { type: 'Pass' } }, ...shuffled] : [...shuffled, { seat, command: { type: 'Pass' } }];
  }
  if (phase.kind === 'dusk') {
    if (phase.stage === 'discard') {
      for (const seat of SEATS) {
        const hand = s.players[seat].hand;
        if (hand.length > 7 && !s.pending.dusk?.submitted[seat]) out.push({ seat, command: { type: 'SubmitDiscards', cardIds: shuffle(rand, hand).slice(0, hand.length - 7) } });
      }
      return shuffle(rand, out);
    }
    const crew = s.players.troupe.creatures.filter((c) => (c as any).effort === undefined || ((c as any).effort ?? 0) > 0);
    const withHidden = sits.filter((x) => x.zone.support.some((r) => r.face === 'down') || x.zone.powerSlot?.face === 'down');
    for (let i = 0; i < 6; i++) {
      // Favour targets holding face-down creatures so hidden sources get activated at Night.
      const sit = withHidden.length && rand() < 0.7 ? pick(rand, withHidden) : pick(rand, sits);
      if (!sit) break;
      const fd = faceDownAt(s, sit.id);
      if (fd.length && rand() < 0.3) out.push({ seat: 'troupe', command: { type: 'SpendIntel', situationId: sit.id, itemId: pick(rand, fd)! } });
      const party = shuffle(rand, crew).slice(0, 1 + Math.floor(rand() * 3)).map((c) => c.id);
      out.push({ seat: 'troupe', command: { type: 'CommitEndeavour', situationId: sit.id, party, carried: shuffle(rand, s.equipment.map((e) => e.id)).slice(0, Math.floor(rand() * 3)) } });
    }
    out.push({ seat: 'troupe', command: { type: 'DeclineEndeavour' } });
    return out;
  }
  if (phase.kind === 'night' && s.night) {
    const a = s.pending.attempt;
    const party = s.night.party;
    if (s.pending.nightAction && !a) {
      for (const plan of s.players.troupe.preparedPlans) out.push({ seat: 'troupe', command: { type: 'InvokeReply', planId: plan.instanceId ?? plan.cardId, targetId: pick(rand, party) } });
      return [...shuffle(rand, out), { seat: 'troupe', command: { type: 'DeclineReply' } }];
    }
    if (!a) {
      for (let i = 0; i < 4; i++) {
        const leader = pick(rand, party)!;
        out.push({ seat: 'troupe', command: { type: 'NightAction', action: { kind: 'Challenge', route: rand() < 0.5 ? 'A' : 'B', leaderId: leader } } });
        const fd = faceDownAt(s, s.night.targetSituationId);
        if (rand() < 0.3) out.push({ seat: 'troupe', command: { type: 'NightAction', action: { kind: 'Reconnoitre', personId: leader, mode: fd.length ? 'reveal' : 'intel', itemId: pick(rand, fd) } } });
        if (rand() < 0.2) out.push({ seat: 'troupe', command: { type: 'NightAction', action: { kind: 'Regroup', personId: leader } } });
        const target = pick(rand, worldPieces(s).filter((r) => r.face === 'up' && r.assignedTo === s.night!.targetSituationId));
        if (target && rand() < 0.3) out.push({ seat: 'troupe', command: { type: 'NightAction', action: { kind: 'WorkAnchor', targetId: target.id, leaderId: leader, grogPair: { a: pick(rand, CAPS)!, b: pick(rand, CAPS)! } } } });
      }
      const shuffled = shuffle(rand, out);
      return [...shuffled, { seat: 'troupe', command: { type: 'NightAction', action: { kind: 'Withdraw', personId: party[0] } } }];
    }
    const sit = s.situations.find((x) => x.id === a.situationId);
    if (a.step === '1b') {
      const fd = sit ? faceDownAt(s, sit.id) : [];
      if (fd.length && rand() < 0.4) out.push({ seat: 'troupe', command: { type: 'SpendIntel', situationId: sit!.id, itemId: pick(rand, fd)! } });
      out.push({ seat: 'troupe', command: { type: 'FinishStep1bIntel' } });
      return out;
    }
    if (a.step === 2) {
      const reqCaps = (a.requirements ?? []).map((c) => c.capability);
      const choicesFor = (): Record<string, unknown> => ({ ...genericChoices(rand, s), capability: pick(rand, reqCaps.length ? reqCaps : CAPS), targetId: pick(rand, party), replaceCapability: pick(rand, reqCaps), firstCapability: reqCaps[0], secondCapability: reqCaps[1] });
      const sources: { kind: any; id: string }[] = [];
      if (sit?.zone.powerSlot) sources.push({ kind: 'power', id: sit.zone.powerSlot.id });
      for (const r of sit?.zone.support ?? []) sources.push({ kind: r.kind === 'grog' ? 'worldGrog' : 'specialist', id: r.id });
      for (const p of s.players.world.preparedPlans) sources.push({ kind: 'preparedPlan', id: p.instanceId ?? p.cardId });
      for (const c of s.players.world.hand) sources.push({ kind: 'handPlan', id: c });
      sources.push({ kind: 'complicate', id: 'complicate' });
      const hiddenSrc = new Set([...(sit?.zone.support ?? []), ...(sit?.zone.powerSlot ? [sit.zone.powerSlot] : [])].filter((r) => r.face === 'down').map((r) => r.id));
      const first: Cand[] = [];
      for (const src of sources) for (let i = 0; i < (hiddenSrc.has(src.id) ? 8 : 3); i++) (hiddenSrc.has(src.id) ? first : out).push({ seat: 'world', command: { type: 'DeclareIntervention', sourceKind: src.kind, sourceId: src.id, payment: rand() < 0.5 ? 'safe' : 'overdrive', choices: choicesFor() } });
      // Face-down sources are tried first: activating one must reveal it (C1-2).
      const shuffled = [...first, ...shuffle(rand, out)];
      return rand() < 0.25 ? [{ seat: 'world', command: { type: 'DeclineIntervention' } }, ...shuffled] : [...shuffled, { seat: 'world', command: { type: 'DeclineIntervention' } }];
    }
    if (a.step === '2b') return (a.intervention?.forcedOptions ?? []).map((o) => ({ seat: 'troupe' as Seat, command: { type: 'ResolveForcedChoice', option: o } as Command }));
    if (a.step === 3) {
      for (const p of s.players.troupe.preparedPlans) out.push({ seat: 'troupe', command: { type: 'InvokeReply', planId: p.instanceId ?? p.cardId, capability: pick(rand, CAPS), targetId: pick(rand, party) } });
      for (const c of s.players.troupe.hand) out.push({ seat: 'troupe', command: { type: 'InvokeReply', planId: c, capability: pick(rand, CAPS), targetId: pick(rand, party) } });
      return [...shuffle(rand, out), { seat: 'troupe', command: { type: 'DeclineReply' } }];
    }
    const leader = s.players.troupe.creatures.find((c) => c.id === a.leaderId);
    const caps = ((leader ? db.findCard((c) => c.id === leader.definitionId)?.capabilities : []) ?? []) as { capability: string }[];
    for (const c of caps) {
      out.push({ seat: 'troupe', command: { type: 'AllocateSources', leaderCapability: c.capability } });
      const assistant = pick(rand, party.filter((id) => id !== a.leaderId));
      if (assistant) out.push({ seat: 'troupe', command: { type: 'AllocateSources', leaderCapability: c.capability, assistantId: assistant, assistantCapability: pick(rand, CAPS) } });
    }
    out.push({ seat: 'troupe', command: { type: 'AllocateSources', leaderCapability: 'lore' } });
    // A leader may contribute nothing (DEC-ENGINE-26); also with a clause-answer Reply.
    out.push({ seat: 'troupe', command: { type: 'AllocateSources' } });
    for (const r of a.requirements ?? []) out.push({ seat: 'troupe', command: { type: 'AllocateSources', clauseAnswerCapability: r.capability } });
    for (const c of [...caps.map((x) => x.capability), 'lore']) out.push({ seat: 'troupe', command: { type: 'AllocateSources', leaderCapability: c, clauseAnswerCapability: pick(rand, (a.requirements ?? []).map((r) => r.capability).concat(CAPS)) } });
    out.push({ seat: 'troupe', command: { type: 'ConcedeOrFail', choice: rand() < 0.5 ? 'concede' : 'fail' } });
    out.push({ seat: 'troupe', command: { type: 'ConcedeOrFail', choice: 'fail' } });
    out.push({ seat: 'troupe', command: { type: 'ConcedeMatch' as any } }); // filtered below
    return shuffle(rand, out).filter((c) => c.command.type !== 'ConcedeMatch');
  }
  if (phase.kind === 'aftermath' && s.aftermath) {
    const am = s.aftermath; const d: any = am.decision;
    if (am.step === 1 && !d) {
      for (const p of worldPieces(s).filter((r) => r.kind === 'power')) out.push({ seat: 'world', command: { type: 'AftermathChoice', choice: { kind: 'discharge', powerId: p.id } } });
      return [...shuffle(rand, out).slice(0, rand() < 0.3 ? 1 : 0), { seat: 'world', command: { type: 'AftermathChoice', choice: { kind: 'endStep1' } } }];
    }
    if (!d) return [];
    if (d.kind === 'troupeReward') return [{ seat: 'troupe', command: { type: 'AftermathChoice', choice: { kind: 'troupeReward' } } }];
    if (d.kind === 'worldRewards') {
      const free = sits.filter((x) => !x.zone.holding);
      return [
        { seat: 'world', command: { type: 'AftermathChoice', choice: { kind: 'worldRewards', placements: d.rewards.map((definitionId: string, i: number) => ({ definitionId, situationId: free[i]?.id ?? null })) } } },
        { seat: 'world', command: { type: 'AftermathChoice', choice: { kind: 'worldRewards', placements: d.rewards.map((definitionId: string) => ({ definitionId, situationId: null })) } } },
      ];
    }
    if (d.kind === 'cap') {
      let bestSum = 0, best: string[] = [];
      for (let mask = 0; mask < 1 << d.candidates.length; mask++) {
        const chosen = d.candidates.filter((_: unknown, i: number) => mask & (1 << i));
        const sum = chosen.reduce((n: number, c: any) => n + c.amount, 0);
        if (sum <= d.cap && sum > bestSum) { bestSum = sum; best = chosen.map((c: any) => c.id); }
      }
      return [{ seat: 'world', command: { type: 'AftermathChoice', choice: { kind: 'cap', pointIds: best } } }];
    }
    if (d.kind === 'sacrifice') return [{ seat: 'world', command: { type: 'AftermathChoice', choice: { kind: 'sacrifice', situationIds: shuffle(rand, d.situations).slice(0, d.count) as string[] } } }];
    return [];
  }
  if (phase.kind === 'dawn') {
    if (phase.stage === 'refill' && s.queue.length) return shuffle(rand, s.queue.slice(0, 2)).map((q) => ({ seat: 'world' as Seat, command: { type: 'ChooseDawnRefill', queueCardId: q } as Command }));
    const rec = s.pending.recovery;
    if (phase.stage === 'recovery' && rec) {
      if (!rec.placed) {
        const cands: Cand[] = [];
        for (let i = 0; i < 3; i++) cands.push({ seat: 'world', command: { type: 'PlaceReservedPermanents', assignments: s.reserve.map((r) => ({ permanentId: r.id, situationId: rand() < 0.7 ? pick(rand, sits)?.id ?? null : null })) } });
        cands.push({ seat: 'world', command: { type: 'PlaceReservedPermanents', assignments: s.reserve.map((r) => ({ permanentId: r.id, situationId: null })) } });
        return cands;
      }
      for (const seat of SEATS) {
        if (rec.plans[seat] !== null) continue;
        const unbound = s.players[seat].preparedPlans.filter((p) => p.mode === 'unbound');
        out.push({ seat, command: { type: 'RecoveryPlanDestinations', assignments: unbound.map((p) => ({ planId: p.instanceId ?? p.cardId, situationId: rand() < 0.7 ? pick(rand, sits)?.id ?? null : null })) } });
        out.push({ seat, command: { type: 'RecoveryPlanDestinations', assignments: [] } });
      }
      return out;
    }
  }
  return out;
}

