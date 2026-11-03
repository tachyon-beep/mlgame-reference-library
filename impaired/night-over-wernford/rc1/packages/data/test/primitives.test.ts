import { readFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { effectSchema, PRIMITIVE_PAYLOADS, PRIMITIVE_TYPE_LIST } from '../src/primitives.ts';
import { renderSchema } from '../src/primitives-cli.ts';
import { PRIMITIVE_TYPES } from '../src/vocabulary.ts';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const canonicalSchema = join(root, 'systems/data/schema/card.schema.json');

/** DAT-N1: the primitive payload table is the single source; the JSON Schema both validators read mirrors it. */
describe('effect-primitive payload table', () => {
  it('card.schema.json $defs.effect is exactly the schema generated from primitives.ts', () => {
    const schema = JSON.parse(readFileSync(canonicalSchema, 'utf8'));
    expect(schema.$defs.effect).toEqual(effectSchema());
  });

  it('the committed schema text is what `npm run schema:primitives` would write (no hand edits)', () => {
    const text = readFileSync(canonicalSchema, 'utf8');
    expect(renderSchema(text) === text, 'run `npm run schema:primitives` then `npm run sync:data`').toBe(true);
  });

  it('the synced packages/data schema copy carries the same effect definition', () => {
    const copy = JSON.parse(readFileSync(join(root, 'packages/data/schema/card.schema.json'), 'utf8'));
    expect(copy.$defs.effect).toEqual(effectSchema());
  });

  it('vocabulary PRIMITIVE_TYPES is the table key set', () => {
    expect([...PRIMITIVE_TYPES]).toEqual([...PRIMITIVE_TYPE_LIST]);
  });

  it('every table entry is used by the data and every required key is a declared property (no dead definitions)', () => {
    const cards = JSON.parse(readFileSync(join(root, 'systems/data/cards.json'), 'utf8')).cards as { behaviour: { primitives: { type: string }[] } }[];
    const used = new Set(cards.flatMap((c) => c.behaviour.primitives.map((p) => p.type)));
    expect(PRIMITIVE_TYPE_LIST.filter((t) => !used.has(t))).toEqual([]);
    for (const [type, def] of Object.entries(PRIMITIVE_PAYLOADS)) {
      expect(def.required.filter((k) => !(k in def.properties)), type).toEqual([]);
    }
  });
});
