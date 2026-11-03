import type { CardDatabase, CardDefinition, SituationDefinition } from '@rc1/data';
import { makeRng, shuffle } from './rng.ts';
import type {
  EngineContext, GameEvent, GameState, PlayerState, PermanentRef, Seat, SetupResult,
  SituationState, ZoneState,
} from './types.ts';
import { SPEC_VERSION } from './types.ts';

const POSITION_INDEX: Record<string, number> = { I: 1, II: 2, III: 3, IV: 4, V: 5 };
const DEAL_POSITIONS = [1, 2, 3, 1, 2] as const;

export interface CreateGameOptions {
  gameId: string;
  seed: string;
  players: Record<Seat, string>;
}

class EventFactory {
  private seq = 1;
  private list: GameEvent[] = [];
  make(type: string, payload: Record<string, unknown> = {}, visibility: GameEvent['visibility'] = 'public'): GameEvent {
    const event: GameEvent = { type, payload, visibility, seq: this.seq++ };
    this.list.push(event);
    return event;
  }
  peekSeq(): number { return this.seq; }
  drain(): GameEvent[] { return this.list; }
}

function emptyPlayer(seat: Seat, name: string): PlayerState {
  return {
    seat, name,
    resources: { supplies: 0, vis: 0, intelBySituation: {}, responses: 0, dayActions: 0 },
    deck: [], hand: [], discard: [],
    score: 0, recordedPoints: [], preparedPlans: [], dailySteerUsed: false,
    creatures: [],
  };
}

function situationState(def: SituationDefinition, id: string, position: number, creationOrder: number): SituationState {
  const zone: ZoneState = { powerSlot: null, support: [], holding: null };
  return { id, definitionId: def.id, position, creationOrder, tier: def.tier, seals: [], holdMarker: 'unused', fundingMarker: 'unused', intel: 0, zone, attached: [], live: true };
}

function crewRef(card: CardDefinition): PermanentRef {
  return {
    kind: card.creatureType === 'power' ? 'power' : 'specialist',
    id: `crew-${card.id}`,
    definitionId: card.id,
    rulesName: card.rulesName,
    controller: 'troupe', owner: 'troupe', face: 'up', isToken: false,
    effort: 0,
  };
}

function token(kind: PermanentRef['kind'], id: string, definitionId: string, rulesName: string, controller: Seat, extra: Partial<PermanentRef> = {}): PermanentRef {
  return {
    kind, id, definitionId, rulesName, controller, owner: controller,
    face: 'up', isToken: true, ...extra,
  };
}

function findMusterHolding(db: CardDatabase, factionId: string | undefined): CardDefinition | undefined {
  if (!factionId) return undefined;
  const worldHoldings = db.cardsByFamily('holding').filter((c) => c.side === 'world');
  return worldHoldings.find((c) => c.factionId === factionId && (c.roles ?? []).includes('musterPoint'))
    ?? worldHoldings.find((c) => c.factionId === factionId);
}

function applyOpeningArrival(
  db: CardDatabase, situation: SituationState, entry: SituationDefinition['escalation'][number],
  events: EventFactory, tokenSeq: { value: number },
): void {
  const zone = situation.zone;
  if (entry.type === 'musterPoint' && entry.holdingId) {
    const holding = db.findCard((c) => c.id === entry.holdingId)
      ?? db.findCard((c) => c.family === 'holding' && c.rulesName === entry.holdingName);
    if (!holding || zone.holding) return;
    zone.holding = token('holding', `token-h-${++tokenSeq.value}`, holding.id, holding.rulesName, 'world');
    events.make('ArrivalCreated', { situationId: situation.id, type: 'musterPoint', definitionId: holding.id, tokenId: zone.holding.id });
    return;
  }
  if (entry.type === 'grog') {
    const holding = findMusterHolding(db, entry.factionId);
    if (zone.support.length >= 4) return;
    const profileName = holding?.grogProfile?.name ?? 'Grog';
    const ref = token('grog', `token-g-${++tokenSeq.value}`, holding?.id ?? 'grog', profileName, 'world', {
      assignedTo: situation.id, boundTo: situation.id, fragile: false,
    });
    zone.support.push(ref);
    events.make('ArrivalCreated', { situationId: situation.id, type: 'grog', definitionId: ref.definitionId, tokenId: ref.id });
    return;
  }
  if (entry.type === 'specialistToken') {
    const spec = entry.specialistId
      ? db.findCard((c) => c.id === entry.specialistId)
      : db.findCard((c) => c.family === 'specialist' && c.rulesName === entry.name);
    if (!spec) return;
    // Capacity suppression is announced as at a later Dawn arrival (E2-11).
    if (zone.support.length >= 4) { events.make('ArrivalSuppressed', { situationId: situation.id, reason: 'capacity', kind: 'specialist' }); return; }
    const ref = token('specialist', `token-s-${++tokenSeq.value}`, spec.id, spec.rulesName, 'world', { assignedTo: situation.id });
    zone.support.push(ref);
    events.make('ArrivalCreated', { situationId: situation.id, type: 'specialist', definitionId: spec.id, tokenId: ref.id });
    return;
  }
  if (entry.type === 'powerToken') {
    const power = entry.powerId
      ? db.findCard((c) => c.id === entry.powerId)
      : db.findCard((c) => c.family === 'worldPower' && c.rulesName === entry.name);
    if (!power) return;
    if (zone.powerSlot) { events.make('ArrivalSuppressed', { situationId: situation.id, reason: 'capacity', kind: 'power' }); return; }
    zone.powerSlot = token('power', `token-p-${++tokenSeq.value}`, power.id, power.rulesName, 'world', {
      assignedTo: situation.id, strain: 0, broken: false, used: false, driveFired: false, attached: [],
    });
    events.make('ArrivalCreated', { situationId: situation.id, type: 'power', definitionId: power.id, tokenId: zone.powerSlot.id });
  }
}

