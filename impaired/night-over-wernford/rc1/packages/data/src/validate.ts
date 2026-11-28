/**
 * Pure data-validation gate: no I/O beyond reading the datasets, no console output, no process exit.
 * The CLI entry is `validate-cli.ts` (`npm run validate:data`).
 *
 * Three layers: (1) JSON Schema, (2) component counts derived from the entries (with the extractor's meta.counts
 * cross-checked), (3) cross-reference / cross-field invariants ported from `systems/data/tools/validate.py`
 * (reward + escalation resolution, escalation budgets, family/deck/copies coupling, panel/track invariants,
 * closed primitive/keyword vocabularies), plus (4) closed per-type effect-primitive payloads compiled straight from
 * primitives.ts (DAT-N1) and the derived-field contracts closed in CODE-REVIEW-2 N2 (faction mapping, byFamily keys,
 * token arrival sources, quiet/keywords, atFinalPosition).
 */
import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';
import { CardDatabase, type DataValidationResult } from './index.ts';
import { effectSchema } from './primitives.ts';
import { CAPABILITIES, CARD_KEYWORDS, FACTION_IDS, FACTION_NAMES, FAMILY_CONTRACTS, PRIMITIVE_TYPES } from './vocabulary.ts';

/** Meta figures that must be present for the cross-check (absence fails rather than silently skipping). */
const META_REQUIRED: Record<string, true> = { '165 countable cards': true, '145 definitions': true, '48 reference cards': true };

const here = dirname(fileURLToPath(import.meta.url));
const packageRoot = resolve(here, '..');

export interface ValidateOptions {
  /** Directory holding cards.json + situations.json. Default: packages/data/data (the synced copies). */
  dataDir?: string;
  /** Directory holding card.schema.json + situation.schema.json. Default: packages/data/schema. */
  schemaDir?: string;
}

const ROMAN: Record<string, number> = { I: 1, II: 2, III: 3, IV: 4, V: 5 };
const STAGES = ['approach', 'undertaking', 'securing'] as const;
/** Short sample of failure details for the check line. */
const sample = (xs: unknown[]) => (xs.length ? `${xs.length}: ${JSON.stringify(xs.slice(0, 4))}` : undefined);

type AjvInstance = { compile: (s: object) => ((d: unknown) => boolean) & { errors?: { instancePath: string; message?: string; params?: Record<string, unknown> }[] | null } };
const newAjv = () => new (Ajv2020 as unknown as new (opts?: object) => AjvInstance)({ allErrors: true, strict: false });

/**
 * Compile the closed per-type primitive payload definitions from primitives.ts (DAT-N1) into a checker returning
 * readable errors (empty = valid). Shared `$defs` (capability/clause/keyword) are taken from the card schema.
 */
export function primitivePayloadChecker(cardSchema: { $defs?: Record<string, unknown> }): (primitive: unknown) => string[] {
  const check = newAjv().compile({ $defs: { ...(cardSchema.$defs ?? {}), effect: effectSchema() }, $ref: '#/$defs/effect' });
  const NOISE = /must match "then" schema|must match exactly one schema in oneOf|must match a schema in anyOf/;
  return (primitive) => check(primitive) ? [] : (check.errors ?? [])
    .filter((e) => !NOISE.test(e.message ?? ''))
    .map((e) => `${e.instancePath || '/'} ${e.message}${e.params && 'additionalProperty' in e.params ? ` (${String(e.params.additionalProperty)})` : ''}`);
}

