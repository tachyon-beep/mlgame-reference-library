/**
 * Pure data-validation gate: no I/O beyond reading the bundled datasets, no console output, no process exit.
 * The CLI entry is `validate-cli.ts` (`npm run validate:data`).
 */
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';
import { CardDatabase, type DataValidationResult } from './index.ts';

/** Meta figures that must be present for the cross-check (absence fails rather than silently skipping). */
const META_REQUIRED: Record<string, true> = { '165 countable cards': true, '145 definitions': true, '48 reference cards': true };

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, '..');

export function validateData(): DataValidationResult {
  const db = CardDatabase.load();
  const checks: DataValidationResult['checks'] = [];
  const errors: string[] = [];
  const add = (name: string, ok: boolean, detail?: string) => { checks.push({ name, ok, ...(detail ? { detail } : {}) }); if (!ok) errors.push(name + (detail ? `: ${detail}` : '')); };

  const cards = JSON.parse(readFileSync(resolve(root, 'data/cards.json'), 'utf8'));
  const situations = JSON.parse(readFileSync(resolve(root, 'data/situations.json'), 'utf8'));
  const AjvCtor = Ajv2020 as unknown as new (opts?: object) => { validate: (schema: object, data: unknown) => boolean; errors?: unknown[] };
  const ajv = new AjvCtor({ allErrors: true, strict: false });
  (addFormats as unknown as (a: unknown) => unknown)(ajv);
  add('schema cards', ajv.validate(JSON.parse(readFileSync(resolve(root, 'schema/card.schema.json'), 'utf8')), cards));
  add('schema situations', ajv.validate(JSON.parse(readFileSync(resolve(root, 'schema/situation.schema.json'), 'utf8')), situations));

  // Counts are derived from the card entries themselves; the extractor's meta.counts is cross-checked against
  // the derived figure as a second, independent check (a stale meta block fails the gate too).
  type RawCard = { family: string; countsToward?: string; deck?: string | null; copies?: number };
  const raw = cards.cards as RawCard[];
  const meta = (cards.meta ?? {}) as { counts?: Record<string, any> };
  const counts = meta.counts ?? {};
  const copiesOf = (c: RawCard) => c.copies ?? 1;
  const sumCopies = (pred: (c: RawCard) => boolean) => raw.filter(pred).reduce((n, c) => n + copiesOf(c), 0);
  const derived = (name: string, actual: number, expected: number, metaValue?: unknown) => {
    add(name, actual === expected, String(actual));
    if (metaValue !== undefined || name in META_REQUIRED) add(`${name} (meta.counts agrees)`, metaValue === actual, `meta ${String(metaValue)} vs derived ${actual}`);
  };
  const deck = (d: 'troupe' | 'world') => raw.filter((c) => c.deck === d);

  derived('165 countable cards', sumCopies(() => true), 165, counts.countableCards);
  derived('145 definitions', db.cards.length, 145, counts.entries);
  derived('145 raw card entries', raw.length, 145);
  add('30 situations', db.situations.length === 30, String(db.situations.length));
  add('situation cards match situation dataset', raw.filter((c) => c.family === 'situation').length === db.situations.length, `${raw.filter((c) => c.family === 'situation').length}/${db.situations.length}`);
  const minors = db.situations.filter((s) => s.tier === 'minor').length;
  const majors = db.situations.length - minors;
  add('19 minor / 11 major', minors === 19 && majors === 11, `${minors}/${majors}`);
  derived('48 reference cards', sumCopies((c) => c.countsToward === 'referenceCard'), 48, counts.referenceCards);
  derived('Troupe deck 40 copies', deck('troupe').reduce((n, c) => n + copiesOf(c), 0), 40, counts.decks?.troupe?.copies);
  derived('World deck 40 copies', deck('world').reduce((n, c) => n + copiesOf(c), 0), 40, counts.decks?.world?.copies);
  derived('Troupe deck 29 names', deck('troupe').length, 29, counts.decks?.troupe?.names);
  derived('World deck 31 names', deck('world').length, 31, counts.decks?.world?.names);
  derived('6 starting crew', db.cardsByFamily('crew').length, 6, counts.byFamily?.crew);
  derived('16 specialists', db.cardsByFamily('specialist').length, 16, counts.byFamily?.specialist);
  derived('28 holdings', db.cardsByFamily('holding').length, 28, counts.byFamily?.holding);
  derived('4 attached permanents', db.cardsByFamily('attachedPermanent').length, 4, counts.byFamily?.attachedPermanent);
  derived('4 token-only powers', db.cards.filter((c) => c.family === 'worldPower' && c.countsToward === 'referenceCard').length, 4, counts.referenceBreakdown?.tokenOnlyPowers);
  for (const family of Object.keys(counts.byFamily ?? {})) {
    const actual = raw.filter((c) => c.family === family).length;
    add(`byFamily ${family} (meta.counts agrees)`, actual === counts.byFamily[family], `meta ${counts.byFamily[family]} vs derived ${actual}`);
  }
  const rewards = db.situations.filter((s) => (s.securedReward ?? null) || (s.worldConcludedReward ?? null));
  add('13 rewards', rewards.length === 13, String(rewards.length));
  const escCount = db.situations.reduce((n, s) => n + s.escalation.length, 0);
  add('59 escalation entries', escCount === 59, String(escCount));
  const musters = new Set(db.situations.flatMap((s) => s.escalation.filter((e) => e.type === 'musterPoint').map((e) => e.holdingId)));
  add('8 faction musters present', musters.size === 8, String(musters.size));
  const totalSec = db.situations.reduce((n, s) => n + (s.securedReward ? 1 : 0), 0);
  const totalWorld = db.situations.reduce((n, s) => n + (s.worldConcludedReward ? 1 : 0), 0);
  add('8 secured / 5 world rewards', totalSec === 8 && totalWorld === 5, `${totalSec}/${totalWorld}`);
  add('unique card ids', new Set(db.cards.map((c) => c.id)).size === db.cards.length);
  add('unique situation ids', new Set(db.situations.map((s) => s.id)).size === db.situations.length);

  return { ok: errors.length === 0, checks, errors };
}