/** Create a fresh game in the setup phase: deal, queue, seed power, opening arrivals, Gatehouse, crew. */
export function createGame(ctx: EngineContext, opts: CreateGameOptions): SetupResult {
  const db = ctx.data;
  const rng = makeRng(opts.seed);
  const events = new EventFactory();
  const tokenSeq = { value: 0 };

  const minorPool = db.situationsByTier('minor');
  if (minorPool.length < 5) throw new Error('RC1.0 setup requires at least five minor Situations');
  const dealtDefs = shuffle(minorPool, rng).slice(0, 5);
  const dealtIds = new Set(dealtDefs.map((d) => d.id));
  const remaining = shuffle(db.situations.filter((d) => !dealtIds.has(d.id)), rng);
  const queueDefs = remaining.slice(0, 13);
  const asideDefs = remaining.slice(13);

  const situations: SituationState[] = dealtDefs.map((def, i) => situationState(def, `s${i + 1}`, DEAL_POSITIONS[i]!, i + 1));

  events.make('GameStarted', { gameId: opts.gameId, specVersion: SPEC_VERSION }, 'server');
  events.make('SituationsDealt', {
    deal: situations.map((s) => ({ situationId: s.id, definitionId: s.definitionId, position: s.position, creationOrder: s.creationOrder })),
  });
  events.make('QueueCreated', { queue: queueDefs.map((d) => d.id), asideCount: asideDefs.length });
  events.make('AsideSet', { asideCount: asideDefs.length }, 'server');

  const seedPower = db.findCard((c) => c.family === 'worldPower' && c.seed === true);
  if (seedPower) {
    const firstTwo = situations.filter((s) => s.position === 2).sort((a, b) => a.creationOrder - b.creationOrder)[0];
    if (firstTwo) {
      firstTwo.zone.powerSlot = {
        kind: 'power', id: `seed-${firstTwo.id}`, definitionId: seedPower.id, rulesName: seedPower.rulesName,
        controller: 'world', owner: 'world', face: 'up', isToken: false, assignedTo: firstTwo.id,
        strain: 0, broken: false, used: false, driveFired: false, attached: [],
      };
      events.make('SeedPowerPlaced', { situationId: firstTwo.id, definitionId: seedPower.id });
    }
  }

  for (const sit of situations) {
    const def = db.getSituation(sit.definitionId);
    const arrived = def.escalation
      .filter((e) => (POSITION_INDEX[e.position] ?? 0) <= sit.position)
      .sort((a, b) => (POSITION_INDEX[a.position] ?? 0) - (POSITION_INDEX[b.position] ?? 0));
    for (const entry of arrived) applyOpeningArrival(db, sit, entry, events, tokenSeq);
  }

  const gatehouse = db.findCard((c) => c.family === 'holding' && c.rulesName === "Greybank's Gatehouse");
  const covenantHoldings: PermanentRef[] = gatehouse
    ? [token('holding', 'token-gatehouse', gatehouse.id, gatehouse.rulesName, 'troupe', { role: 'starting' })]
    : [];
  events.make('GatehousePlaced', { holdingId: gatehouse?.id ?? null });

  const troupe = emptyPlayer('troupe', opts.players.troupe);
  troupe.creatures = db.cardsByFamily('crew').map(crewRef);
  const world = emptyPlayer('world', opts.players.world);

  const history = events.drain();
  const state: GameState = {
    meta: { gameId: opts.gameId, specVersion: SPEC_VERSION, seed: opts.seed, status: 'setup', cycle: 1 },
    phase: { kind: 'setup' },
    activeSeat: 'world',
    players: { troupe, world },
    situations,
    queue: queueDefs.map((d) => d.id),
    aside: asideDefs.map((d) => d.id),
    reserve: [],
    resolvedPile: [],
    covenant: { holdings: covenantHoldings, grogs: [] },
    equipment: [],
    district: { creationCounter: 5 },
    night: null,
    aftermath: null,
    recoveryDue: false,
    tokenCounter: tokenSeq.value,
    cardPointsUsed: [],
    pending: { setup: { placementsLeft: 3 } },
    log: { seq: history.length + 1, events: history },
  };
  return { state, events: history, definitions: { situations: db.situations, cards: db.cards } };
}