export function validateData(opts: ValidateOptions = {}): DataValidationResult {
  const dataDir = opts.dataDir ?? resolve(packageRoot, 'data');
  const schemaDir = opts.schemaDir ?? resolve(packageRoot, 'schema');
  const db = CardDatabase.load(dataDir);
  const checks: DataValidationResult['checks'] = [];
  const errors: string[] = [];
  const add = (name: string, ok: boolean, detail?: string) => { checks.push({ name, ok, ...(detail ? { detail } : {}) }); if (!ok) errors.push(name + (detail ? `: ${detail}` : '')); };
  /** Cross-reference check: passes when the collected problem list is empty. */
  const none = (name: string, problems: unknown[]) => add(name, problems.length === 0, sample(problems));

  const cards = JSON.parse(readFileSync(resolve(dataDir, 'cards.json'), 'utf8'));
  const situations = JSON.parse(readFileSync(resolve(dataDir, 'situations.json'), 'utf8'));
  const AjvCtor = Ajv2020 as unknown as new (opts?: object) => { validate: (schema: object, data: unknown) => boolean; errors?: unknown[] };
  const ajv = new AjvCtor({ allErrors: true, strict: false });
  (addFormats as unknown as (a: unknown) => unknown)(ajv);
  const cardSchema = JSON.parse(readFileSync(resolve(schemaDir, 'card.schema.json'), 'utf8'));
  add('schema cards', ajv.validate(cardSchema, cards));
  add('schema situations', ajv.validate(JSON.parse(readFileSync(resolve(schemaDir, 'situation.schema.json'), 'utf8')), situations));

  // Counts are derived from the card entries themselves; the extractor's meta.counts is cross-checked against
  // the derived figure as a second, independent check (a stale meta block fails the gate too).
  type RawCard = Record<string, any> & { id: string; family: string; kind?: string; countsToward?: string; deck?: string | null; copies?: number };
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
  {
    const copiesIn = (d: string, fam: string) => deck(d as 'troupe').filter((c) => c.family === fam).reduce((n, c) => n + copiesOf(c), 0);
    const namesIn = (d: string, fam: string) => deck(d as 'troupe').filter((c) => c.family === fam).length;
    const t = counts.decks?.troupe ?? {};
    const w = counts.decks?.world ?? {};
    const sub: [string, number, unknown][] = [
      ['troupe.tools', namesIn('troupe', 'tool'), t.tools], ['troupe.toolCopies', copiesIn('troupe', 'tool'), t.toolCopies],
      ['troupe.plans', namesIn('troupe', 'troupePlan'), t.plans], ['troupe.planCopies', copiesIn('troupe', 'troupePlan'), t.planCopies],
      ['world.powers', copiesIn('world', 'worldPower'), w.powers], ['world.plans', namesIn('world', 'worldPlan'), w.plans],
      ['world.planCopies', copiesIn('world', 'worldPlan'), w.planCopies], ['world.permanents', copiesIn('world', 'attachedPermanent'), w.permanents],
    ];
    none('meta.counts.decks sub-counts agree with the entries', sub.filter(([, actual, m]) => actual !== m));
  }
  derived('6 starting crew', db.cardsByFamily('crew').length, 6, counts.byFamily?.crew);
  derived('16 specialists', db.cardsByFamily('specialist').length, 16, counts.byFamily?.specialist);
  derived('28 holdings', db.cardsByFamily('holding').length, 28, counts.byFamily?.holding);
  derived('4 attached permanents', db.cardsByFamily('attachedPermanent').length, 4, counts.byFamily?.attachedPermanent);
  derived('4 token-only powers', db.cards.filter((c) => c.family === 'worldPower' && c.countsToward === 'referenceCard').length, 4, counts.referenceBreakdown?.tokenOnlyPowers);
  {
    const families = [...new Set(raw.map((c) => c.family))].sort();
    const listed = Object.keys(counts.byFamily ?? {}).sort();
    add('meta.counts.byFamily lists exactly the families present', listed.join() === families.join(), `meta [${listed.join()}] vs data [${families.join()}]`);
  }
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

  // ---- cross-reference / cross-field invariants (ported from systems/data/tools/validate.py) ----
  const byId = new Map(raw.map((c) => [c.id, c]));
  const sits = situations.situations as Record<string, any>[];

  {
    const cardSitIds = new Set(raw.filter((c) => c.family === 'situation').map((c) => c.id));
    const dataSitIds = new Set(sits.map((s) => s.id as string));
    none('situation card ids = situations.json ids', [
      ...[...cardSitIds].filter((id) => !dataSitIds.has(id)).map((id) => ['card without situation', id]),
      ...[...dataSitIds].filter((id) => !cardSitIds.has(id)).map((id) => ['situation without card', id]),
    ]);
  }

  // Family/kind <-> deck <-> countsToward <-> controller <-> copies coupling.
  {
    const bad: unknown[] = [];
    for (const c of raw) {
      const contract = FAMILY_CONTRACTS[`${c.family}:${c.kind}`];
      if (!contract) { bad.push([c.id, 'family:kind', `${c.family}:${c.kind}`]); continue; }
      if ((c.deck ?? null) !== contract.deck) bad.push([c.id, 'deck', c.deck]);
      if (c.countsToward !== contract.countsToward) bad.push([c.id, 'countsToward', c.countsToward]);
      const controller = contract.controller === 'side' ? c.side : contract.controller;
      if (!controller || c.controller !== controller) bad.push([c.id, 'controller', c.controller]);
      const copies = c.copies;
      if (!Number.isInteger(copies) || (contract.deckCard ? copies! < 1 || copies! > 3 : copies !== 1)) bad.push([c.id, 'copies', copies]);
    }
    none('family/kind/deck/countsToward/controller/copies coupling', bad);
  }

  none('card keywords in RC1.0 vocabulary', raw.flatMap((c) => ((c.keywords ?? []) as string[]).filter((k) => !CARD_KEYWORDS.includes(k)).map((k) => [c.id, k])));
  none('factioned cards carry a valid factionId', raw.filter((c) => c.faction && !FACTION_IDS.includes(c.factionId)).map((c) => [c.id, c.factionId]));

  {
    const bad: unknown[] = [];
    for (const c of raw) {
      const prims = c.behaviour?.primitives;
      if (!Array.isArray(prims) || prims.length === 0) { bad.push([c.id, 'no primitives']); continue; }
      for (const p of prims) {
        if (!p || typeof p !== 'object' || typeof p.type !== 'string') bad.push([c.id, 'untyped primitive']);
        else if (!PRIMITIVE_TYPES.includes(p.type)) bad.push([c.id, 'unknown primitive type', p.type]);
      }
    }
    none('behaviour primitives typed from the known vocabulary', bad);
  }

  // DAT-N1: every primitive's payload against its closed per-type definition, compiled from primitives.ts (not from the
  // schema file, which mirrors it). Shared $defs (capability/clause/keyword) come from card.schema.json.
  {
    const check = primitivePayloadChecker(cardSchema);
    const bad: unknown[] = [];
    for (const c of raw) {
      ((c.behaviour?.primitives ?? []) as unknown[]).forEach((p, i) => {
        const errs = check(p);
        if (errs.length) bad.push([c.id, i, (p as { type?: unknown })?.type, errs.slice(0, 2).join('; ')]);
      });
    }
    none('behaviour primitive payloads match their closed per-type definition', bad);
  }

  // Profile primitives restate card fields the engine also reads (toolProfile.contribution drives tool contributions,
  // challenge.ts toolCapabilities); the two copies must agree.
  {
    const bad: unknown[] = [];
    const j = (x: unknown) => JSON.stringify(x ?? null);
    const norm = (g: Record<string, any> | undefined) => g && j({ name: g.name, keywords: g.keywords ?? [], options: g.options ?? [], capabilityChoice: g.capabilityChoice ?? null, interventionRestriction: g.interventionRestriction ?? null });
    for (const c of raw) {
      for (const p of (c.behaviour?.primitives ?? []) as Record<string, any>[]) {
        if (p.type === 'toolProfile' && j(p.contribution) !== j(c.contribution)) bad.push([c.id, 'toolProfile.contribution != contribution']);
        if (p.type === 'anchor' && j(p.clauses) !== j(c.anchor)) bad.push([c.id, 'anchor.clauses != anchor']);
        if (p.type === 'creatureProfile' && (j(p.capabilities) !== j(c.capabilities) || p.effort !== c.effort)) bad.push([c.id, 'creatureProfile != capabilities/effort']);
        if (p.type === 'holdingProfile' && norm(p.grogProfile) !== norm(c.grogProfile)) bad.push([c.id, 'holdingProfile.grogProfile != grogProfile']);
      }
      if (c.family === 'tool' && !(c.behaviour?.primitives ?? []).some((p: { type?: string }) => p.type === 'toolProfile')) bad.push([c.id, 'tool without toolProfile']);
    }
    none('profile primitives agree with the card fields they restate', bad);
  }

  none('rulesName alias equals name on every definition', raw.filter((c) => c.rulesName !== c.name).map((c) => c.id));

  // N2: faction name <-> id is one fixed mapping across cards, Situation districts and grog escalation entries
  // (the engine keys district rules on district.factionId: phases.ts Failing Market / Common Opinion).
  {
    const bad: unknown[] = [];
    const pair = (where: string, name: unknown, id: unknown) => { if (FACTION_NAMES[String(name)] !== id) bad.push([where, name, id]); };
    for (const c of raw) if (c.faction || c.factionId) pair(c.id, c.faction, c.factionId);
    for (const s of sits) {
      pair(`${s.id} district`, s.district?.faction, s.district?.factionId);
      for (const e of s.escalation as Record<string, any>[]) if (e.type === 'grog') pair(`${s.id} grog`, e.faction, e.factionId);
    }
    none('faction names and factionIds agree (cards, districts, grog escalation)', bad);
  }

  // N2: power-token profiles: arrival sources are exactly the Situations whose escalation lists that power, and the
  // tokenCopy flag marks exactly the non-token-only profiles.
  {
    const bad: unknown[] = [];
    const defs = ((cards.meta?.powerTokenDefinitions ?? []) as Record<string, any>[]);
    const fromEscalation = new Map<string, Set<string>>();
    for (const s of sits) for (const e of s.escalation as Record<string, any>[]) if (e.type === 'powerToken') {
      if (!fromEscalation.has(e.name)) fromEscalation.set(e.name, new Set());
      fromEscalation.get(e.name)!.add(s.name);
    }
    for (const t of defs) {
      const listed = [...(t.arrivalSources ?? [])].sort().join(' | ');
      const actual = [...(fromEscalation.get(t.rulesName) ?? [])].sort().join(' | ');
      if (!listed || listed !== actual) bad.push([t.rulesName, 'arrivalSources', listed, 'escalation', actual]);
      const id = t.tokenOnly ? t.definitionId : t.cardDefinitionId;
      const card = byId.get(id ?? '');
      if (!card || card.family !== 'worldPower' || card.rulesName !== t.rulesName) bad.push([t.rulesName, 'definition id', id]);
    }
    for (const name of fromEscalation.keys()) if (!defs.some((t) => t.rulesName === name)) bad.push([name, 'no token definition']);
    const flagged = raw.filter((c) => c.tokenCopy).map((c) => c.rulesName).sort().join();
    const copies = defs.filter((t) => !t.tokenOnly).map((t) => t.rulesName).sort().join();
    if (flagged !== copies) bad.push(['tokenCopy flags', flagged, 'vs', copies]);
    none('power-token profiles: arrivalSources and tokenCopy flags match escalation', bad);
  }

  // N2: Situation fields derived from other printed fields: quiet <=> no escalation; keywords = panel-granted keywords.
  {
    const bad: unknown[] = [];
    for (const s of sits) {
      if (s.quiet !== ((s.escalation as unknown[]).length === 0)) bad.push([s.id, 'quiet', s.quiet]);
      const granted = [...new Set((s.positions as Record<string, any>[]).map((p) => p.panelEffect?.grantsKeyword).filter(Boolean))].sort();
      if ([...(s.keywords ?? [])].sort().join() !== granted.join()) bad.push([s.id, 'keywords', s.keywords, granted]);
    }
    none('situation quiet/keywords derived from escalation and panels', bad);
  }

  {
    const bad: unknown[] = [];
    for (const c of raw) {
      if (c.family === 'specialist' && !(Array.isArray(c.anchor) && c.anchor.length > 0 && c.window && c.payment)) bad.push([c.id, 'specialist anchor/window/payment']);
      if (c.family === 'tool' && !(Array.isArray(c.contribution) && c.contribution.length > 0)) bad.push([c.id, 'tool contribution']);
      if (c.family === 'situation' && !(c.tier && c.finalPosition && c.detail)) bad.push([c.id, 'situation summary']);
      if (c.family === 'worldPower' && !(c.intervention && c.drive && Array.isArray(c.anchor) && c.anchor.length > 0)) bad.push([c.id, 'power profile']);
      if (c.family === 'holding' && !(c.grogProfile?.name && (c.side === 'troupe' || c.side === 'world'))) bad.push([c.id, 'holding profile/side']);
      if (c.family === 'crew' && !(Array.isArray(c.capabilities) && c.capabilities.length > 0 && c.effort > 0)) bad.push([c.id, 'crew capabilities/effort']);
      if (c.family === 'attachedPermanent' && !(c.attachText && c.effectText)) bad.push([c.id, 'attach text']);
      if ((c.family === 'troupePlan' || c.family === 'worldPlan') && !(c.window && c.bodyText)) bad.push([c.id, 'plan window/body']);
    }
    none('per-family required payload fields', bad);
  }

  // Rewards: holdingId resolves to a holding of the winning side; outcome/winner coherent; convenience fields agree.
  {
    const bad: unknown[] = [];
    for (const s of sits) {
      const r = s.reward;
      const sec = s.securedReward ?? null;
      const wc = s.worldConcludedReward ?? null;
      if (!r) { if (sec || wc) bad.push([s.id, 'convenience reward without reward']); continue; }
      const h = byId.get(r.holdingId);
      if (!h || h.family !== 'holding') { bad.push([s.id, 'holdingId does not resolve to a holding', r.holdingId]); continue; }
      if (h.rulesName !== r.holdingName) bad.push([s.id, 'holdingName mismatch', r.holdingName]);
      const side = r.outcome === 'secured' ? 'troupe' : r.outcome === 'worldConcluded' ? 'world' : null;
      if (!side || r.winner !== side || h.side !== side) bad.push([s.id, 'outcome/winner/side', r.outcome, r.winner, h.side]);
      const [mine, other] = r.outcome === 'secured' ? [sec, wc] : [wc, sec];
      if (!mine || mine.holdingId !== r.holdingId || mine.holdingName !== r.holdingName || other) bad.push([s.id, 'securedReward/worldConcludedReward disagree with reward']);
    }
    none('rewards resolve to correct-side holdings (outcome/winner coherent)', bad);
  }

  // Escalation: every reference resolves to a definition of the right family/role.
  {
    const bad: unknown[] = [];
    for (const s of sits) {
      for (const e of s.escalation as Record<string, any>[]) {
        if (e.type === 'musterPoint') {
          const h = byId.get(e.holdingId ?? '');
          if (!h || h.family !== 'holding' || h.side !== 'world' || !(h.roles ?? []).includes('musterPoint') || h.rulesName !== e.holdingName) bad.push([s.id, 'muster', e.holdingId]);
        } else if (e.type === 'specialistToken') {
          const c = byId.get(e.specialistId ?? '');
          if (!c || c.family !== 'specialist' || c.rulesName !== e.name) bad.push([s.id, 'specialist', e.specialistId]);
        } else if (e.type === 'powerToken') {
          const c = byId.get(e.powerId ?? '');
          if (!c || c.family !== 'worldPower' || c.rulesName !== e.name) bad.push([s.id, 'power', e.powerId]);
        } else if (e.type === 'grog') {
          if (!e.faction || !FACTION_IDS.includes(e.factionId)) bad.push([s.id, 'grog faction', e.factionId]);
        }
        if (!((ROMAN[e.position] ?? 99) <= (ROMAN[s.finalPosition] ?? 0))) bad.push([s.id, 'escalation position beyond final', e.position]);
        if ('atFinalPosition' in e && !(e.atFinalPosition === true && e.type === 'powerToken' && e.position === s.finalPosition)) bad.push([s.id, 'atFinalPosition', e.position]);
      }
    }
    none('escalation entries resolve to existing definitions', bad);
  }

  none('escalation printed budgets (minor <=2 & no power; major <=3 & <=1 power)', sits.flatMap((s) => {
    const powers = (s.escalation as { type: string }[]).filter((e) => e.type === 'powerToken').length;
    const n = s.escalation.length;
    return (s.tier === 'minor' && (n > 2 || powers > 0)) || (s.tier === 'major' && (n > 3 || powers > 1)) ? [[s.id, s.tier, n, powers]] : [];
  }));

  {
    const musterRows = raw.filter((c) => c.family === 'holding' && c.side === 'world' && (c.roles ?? []).includes('musterPoint'));
    const perFaction = new Map<string, number>();
    for (const h of musterRows) perFaction.set(h.factionId ?? '', (perFaction.get(h.factionId ?? '') ?? 0) + 1);
    const referenced = new Set(sits.flatMap((s) => (s.escalation as Record<string, any>[]).filter((e) => e.type === 'musterPoint').map((e) => e.holdingId)));
    none('one World muster row per faction, each on a Situation', [
      ...(musterRows.length === 8 ? [] : [['muster rows', musterRows.length]]),
      ...[...perFaction].filter(([f, n]) => !FACTION_IDS.includes(f) || n !== 1).map(([f, n]) => ['faction', f, n]),
      ...musterRows.filter((h) => !referenced.has(h.id)).map((h) => ['unreferenced muster', h.id]),
    ]);
  }

  // Panel / track invariants: finalPosition <-> row count, tier tight rule, Hold, final/tight flags, hard/closed routes.
  {
    const bad: unknown[] = [];
    for (const s of sits) {
      const final = ROMAN[s.finalPosition] ?? 0;
      const tight = ROMAN[s.tightFrom] ?? 0;
      const positions = s.positions as Record<string, any>[];
      if (positions.length !== final) { bad.push([s.id, 'panel count != finalPosition', positions.length, s.finalPosition]); continue; }
      if (positions.map((p) => p.position).join() !== ['I', 'II', 'III', 'IV', 'V'].slice(0, final).join()) bad.push([s.id, 'position sequence']);
      if (s.tier === 'minor' && (s.finalPosition !== 'IV' || s.tightFrom !== 'III')) bad.push([s.id, 'minor tier rule']);
      if (s.tier === 'major' && s.tightFrom !== 'II') bad.push([s.id, 'major tight rule']);
      if (s.holdPosition === null) { if (s.holdIncome) bad.push([s.id, 'Hold: none with income']); }
      else if (ROMAN[s.holdPosition] !== final - 1) bad.push([s.id, 'holdPosition != final-1']);
      for (const p of positions) {
        if (p.index !== ROMAN[p.position]) bad.push([s.id, p.position, 'index']);
        if (p.tight !== (p.index >= tight)) bad.push([s.id, p.position, 'tight flag']);
        if (p.final !== (p.index === final)) bad.push([s.id, p.position, 'final flag']);
        for (const stage of STAGES) {
          const routes = p.routes?.[stage] as Record<string, any> | undefined;
          if (!routes) { bad.push([s.id, p.position, stage, 'missing routes']); continue; }
          const hard = Object.keys(routes).filter((k) => routes[k].hard);
          if (hard.length !== 1 || hard[0] !== s.hardRoutes?.[stage]) bad.push([s.id, p.position, stage, 'hard route vs hardRoutes']);
          for (const [k, r] of Object.entries(routes)) {
            const caps = (r.capabilities ?? []) as { capability: string; level: number }[];
            if (caps.length < 1 || caps.length > 3) bad.push([s.id, p.position, stage, k, 'clause count']);
            if (new Set(caps.map((c) => c.capability)).size !== caps.length) bad.push([s.id, p.position, stage, k, 'duplicate capability']);
            if (caps.some((c) => !CAPABILITIES.includes(c.capability) || c.level < 1 || c.level > 3)) bad.push([s.id, p.position, stage, k, 'clause']);
            const expectClosed = p.index >= tight && k !== s.hardRoutes?.[stage];
            if (r.closed !== expectClosed) bad.push([s.id, p.position, stage, k, p.index < tight ? 'closed before tight' : 'closed set']);
          }
        }
        const same = p.panelEffect?.sameAs;
        if (same) {
          const ref = positions.find((q) => q.position === same);
          if (!ref?.panelEffect || ref.panelEffect.sameAs) bad.push([s.id, p.position, 'panelEffect sameAs unresolved']);
        }
      }
    }
    none('panels valid (finalPosition, tier/tight/Hold, final/tight flags, hardRoutes/closed routes, clauses)', bad);
  }

  return { ok: errors.length === 0, checks, errors };
}
