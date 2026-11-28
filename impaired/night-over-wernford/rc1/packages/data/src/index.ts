import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import type { CardDefinition, Dataset, SituationDefinition } from './types.ts';

const here = dirname(fileURLToPath(import.meta.url));
const dataDir = resolve(here, '../data');

export * from './types.ts';

export interface DeckEntry { definitionId: string; copies: number }

export class CardDatabase {
  readonly cards: CardDefinition[];
  readonly situations: SituationDefinition[];
  readonly meta: Record<string, unknown>;
  private cardsById = new Map<string, CardDefinition>();
  private situationsById = new Map<string, SituationDefinition>();

  constructor(dataset: Dataset) {
    this.cards = dataset.cards;
    this.situations = dataset.situations;
    this.meta = dataset.meta;
    for (const c of this.cards) this.cardsById.set(c.id, c);
    for (const s of this.situations) this.situationsById.set(s.id, s);
  }

  static load(dataRoot = dataDir): CardDatabase {
    const cardsDoc = JSON.parse(readFileSync(resolve(dataRoot, 'cards.json'), 'utf8'));
    const situationsDoc = JSON.parse(readFileSync(resolve(dataRoot, 'situations.json'), 'utf8'));
    return new CardDatabase({
      cards: cardsDoc.cards as CardDefinition[],
      situations: situationsDoc.situations as SituationDefinition[],
      meta: cardsDoc.meta as Record<string, unknown>,
    });
  }

  getCard(id: string): CardDefinition { const d = this.cardsById.get(id); if (!d) throw new Error(`Unknown card ${id}`); return d; }
  findCard(pred: (c: CardDefinition) => boolean): CardDefinition | undefined { return this.cards.find(pred); }
  getSituation(id: string): SituationDefinition { const d = this.situationsById.get(id); if (!d) throw new Error(`Unknown situation ${id}`); return d; }
  getCardByRulesName(name: string): CardDefinition | undefined { return this.cards.find((c) => c.rulesName === name); }
  situationsByTier(tier: 'minor' | 'major'): SituationDefinition[] { return this.situations.filter((s) => s.tier === tier); }
  deckCards(deck: 'troupe' | 'world'): CardDefinition[] { return this.cards.filter((c) => c.deck === deck); }
  deckEntries(deck: 'troupe' | 'world'): DeckEntry[] {
    return this.deckCards(deck).map((c) => ({ definitionId: c.id, copies: c.copies ?? 1 }));
  }
  cardsByFamily(family: CardDefinition['family']): CardDefinition[] { return this.cards.filter((c) => c.family === family); }
}

export interface DataValidationResult { ok: boolean; checks: { name: string; ok: boolean; detail?: string }[]; errors: string[] }
export * from './vocabulary.ts';
export * from './primitives.ts';

// Pure data gate (DAT-P1-2). validate.ts imports CardDatabase from this module only inside
// validateData(), so the cycle is safe under ESM live bindings.
export { primitivePayloadChecker, validateData, type ValidateOptions } from './validate.ts';
