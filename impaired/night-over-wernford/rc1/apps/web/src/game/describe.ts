/**
 * Event-log text. Each line is `<Event Title> — <sentence>`; ids are resolved to printed card,
 * Situation and piece names and are never shown raw. Unknown events fall back to their title
 * plus any plain (non-id) values, humanised (no camelCase codes).
 */
import { cardName, faceDownPowerLabel, pieceIndex, pieceName, situationName, type AnyState, type CardData } from './model.ts';

export interface DescribeContext { data: CardData; state: AnyState | null }

const SEAT: Record<string, string> = { troupe: 'Troupe', world: 'World' };
const ROMAN = ['0', 'I', 'II', 'III', 'IV', 'V'];
const ID_KEYS = new Set(['situationId', 'definitionId', 'cardId', 'queueCardId', 'planId', 'pieceId', 'tokenId', 'powerId', 'itemId', 'targetId', 'creatureId', 'personId', 'leaderId', 'hostId', 'holdingId', 'attachmentId', 'permanentId', 'sourceId', 'instanceId', 'grogId', 'gameId']);

export function titleOf(type: string): string {
  return String(type ?? '').replace(/([a-z])([A-Z])/g, '$1 $2');
}

/** Friendlier titles for event types whose raw name reads like code. */
const TITLE: Record<string, string> = {
  ArrivalCreated: 'Arrival',
  ArrivalResolved: 'Arrival',
  ArrivalSuppressed: 'Arrival Blocked',
  QueueCreated: 'Situation Queue',
  AsideSet: 'Cards Set Aside',
  SituationsDealt: 'Situations Dealt',
  GatehousePlaced: 'Gatehouse',
  SeedPowerPlaced: 'Seed Power',
  ResourcesSet: 'Starting Resources',
  DawnResolved: 'Dawn',
  CastRecorded: 'Cast',
  HoldPaid: 'Hold Paid',
  HoldRecorded: 'Hold',
  InterventionCancelledApplied: 'Intervention Cancelled',
  ContributionsSuppressed: 'Contributions Suppressed',
  EtherealPieceConsumed: 'Ethereal Piece Spent',
  EtherealPieceRemoved: 'Ethereal Piece Removed',
  SituationIncomeCapped: 'Situation Income Capped',
  PowerCopyReplaced: 'Power Replaced',
  TokenCeased: 'Token Removed',
};

/** camelCase / kebab code values as plain lower-case words ("musterPoint" → "muster point"). */
export function human(v: unknown): string {
  return String(v ?? '').replace(/([a-z0-9])([A-Z])/g, '$1 $2').replace(/[-_]+/g, ' ').toLowerCase().trim();
}

function cap(s: string): string { return s ? s[0]!.toUpperCase() + s.slice(1) : s; }

export function describeEventParts(e: any, ctx: DescribeContext): { title: string; sentence: string } {
  const type = String(e?.type ?? '');
  return { title: TITLE[type] ?? (titleOf(type) || 'Event'), sentence: sentenceText(e, ctx) };
}

/** Plain (non-id, non-object) payload values with humanised keys and code values: "mode quiet watch, count 2". */
function fallbackSentence(p: Record<string, unknown>): string {
  const bits: string[] = [];
  for (const [k, v] of Object.entries(p ?? {})) {
    if (ID_KEYS.has(k) || /Id$/.test(k) || v === null || v === undefined || typeof v === 'object') continue;
    bits.push(`${human(k)} ${typeof v === 'string' ? human(v) : v}`);
  }
  return bits.join(', ');
}

function sentenceText(e: any, ctx: DescribeContext): string {
  const s = sentenceFor(e, ctx);
  // Handled events are full sentences (capitalised); the fallback stays a plain value list.
  return s === fallbackSentence(e?.payload ?? {}) ? s : cap(s);
}

export function describeEvent(e: any, ctx: DescribeContext): string {
  const { title, sentence } = describeEventParts(e, ctx);
  return sentence ? `${title} — ${sentence}` : title;
}

