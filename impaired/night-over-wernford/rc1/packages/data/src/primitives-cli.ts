/**
 * Regenerate `systems/data/schema/card.schema.json` `$defs.effect` from the primitive payload table
 * (`packages/data/src/primitives.ts`).
 *
 *   npm run schema:primitives              # rewrite the effect block in the canonical schema, then `npm run sync:data`
 *   npm run schema:primitives -- --check   # exit 1 if the committed schema differs from the table
 *
 * Only the `"effect": {...}` block is replaced; the rest of the hand-formatted schema is left byte-identical.
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { effectSchema } from './primitives.ts';

const schemaPath = resolve(dirname(fileURLToPath(import.meta.url)), '../../../systems/data/schema/card.schema.json');

/** JSON with short objects/arrays kept on one line (readable, stable diffs). */
function oneLine(value: unknown): string {
  if (value === null || typeof value !== 'object') return JSON.stringify(value);
  if (Array.isArray(value)) return `[${value.map(oneLine).join(', ')}]`;
  const entries = Object.entries(value);
  return entries.length ? `{ ${entries.map(([k, v]) => `${JSON.stringify(k)}: ${oneLine(v)}`).join(', ')} }` : '{}';
}
export function formatJson(value: unknown, indent = 0, width = 140): string {
  const flat = oneLine(value);
  if (value === null || typeof value !== 'object' || flat.length + indent <= width) return flat;
  const pad = ' '.repeat(indent + 2);
  if (Array.isArray(value) && value.every((v) => v === null || typeof v !== 'object')) {
    // pack scalar arrays (enum lists) several per line
    const lines: string[] = [];
    let line = '';
    for (const v of value.map((x) => JSON.stringify(x))) {
      if (line && pad.length + line.length + v.length + 2 > width) { lines.push(line); line = ''; }
      line = line ? `${line}, ${v}` : v;
    }
    if (line) lines.push(line);
    return `[\n${lines.map((l) => pad + l).join(',\n')}\n${' '.repeat(indent)}]`;
  }
  if (Array.isArray(value)) return `[\n${value.map((v) => pad + formatJson(v, indent + 2, width)).join(',\n')}\n${' '.repeat(indent)}]`;
  return `{\n${Object.entries(value).map(([k, v]) => `${pad}${JSON.stringify(k)}: ${formatJson(v, indent + 2, width)}`).join(',\n')}\n${' '.repeat(indent)}}`;
}

/** Locate the `"effect": { ... }` member directly under `$defs` and return its [start of value, end of value). */
function effectBlockRange(text: string): [number, number] {
  const key = '\n    "effect": ';
  const at = text.indexOf(key);
  if (at < 0) throw new Error('card.schema.json: $defs.effect not found');
  const start = at + key.length;
  let depth = 0;
  let inString = false;
  for (let i = start; i < text.length; i++) {
    const ch = text[i];
    if (inString) { if (ch === '\\') i++; else if (ch === '"') inString = false; continue; }
    if (ch === '"') inString = true;
    else if (ch === '{') depth++;
    else if (ch === '}') { depth--; if (depth === 0) return [start, i + 1]; }
  }
  throw new Error('card.schema.json: unbalanced $defs.effect');
}

export function renderSchema(text: string): string {
  const [a, b] = effectBlockRange(text);
  return text.slice(0, a) + formatJson(effectSchema(), 4) + text.slice(b);
}

const isMain = process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  const current = readFileSync(schemaPath, 'utf8');
  const next = renderSchema(current);
  JSON.parse(next); // must stay valid JSON
  if (process.argv.includes('--check')) {
    if (next !== current) {
      console.error('card.schema.json $defs.effect is stale: run `npm run schema:primitives` then `npm run sync:data`');
      process.exit(1);
    }
    console.log('card.schema.json $defs.effect matches packages/data/src/primitives.ts');
  } else {
    writeFileSync(schemaPath, next);
    console.log(next === current ? 'card.schema.json already up to date' : 'wrote card.schema.json $defs.effect — now run `npm run sync:data`');
  }
}
