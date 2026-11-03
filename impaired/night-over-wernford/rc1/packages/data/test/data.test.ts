import { describe, expect, it } from 'vitest';
import { CardDatabase } from '../src/index.ts';
import { validateData } from '../src/validate.ts';

describe('RC1.0 data package', () => {
  it('loads the extracted datasets', () => {
    const db = CardDatabase.load();
    expect(db.cards).toHaveLength(145);
    expect(db.situations).toHaveLength(30);
    expect(db.cardsByFamily('crew')).toHaveLength(6);
    expect(db.cardsByFamily('specialist')).toHaveLength(16);
    expect(db.cardsByFamily('holding')).toHaveLength(28);
  });

  it('passes the data validation gate', () => {
    const result = validateData();
    expect(result.ok, JSON.stringify(result.errors)).toBe(true);
    expect(result.checks.every((c) => c.ok)).toBe(true);
    expect(result.checks.length).toBeGreaterThanOrEqual(18);
  });

  it('has both decks at 40 copies', () => {
    const db = CardDatabase.load();
    const sum = (deck: 'troupe' | 'world') => db.deckEntries(deck).reduce((n, e) => n + e.copies, 0);
    expect(sum('troupe')).toBe(40);
    expect(sum('world')).toBe(40);
  });
});