function sentenceFor(e: any, ctx: DescribeContext): string {
  const p = e?.payload ?? {};
  const { data, state } = ctx;
  const pieces = state ? pieceIndex(state) : new Map<string, any>();
  const seat = (s: unknown) => SEAT[String(s)] ?? 'A player';
  const sit = (id: unknown) => situationName(data, state, id as string);
  const card = (id: unknown) => cardName(data, id as string);
  const piece = (id: unknown) => {
    const r = pieces.get(String(id));
    if (r) return pieceName(r);
    return p.rulesName && p.rulesName !== 'Hidden' ? String(p.rulesName) : p.definitionId && p.definitionId !== 'hidden' ? card(p.definitionId) : 'a piece';
  };
  const n = (v: unknown, word: string) => `${v ?? 'some'} ${word}${Number(v) === 1 ? '' : 's'}`;
  const known = (id: unknown) => typeof id === 'string' && id !== '' && id !== 'hidden';
  /** A named card when the payload carries its identity, otherwise a face-down description. */
  const named = (defId: unknown, hidden: string) => known(defId) ? card(defId) : hidden;
  /** Piece by instance id when visible, else its payload definition, else the fallback. */
  const thing = (id: unknown, defId: unknown, hidden: string) => {
    const r = pieces.get(String(id));
    if (r && !(r.face === 'down' && (r.definitionId === 'hidden' || r.rulesName === 'Hidden'))) return pieceName(r);
    return named(defId, hidden);
  };
  const pos = (v: unknown) => ROMAN[Number(v)] ?? String(v ?? '?');
  const at = (id: unknown) => (id ? ` at ${sit(id)}` : '');
  const clauses = (list: unknown) => Array.isArray(list) && list.length ? list.map((c: any) => `${human(c.capability)} ${c.level ?? ''}`.trim()).join(', ') : '';

  switch (e?.type) {
    case 'PhaseChanged': return `${cap(String(p.phase ?? ''))}${p.cycle ? `, cycle ${p.cycle}` : ''}${p.activeSeat ? `; ${seat(p.activeSeat)} acts first` : ''}.`;
    case 'TurnStarted': return `${seat(p.seat)} to act.`;
    case 'Passed': return `${seat(p.seat)} passed.`;
    case 'DayActionTaken': return `${seat(p.seat)} took the ${human(p.kind) || 'a'} action.`;
    case 'SuppliesGained': return `${seat(p.seat)} gained ${n(p.amount, 'Supply').replace('Supplys', 'Supplies')}${p.capped ? ' (capped at 12)' : ''}.`;
    case 'SuppliesSpent': return `${seat(p.seat)} spent ${n(p.amount, 'Supply').replace('Supplys', 'Supplies')}.`;
    case 'CardDrawn': return `${seat(p.seat)} drew a card.`;
    case 'CardDiscarded': return `${seat(p.seat)} discarded ${card(p.definitionId)}.`;
    case 'CardsDiscarded': return `${seat(p.seat)} discarded ${n(p.count, 'card')}.`;
    case 'PlanPrepared': return `${seat(p.seat)} prepared Plan #${p.marker} at ${sit(p.situationId)}.`;
    case 'PlanReclaimed': return `${seat(p.seat)} reclaimed Plan #${p.marker}.`;
    case 'DayPlanPlayed': return `${seat(p.seat)} played ${card(p.cardId)}.`;
    case 'PowerDeployed': return p.definitionId && p.definitionId !== 'hidden'
      ? `${card(p.definitionId)} deployed at ${sit(p.situationId)}.`
      : `${faceDownPowerLabel(data, pieces.get(String(p.powerId)))} was deployed at ${sit(p.situationId)}.`;
    case 'ToolDeployed': return `${card(p.definitionId)} joins the covenant's equipment.`;
    case 'PermanentAttached': return `${card(p.definitionId)} attached to ${pieces.has(String(p.hostId)) ? piece(p.hostId) : sit(p.hostId)}.`;
    case 'GrogCreated': return `${seat(p.seat)} hired ${p.profile ?? 'a grog'}.`;
    case 'SpecialistPlaced':
    case 'SpecialistRecruited': return `${p.definitionId ? card(p.definitionId) : `A face-${p.face ?? 'down'} specialist`} at ${sit(p.situationId)}.`;
    case 'SituationSteered': return `${sit(p.situationId)} moved back from ${ROMAN[p.from] ?? p.from} to ${ROMAN[p.to] ?? p.to}.`;
    case 'SituationDrifted':
    case 'SituationMovedByBreak':
    case 'SituationMovedByEffect': return `${sit(p.situationId)} moved from ${ROMAN[p.from] ?? p.from} to ${ROMAN[p.to] ?? p.to}.`;
    case 'SituationIntroduced': return `${sit(p.situationId)} introduced.`;
    case 'SituationEntered': return `${sit(p.situationId)} entered at ${ROMAN[p.position] ?? p.position}.`;
    case 'SituationDeparted': return `${sit(p.situationId)} departed${p.reason ? ` (${titleOf(p.reason).toLowerCase()})` : ''}.`;
    case 'RefillChosen': return `World refilled with ${card(p.queueCardId)}.`;
    case 'RefillOffered': return `World chooses between ${(p.choices ?? []).map(card).join(' and ')}.`;
    case 'SealPlaced': return `Route ${p.route} sealed at ${titleOf(p.stage)} on ${sit(p.situationId)}.`;
    case 'IntelGained': return `Troupe holds ${n(p.intel, 'Intel')} at ${sit(p.situationId)}.`;
    case 'IntelSpent': return `Troupe spent Intel at ${sit(p.situationId)} (${p.remaining} left).`;
    case 'ItemRevealed': return p.itemId ? `${p.rulesName && p.rulesName !== 'Hidden' ? p.rulesName : piece(p.itemId)} revealed${p.situationId ? ` at ${sit(p.situationId)}` : ''}.` : `A prepared Plan's identity is now known${p.situationId ? ` at ${sit(p.situationId)}` : ''}.`;
    case 'PieceDispersed': return `${p.definitionId && p.definitionId !== 'hidden' ? card(p.definitionId) : 'A face-down piece'} dispersed.`;
    case 'PieceRelocated': return `${p.definitionId ? card(p.definitionId) : 'A face-down piece'} relocated to ${sit(p.situationId)}.`;
    case 'PowerRelocated': return `${piece(p.powerId)} moved to ${sit(p.situationId)}.`;
    case 'EffortSpent': return `${piece(p.creatureId)} spent ${p.amount ?? 1} effort.`;
    case 'EffortRestored': return `${piece(p.creatureId)} is at ${p.effort} effort.`;
    case 'FatigueGained': return `${piece(p.creatureId)} is fatigued.`;
    case 'FatigueRemoved': return `${piece(p.creatureId)} shakes off fatigue.`;
    case 'VisGained': return `Troupe gained ${p.amount} Vis.`;
    case 'VisSpent': return `Troupe spent ${p.amount} Vis.`;
    case 'CommitmentDeclared': return `Troupe commits ${n((p.party ?? []).length, 'person').replace('persons', 'people')} to ${sit(p.situationId)}.`;
    case 'NightStarted': return `Night at ${sit(p.situationId)}.`;
    case 'NightDeclined': return 'Troupe declined the Night.';
    case 'BeatSpent': return `${n(p.beatsRemaining, 'beat')} remaining.`;
    case 'AttemptDeclared': return `${p.kind === 'anchor' ? 'Anchor attempt' : 'Challenge'} at ${titleOf(p.stage)}${p.routeId ? `, route ${p.routeId}` : ''}, led by ${piece(p.leaderId)}.`;
    case 'ReconnoitreDeclared': return `${piece(p.personId)} reconnoitres.`;
    case 'RegroupDeclared': return `${piece(p.personId)} regroups.`;
    case 'ReconnoitrePerformed': return `${piece(p.personId)} reconnoitred (${p.mode === 'reveal' ? 'reveal' : 'Intel'}).`;
    case 'RegroupPerformed': return `${piece(p.personId)} regrouped to ${p.effort} effort.`;
    case 'InterventionInvoked': return `World intervenes with ${p.definitionId && p.definitionId !== 'hidden' ? card(p.definitionId) : human(p.sourceKind ?? 'a source')}.`;
    case 'InterventionDeclined': return 'World declined to intervene.';
    case 'ForcedChoiceResolved': return `Troupe chose: ${human(p.option?.label ?? p.option?.kind ?? p.option) || 'an option'}.`;
    case 'ReplyInvoked': return `Troupe replies with ${card(p.planId)}.`;
    case 'ReplyDeclined': return 'Troupe declined to reply.';
    case 'SourcesAllocated': return `${n((p.frozen ?? []).length, 'source')} allocated.`;
    case 'RequirementsRead': return (p.unmet ?? []).length ? `Unmet: ${clauses(p.unmet)}.` : 'Every clause is met.';
    case 'AttemptClosed': return `Outcome: ${human(p.outcome ?? 'closed')}.`;
    case 'AttemptFailed': return p.reason ? `${cap(human(p.reason))}.` : 'The attempt failed.';
    case 'StageCleared': return `${titleOf(p.stage)} cleared${p.conceded ? ' with concessions' : ''}.`;
    case 'NightEnded':
    case 'EndeavourEnded': return `Outcome: ${human(p.outcome ?? 'ended')}.`;
    case 'StrainChanged': return `${piece(p.powerId)} at Strain ${p.strain}.`;
    case 'PowerContained':
    case 'ContainmentDischarged': return `${piece(p.powerId)} Strain ${p.strainBefore} → ${p.strainAfter}.`;
    case 'PowerBroke': return `${piece(p.powerId)} broke.`;
    case 'HoldingGained': return `${seat(p.seat)} gained ${p.rulesName ?? card(p.definitionId)}.`;
    case 'RewardHoldingGained': return `${card(p.definitionId)} placed ${p.destination === 'zone' ? `at ${sit(p.situationId)}` : 'in the reserve'}.`;
    case 'PointsAwarded': return `${seat(p.seat)} scores ${p.gained} (total ${p.score}).`;
    case 'DawnStarted': return `Dawn of cycle ${p.cycle}.`;
    case 'CycleClosed': return `Cycle ${p.cycle} closed.`;
    case 'GameEnded': return `${p.winner === 'draw' ? 'Draw' : `${seat(p.winner)} wins`}${p.reason ? ` (${human(p.reason)})` : ''}${p.troupeScore !== undefined ? `, Troupe ${p.troupeScore} – World ${p.worldScore}` : ''}.`;
    case 'MatchConceded': return `${seat(p.seat)} conceded the match.`;
    case 'AftermathDecisionOpened': return `Decision: ${titleOf(p.kind ?? '').toLowerCase()}.`;
    case 'AftermathStepCompleted': return `Step ${p.step} complete.`;
    // Setup
    case 'GameStarted': return 'A new game begins.';
    case 'SituationsDealt': return `${n((p.deal ?? []).length || 5, 'Situation')} dealt to the board.`;
    case 'QueueCreated': return `The Situation queue holds ${n((p.queue ?? []).length, 'card')}${p.asideCount ? `; ${p.asideCount} set aside` : ''}.`;
    case 'AsideSet': return `${n(p.asideCount, 'card')} set aside.`;
    case 'ArrivalCreated':
    case 'ArrivalResolved': {
      const kind = String(p.type ?? p.kind ?? '');
      const what = kind === 'grog' ? (p.profile ? `A ${human(p.profile)} grog` : named(p.definitionId, 'A grog'))
        : kind === 'musterPoint' ? `${named(p.definitionId, 'A muster point')} (holding)`
          : named(p.definitionId, `A face-down ${human(kind) || 'piece'}`);
      return `${cap(what)} arrives${at(p.situationId)}${p.position ? ` (panel ${pos(p.position)})` : ''}.`;
    }
    case 'ArrivalSuppressed': return `No ${human(p.kind) || 'arrival'} arrives${at(p.situationId)}: ${p.reason === 'duplicatePower' ? 'that power is already in play' : p.reason === 'capacity' ? 'no free place' : human(p.reason) || 'blocked'}.`;
    case 'GatehousePlaced': return 'The Gatehouse joins the covenant.';
    case 'SeedPowerPlaced': return `${named(p.definitionId, 'A power')} seeded${at(p.situationId)}.`;
    case 'ResourcesSet': return `Troupe starts with ${p.troupeSupplies ?? '?'} Supplies and ${p.troupeVis ?? 0} Vis; World with ${p.worldSupplies ?? '?'} Supplies.`;
    case 'OpeningPlacementFinished': return 'The World finished its opening placements.';
    // Dawn / Day / Dusk
    case 'DawnResolved': return p.firstDawn ? `First Dawn: each seat holds ${p.troupeSupplies ?? 8} Supplies and ${p.troupeHand ?? 6} cards; ${p.dayActions ?? 4} Day actions each.` : `Dawn of cycle ${p.cycle ?? '?'} resolved.`;
    case 'MarkersReset': return 'Markers reset for the new cycle.';
    case 'StunCleared': return 'All Stun is cleared.';
    case 'RecoveryDue': return 'A recovery will happen at the next Dawn.';
    case 'RecoveryWindowOpened': return `Recovery opens: ${n((p.reserved ?? []).length, 'piece')} in the reserve.`;
    case 'ReservedPermanentPlaced': return `${named(p.definitionId, 'A reserved piece')} returns${at(p.situationId)}.`;
    case 'ReservedPermanentsPlaced': return `The World placed ${n((p.assignments ?? []).filter((a: any) => a?.situationId).length, 'reserved piece')}.`;
    case 'RecoveryPlanWindowOpened': return 'Both seats choose destinations for unbound Plans.';
    case 'RecoveryDestinationSubmitted': return `${seat(p.seat)} submitted Plan destinations.`;
    case 'PlanDestinationsRevealed': return 'Plan destinations are revealed.';
    case 'PlanReplaced': return `${seat(p.seat)} placed ${known(p.definitionId) ? card(p.definitionId) : 'a prepared Plan'}${at(p.situationId)}.`;
    case 'RecoveryCompleted': return 'Recovery complete.';
    case 'SteerUsed': return `${seat(p.seat)} used this Day's Steer.`;
    case 'DayEnded': return `Day of cycle ${p.cycle ?? '?'} ended.`;
    case 'DeckEmpty': return `${seat(p.seat)}'s deck is empty.`;
    case 'HoldingEnhanced': return `${thing(p.holdingId, undefined, 'A holding')} now offers ${human(p.capability)} ${p.level ?? ''}`.trim() + '.';
    case 'PowerDemobilised': return `${p.face === 'down' ? 'A face-down power' : named(p.definitionId, 'A power')} was demobilised.`;
    case 'PowerCopyReplaced': return `${named(p.cardId, 'A power')} replaces its token${at(p.situationId)}.`;
    case 'DuskStarted': return 'Dusk begins: discard down to seven.';
    case 'DuskIntelOpened': return 'The Troupe may spend Intel before committing.';
    case 'PanelChanged': return `${sit(p.situationId)} now shows panel ${pos(p.position)}.`;
    case 'DriveFired': return `${piece(p.powerId)}'s drive fires${at(p.situationId)} (Strain ${p.strainBefore} → ${p.strainAfter}).`;
    case 'SituationIncomeCapped': return `Situation income capped at ${p.cap} (${p.selected} of ${p.offered} taken).`;
    // Night
    case 'NightSkipped': return 'No Night this cycle.';
    case 'EndeavourWithdrawn': return `The Troupe withdrew from ${sit(p.situationId)}.`;
    case 'NightActionOpened': return `Troupe to declare a Night action (${n(p.beatsRemaining, 'beat')} left).`;
    case 'ReplyWindowOpened': return p.action ? `The Troupe may reply to its ${human(p.action)}.` : 'The Troupe may reply.';
    case 'ReplyResolved': return `${cap(human(p.action) || 'the action')} resolved.`;
    case 'InterventionWindowOpened': return 'The World may intervene.';
    case 'ResponseSpent': return `World spent a response (${p.remaining ?? '?'} left).`;
    case 'ResponsesGranted': return `World holds ${n(p.count, 'response')}.`;
    case 'ForcedChoiceOpened': return `The Troupe must choose one of ${n((p.options ?? []).length, 'forced effect')}.`;
    case 'InterventionApplied': return `${p.definitionId && p.definitionId !== 'hidden' ? card(p.definitionId) : 'The intervention'} takes effect${(p.addClauses ?? []).length ? `, adding ${clauses(p.addClauses)}` : ''}.`;
    case 'InterventionCancelled': return `The intervention was cancelled${p.reason === 'break' ? ' (its power broke)' : p.reason === 'reply' ? ' by a Reply' : ''}.`;
    case 'InterventionCancelledApplied': return 'The cancelled intervention has no effect.';
    case 'AttemptPrevented': return 'The attempt was prevented.';
    case 'AttemptNegated': return 'The attempt was negated.';
    case 'SourcesAllocationOpened': return (p.requirements ?? []).length ? `Allocate sources to meet ${clauses(p.requirements)}.` : 'Allocate sources.';
    case 'ContributionSuppressed': return `${piece(p.sourceId)}'s ${human(p.capability) || 'contribution'} is suppressed.`;
    case 'ContributionsSuppressed': return `Contributions are suppressed${p.reason === 'counterMagic' ? ' by counter-magic' : ''}.`;
    case 'ContributionRestored': return `${piece(p.sourceId)}'s ${human(p.capability) || 'contribution'} is restored.`;
    case 'CastRecorded': return p.base ? 'A spell was cast.' : `${named(p.planId, 'A Reply')} was cast.`;
    case 'PlanInvoked': return `${named(p.planId, 'A prepared Plan')} invoked${p.external ? ' from hand' : ''}.`;
    case 'StunApplied': return `${piece(p.targetId)} is stunned.`;
    case 'ConcedeOrFailOpened': return (p.unmet ?? []).length ? `Unmet: ${clauses(p.unmet)}. Concede or fail.` : 'Concede or fail.';
    case 'ClausesConceded': return (p.unmet ?? []).length ? `Conceded: ${clauses(p.unmet)}.` : 'Clauses conceded.';
    case 'AnchorSucceeded': return 'The anchor was worked.';
    case 'BreakResolved': return `${piece(p.powerId)} broke${at(p.situationId)}; its effects end.`;
    case 'CreatureRemoved': return `${thing(p.targetId, p.definitionId, 'A creature')} was removed.`;
    case 'CarriedGrogDestroyed': return `${piece(p.grogId)} was lost.`;
    case 'HoldPaid': return `Hold paid at ${sit(p.situationId)}.`;
    case 'HoldRecorded': return `Hold recorded at ${sit(p.situationId)}${p.provisional ? ' (provisional)' : ''}.`;
    // Aftermath
    case 'AftermathStarted': return p.declined ? 'Aftermath after a declined Night.' : 'Aftermath begins.';
    case 'CaptureRecorded': return `Target ${human(p.targetOutcome) || 'outcome recorded'}${p.worldConcluded ? '; the World concluded it' : ''}.`;
    case 'PointRecorded': return `${seat(p.seat)} records ${n(p.amount, 'point')}${p.source === 'securedAward' ? ' (secured award)' : p.source === 'seals' ? ' (seals)' : p.source === 'worldConclusion' ? ' (World conclusion)' : p.note ? ` (${p.note})` : ''}${at(p.situationId)}.`;
    case 'HoldingDestroyed': return `${thing(p.holdingId, p.definitionId, 'A holding')} was destroyed${p.reason === 'secured' ? ' (secured)' : ''}.`;
    case 'HoldingDiscarded': return `${thing(p.holdingId, p.definitionId, 'A holding')} was discarded.`;
    case 'HoldingGainDeclined': return `${seat(p.seat)} kept its current holdings; ${named(p.definitionId, 'the new holding')} was not gained.`;
    case 'RewardLost': return `${named(p.definitionId, 'A reward')} was lost${p.reason === 'covenantFull' ? ' (the covenant is full)' : ''}.`;
    case 'SituationsSacrificed': return `${(p.situationIds ?? []).map((id: string) => sit(id)).join(' and ') || 'No Situation'} sacrificed.`;
    case 'PermanentMovedToReserve': return `${thing(p.pieceId, p.definitionId, 'A face-down piece')} moved to the reserve.`;
    case 'TokenCeased': return `${thing(p.pieceId, p.definitionId, 'A token')} left play.`;
    case 'PowerRevealed':
    case 'SpecialistRevealed':
    case 'GrogRevealed':
    case 'PermanentRevealed': {
      const kind = e.type === 'PermanentRevealed' ? 'piece' : human(String(e.type).replace('Revealed', ''));
      const name = p.rulesName && p.rulesName !== 'Hidden' ? String(p.rulesName) : thing(p.permanentId, p.definitionId, `A ${kind}`);
      return `${name} revealed${p.reason === 'leftPlay' ? ' as it left play' : p.reason === 'activated' ? ' as it acted' : ''}.`;
    }
    case 'PowerSummoned': return `${thing(p.powerId, p.definitionId, 'A power')} summoned${at(p.situationId)}.`;
    case 'EtherealPieceConsumed': return `${thing(p.permanentId, p.definitionId, 'An ethereal piece')} was spent.`;
    case 'EtherealPieceRemoved': return `${thing(p.permanentId, p.definitionId, 'An ethereal piece')} faded.`;
    case 'AttachmentDiscarded': return `${thing(p.attachmentId, p.definitionId, 'An attachment')} was discarded${p.reason === 'hostLeftPlay' ? ' with its host' : p.reason === 'situationDeparted' ? ' as its Situation departed' : ''}.`;
    case 'AttachmentFollowedHost': return `${piece(p.attachmentId)} follows ${piece(p.hostId)}.`;
    case 'AttachmentRecovered': return `${piece(p.attachmentId)} returns with ${pieces.has(String(p.hostId)) ? piece(p.hostId) : 'its host'}.`;
    default: return fallbackSentence(p);
  }
}
