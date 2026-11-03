/**
 * Event-log text. Each line is `<Event Title> — <sentence>`; ids are resolved to printed card,
 * Situation and piece names and are never shown raw. Unknown events fall back to their title
 * plus any plain (non-id) values.
 */
import { cardName, faceDownPowerLabel, pieceIndex, pieceName, situationName, type AnyState, type CardData } from './model.ts';

export interface DescribeContext { data: CardData; state: AnyState | null }

const SEAT: Record<string, string> = { troupe: 'Troupe', world: 'World' };
const ROMAN = ['0', 'I', 'II', 'III', 'IV', 'V'];
const ID_KEYS = new Set(['situationId', 'definitionId', 'cardId', 'queueCardId', 'planId', 'pieceId', 'tokenId', 'powerId', 'itemId', 'targetId', 'creatureId', 'personId', 'leaderId', 'hostId', 'holdingId', 'attachmentId', 'permanentId', 'sourceId', 'instanceId', 'grogId', 'gameId']);

export function titleOf(type: string): string {
  return String(type ?? '').replace(/([a-z])([A-Z])/g, '$1 $2');
}

function cap(s: string): string { return s ? s[0]!.toUpperCase() + s.slice(1) : s; }

export function describeEvent(e: any, ctx: DescribeContext): string {
  const title = titleOf(e?.type);
  const sentence = sentenceFor(e, ctx);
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
  const n = (v: unknown, word: string) => `${v} ${word}${Number(v) === 1 ? '' : 's'}`;

  switch (e?.type) {
    case 'PhaseChanged': return `${cap(String(p.phase ?? ''))}${p.cycle ? `, cycle ${p.cycle}` : ''}${p.activeSeat ? `; ${seat(p.activeSeat)} acts first` : ''}.`;
    case 'TurnStarted': return `${seat(p.seat)} to act.`;
    case 'Passed': return `${seat(p.seat)} passed.`;
    case 'DayActionTaken': return `${seat(p.seat)} took ${titleOf(p.kind).toLowerCase()}.`;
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
    case 'InterventionInvoked': return `World intervenes with ${p.definitionId && p.definitionId !== 'hidden' ? card(p.definitionId) : titleOf(p.sourceKind ?? 'a source').toLowerCase()}.`;
    case 'InterventionDeclined': return 'World declined to intervene.';
    case 'ForcedChoiceResolved': return `Troupe chose: ${p.option}.`;
    case 'ReplyInvoked': return `Troupe replies with ${card(p.planId)}.`;
    case 'ReplyDeclined': return 'Troupe declined to reply.';
    case 'SourcesAllocated': return `${n((p.frozen ?? []).length, 'source')} allocated.`;
    case 'RequirementsRead': return (p.unmet ?? []).length ? `Unmet: ${(p.unmet ?? []).map((c: any) => `${c.capability} ${c.level}`).join(', ')}.` : 'Every clause is met.';
    case 'AttemptClosed': return `Outcome: ${p.outcome ?? 'closed'}.`;
    case 'AttemptFailed': return p.reason ? `${cap(titleOf(p.reason).toLowerCase())}.` : '';
    case 'StageCleared': return `${titleOf(p.stage)} cleared${p.conceded ? ' with concessions' : ''}.`;
    case 'NightEnded':
    case 'EndeavourEnded': return `Outcome: ${p.outcome ?? 'ended'}.`;
    case 'StrainChanged': return `${piece(p.powerId)} at Strain ${p.strain}.`;
    case 'PowerContained':
    case 'ContainmentDischarged': return `${piece(p.powerId)} Strain ${p.strainBefore} → ${p.strainAfter}.`;
    case 'PowerBroke': return `${piece(p.powerId)} broke.`;
    case 'HoldingGained': return `${seat(p.seat)} gained ${p.rulesName ?? card(p.definitionId)}.`;
    case 'RewardHoldingGained': return `${card(p.definitionId)} placed ${p.destination === 'zone' ? `at ${sit(p.situationId)}` : 'in the reserve'}.`;
    case 'PointsAwarded': return `${seat(p.seat)} scores ${p.gained} (total ${p.score}).`;
    case 'DawnStarted': return `Dawn of cycle ${p.cycle}.`;
    case 'CycleClosed': return `Cycle ${p.cycle} closed.`;
    case 'GameEnded': return `${p.winner === 'draw' ? 'Draw' : `${seat(p.winner)} wins`}${p.reason ? ` (${p.reason})` : ''}.`;
    case 'MatchConceded': return `${seat(p.seat)} conceded the match.`;
    case 'AftermathDecisionOpened': return `Decision: ${titleOf(p.kind ?? '').toLowerCase()}.`;
    case 'AftermathStepCompleted': return `Step ${p.step} complete.`;
    default: {
      const bits: string[] = [];
      for (const [k, v] of Object.entries(p)) {
        if (ID_KEYS.has(k) || v === null || v === undefined || typeof v === 'object') continue;
        bits.push(`${titleOf(k).toLowerCase()} ${v}`);
      }
      return bits.join(', ');
    }
  }
}
