import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';
import { CardDatabase, type DataValidationResult } from './index.ts';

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

  const counts = (cards.meta as any).counts;
  add('165 countable cards', counts.countableCards === 165, String(counts.countableCards));
  add('145 definitions', db.cards.length === 145, String(db.cards.length));
  add('30 situations', db.situations.length === 30, String(db.situations.length));
  const minors = db.situations.filter((s) => s.tier === 'minor').length;
  const majors = db.situations.length - minors;
  add('19 minor / 11 major', minors === 19 && majors === 11, `${minors}/${majors}`);
  add('48 reference cards', counts.referenceCards === 48, String(counts.referenceCards));
  add('deck copies 40/40', counts.decks.troupe.copies === 40 && counts.decks.world.copies === 40);
  add('Troupe deck 29 names', counts.decks.troupe.names === 29, String(counts.decks.troupe.names));
  add('World deck 31 names', counts.decks.world.names === 31, String(counts.decks.world.names));
  add('16 specialists', db.cardsByFamily('specialist').length === 16);
  add('28 holdings', db.cardsByFamily('holding').length === 28);
  add('4 attached permanents', db.cardsByFamily('attachedPermanent').length === 4);
  add('4 token-only powers', db.cards.filter((c) => c.family === 'worldPower' && c.countsToward === 'referenceCard').length === 4);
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

const result = validateData();
for (const c of result.checks) console.log(`${c.ok ? 'PASS' : 'FAIL'}  ${c.name}${c.detail ? ' (' + c.detail + ')' : ''}`);
console.log(`\n${result.checks.filter((c) => c.ok).length}/${result.checks.length} checks passed`);
if (!result.ok) { console.error('FAILED'); process.exit(1); }
console.log('RESULT: PASS');
