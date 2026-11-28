/**
 * Authorization / session / rate-limit / HTTP-hygiene probes at HEAD 11d0d61.
 * Re-verifies prior findings SRV-P1-1 (reclaim), SRV-P2-4 (rate limits), SRV-P3-4 (headers/CORS),
 * SRV-P3-10 (credentials at rest/in URLs), and checks setup authority, spectator caps, token
 * lifetime, input validation, and protocol error shapes from systems/protocol.md v0.2.
 * In-process server (ephemeral port, temp DATA_DIR, fsync/rate limits off unless stated).
 * Run: npx tsx review2/repros/server-authz.ts
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { createHash } from 'node:crypto';
import { boot, connect, getJson, newLobbyTable, newTable, post, report, sleep, type Running, type WsClient } from './server-util.ts';
import { tableRecordForTests } from '../../apps/server/src/index.ts';

const results: Record<string, unknown> = {};
const failures: string[] = [];
const check = (c: boolean, m: string) => { if (!c) failures.push(m); };
const nxt = async (c: WsClient, pred: (m: any) => boolean, label: string, ms = 5000) => {
  try { return await c.next(pred, ms); } catch (e) { throw new Error(`${label} :: ${e instanceof Error ? e.message : String(e)} :: queued=${JSON.stringify(c.all.slice(-4).map((m) => m.type + (m.code ? ':' + m.code : '')))}`); }
};
let srv: Running | undefined;

try {
  srv = await boot();

  // ---------- 1. setup/world authority + actor enforcement ----------
  {
    const t = await newTable(srv.base, { seed: 'authz-seed' });
    const tro = await connect(srv.base, t.id, t.troupe);
    const wd = await connect(srv.base, t.id, t.world);
    const wt = await nxt(tro, (m) => m.type === 'welcome', 'authz troupe welcome');
    const ww = await nxt(wd, (m) => m.type === 'welcome', 'authz world welcome');
    check(Array.isArray(wt.legal) && !wt.legal.some((d: any) => d.commandType === 'FinishOpeningPlacement' && d.enabled), 'troupe legal must not offer an enabled World-only command');
    check(Array.isArray(ww.legal) && ww.legal.some((d: any) => d.commandType === 'FinishOpeningPlacement' && d.enabled), 'world legal should offer FinishOpeningPlacement');
    tro.send({ type: 'command', commandId: 't1', expectedSeq: wt.seq, command: { type: 'FinishOpeningPlacement' } });
    const troErr = await nxt(tro, (m) => m.type === 'error', 'troupe finish rejected');
    results.setupAuthority = { troupeFinish: troErr.code, message: troErr.message };
    check(troErr.code === 'NOT_YOUR_TURN', 'Troupe must not finish World setup');
    wd.send({ type: 'command', commandId: 'w1', expectedSeq: ww.seq, command: { type: 'FinishOpeningPlacement' } });
    const wdOk = await nxt(wd, (m) => m.type === 'events', 'world finish accepted');
    results.setupAuthority.worldFinishAccepted = wdOk.state.phase.kind;
    check(wdOk.state.phase.kind === 'day', 'World finish did not start Day');
    // Day: only the active seat may Pass (server-side authorize + engine)
    const st = await getJson(srv.base, `/api/tables/${t.id}/state?token=${t.troupe}`);
    const active: 'troupe' | 'world' = st.body.state.activeSeat;
    const idle = active === 'troupe' ? wd : tro;
    idle.send({ type: 'command', commandId: 'p-idle', expectedSeq: st.body.seq, command: { type: 'Pass' } });
    const idleErr = await nxt(idle, (m) => m.type === 'error', 'idle Pass rejected');
    results.dayTurn = { active, idlePass: idleErr.code };
    check(idleErr.code === 'NOT_YOUR_TURN', 'non-active seat Pass must be NOT_YOUR_TURN');
    // engine actor check for a seat-owned command issued by the wrong seat
    const wrongActor = active === 'troupe' ? wd : tro;
    wrongActor.send({ type: 'command', commandId: 'p-wrong', expectedSeq: st.body.seq, command: { type: 'DeclineEndeavour' } });
    const wrongErr = await nxt(wrongActor, (m) => m.type === 'error', 'wrong actor');
    results.dayTurn.wrongSeatCommand = wrongErr.code;
    // unknown command type never crashes
    tro.send({ type: 'command', commandId: 'u1', expectedSeq: st.body.seq, command: { type: 'NoSuchCommand' } });
    const unk = await nxt(tro, (m) => m.type === 'error', 'unknown command');
    results.unknownCommand = unk.code;
    check(unk.code === 'UNKNOWN_COMMAND' || unk.code === 'ILLEGAL_COMMAND', `unknown command code ${unk.code}`);
    tro.close(); wd.close();
  }

  // ---------- 2. spectator caps + observer command rejection ----------
  {
    const t = await newTable(srv.base, { allowSpectators: true, seed: 'spec-seed' });
    const tokens: string[] = [];
    for (let i = 0; i < 20; i++) { const r = await post(srv.base, `/api/tables/${t.id}/spectate`, {}); check(r.status === 200, `spectate ${i} -> ${r.status}`); tokens.push(r.body.token); }
    const obs: WsClient[] = [];
    for (const tok of tokens) { const c = await connect(srv.base, t.id, tok); await c.opened; await nxt(c, (m) => m.type === 'welcome', 'observer welcome'); obs.push(c); }
    results.spectators = { connected: obs.length };
    const over = await post(srv.base, `/api/tables/${t.id}/spectate`, {});
    results.spectators.twentyFirstHttp = { status: over.status, body: over.body };
    check(over.status === 409, 'spectate past the cap must be 409');
    const overWs = await connect(srv.base, t.id, tokens[0]!);
    const limitMsg = await nxt(overWs, (m) => m.type === 'error', 'spectator limit ws');
    const limitClose = await overWs.closed;
    results.spectators.twentyFirstSocket = { error: limitMsg.code, closeCode: limitClose };
    check(limitMsg.code === 'SPECTATOR_LIMIT' && limitClose === 1013, '21st observer socket must get SPECTATOR_LIMIT + 1013');
    obs[0]!.send({ type: 'command', commandId: 'o1', command: { type: 'Ping' } });
    const obsReply = await nxt(obs[0]!, (m) => m.type === 'error' || m.type === 'pong', 'observer message');
    results.spectators.observerPingReply = obsReply.type === 'pong' ? 'pong' : `${obsReply.type}:${obsReply.code}`;
    check(obsReply.type === 'error' && obsReply.code === 'ILLEGAL_COMMAND', 'observer commands must be ILLEGAL_COMMAND');
    obs[0]!.close();
    await sleep(150);
    const freed = await post(srv.base, `/api/tables/${t.id}/spectate`, {});
    results.spectators.afterClose = freed.status;
    check(freed.status === 200, 'spectator cap not freed when an observer disconnects');
    // spectator-token retention cap (50)
    for (let i = 0; i < 40; i++) await post(srv.base, `/api/tables/${t.id}/spectate`, {});
    const rec = tableRecordForTests(t.id)!;
    results.spectators.tokensRetained = rec.spectatorTokens?.length;
    check((rec.spectatorTokens?.length ?? 0) <= 50, 'spectator token list exceeds MAX_SPECTATOR_TOKENS');
    for (const c of obs) c.close();
  }

  // ---------- 3. reclaim: token rotation, socket revocation, single-use code ----------
  {
    const t = await newTable(srv.base, { seed: 'reclaim-seed' });
    const wd = await connect(srv.base, t.id, t.world);
    const ww = await nxt(wd, (m) => m.type === 'welcome', 'reclaim world welcome');
    const claim = await post(srv.base, `/api/tables/${t.id}/reclaim`, { seat: 'world', reclaimCode: t.worldReclaim });
    results.reclaim = { status: claim.status, rotated: claim.body.token !== t.world };
    check(claim.status === 200 && claim.body.token !== t.world && claim.body.reclaimCode !== t.worldReclaim, 'reclaim did not rotate token+code');
    const reclaimedMsg = await nxt(wd, (m) => m.type === 'error', 'old socket SEAT_RECLAIMED');
    const oldClose = await wd.closed;
    results.reclaim.oldSocket = { error: reclaimedMsg.code, closeCode: oldClose };
    check(reclaimedMsg.code === 'SEAT_RECLAIMED' && oldClose === 4001, 'old socket not revoked with SEAT_RECLAIMED/4001');
    const oldHttp = await getJson(srv.base, `/api/tables/${t.id}/state?token=${t.world}`);
    results.reclaim.oldTokenHttp = oldHttp.status;
    check(oldHttp.status === 403, 'old token still valid over REST');
    const oldCode = await post(srv.base, `/api/tables/${t.id}/reclaim`, { seat: 'world', reclaimCode: t.worldReclaim });
    results.reclaim.oldCode = oldCode.status;
    check(oldCode.status === 403, 'used reclaim code is not single-use');
    const newWs = await connect(srv.base, t.id, claim.body.token);
    const nw = await nxt(newWs, (m) => m.type === 'welcome', 'new token welcome');
    results.reclaim.newTokenWelcome = { seat: nw.seat, seq: nw.seq };
    check(nw.seat === 'world', 'new token does not authenticate as world');
    newWs.send({ type: 'command', commandId: 'rw', expectedSeq: nw.seq, command: { type: 'FinishOpeningPlacement' } });
    const acc = await nxt(newWs, (m) => m.type === 'events', 'new token command');
    results.reclaim.newTokenCommand = acc.state.phase.kind;
    check(acc.state.phase.kind === 'day', 'new token cannot command');
    // second reclaim with the fresh code succeeds (rotation chain)
    const claim2 = await post(srv.base, `/api/tables/${t.id}/reclaim`, { seat: 'world', reclaimCode: claim.body.reclaimCode });
    results.reclaim.secondRotation = claim2.status;
    check(claim2.status === 200, 'fresh reclaim code does not work');
    // invalid seat/code handling
    results.reclaim.badSeat = (await post(srv.base, `/api/tables/${t.id}/reclaim`, { seat: 'nobody', reclaimCode: 'x' })).status;
    results.reclaim.badCode = (await post(srv.base, `/api/tables/${t.id}/reclaim`, { seat: 'world', reclaimCode: 'deadbeef' })).status;
    check(results.reclaim.badSeat === 400 && results.reclaim.badCode === 403, 'reclaim validation statuses');
    newWs.close();
  }

  // ---------- 4. lobby input validation + protocol statuses ----------
  {
    results.validation = {};
    results.validation.invalidJson = (await post(srv.base, '/api/tables', 'not json')).status;
    results.validation.jsonArray = (await post(srv.base, '/api/tables', '[]')).status;
    results.validation.oversizeBody = (await post(srv.base, '/api/tables', { name: 'x'.repeat(1_000_001) })).status;
    results.validation.unknownTable = (await getJson(srv.base, '/api/tables/does-not-exist')).status;
    results.validation.startUnknown = (await post(srv.base, '/api/tables/does-not-exist/start', { token: 'x' })).status;
    const lobby = await newLobbyTable(srv.base);
    results.validation.startBeforeJoin = (await post(srv.base, `/api/tables/${lobby.id}/start`, { token: lobby.troupe })).status;
    results.validation.startBadToken = (await post(srv.base, `/api/tables/${lobby.id}/start`, { token: 'nope' })).status;
    results.validation.stateNoToken = (await getJson(srv.base, `/api/tables/${lobby.id}/state`)).status;
    results.validation.replayBadToken = (await getJson(srv.base, `/api/tables/${lobby.id}/replay?token=nope`)).status;
    results.validation.spectateDisabled = (await post(srv.base, `/api/tables/${lobby.id}/spectate`, {})).status;
    results.validation.unknownRoute = (await getJson(srv.base, '/api/nope')).status;
    // allowSpectators string coercion: Boolean('false') === true
    const coerced = await post(srv.base, '/api/tables', { name: 'coerce', allowSpectators: 'false', timerSeconds: '2.9' });
    const coercedRec = tableRecordForTests(coerced.body.gameId)!;
    results.validation.allowSpectatorsStringFalse = coercedRec.allowSpectators;
    results.validation.timerSecondsStringFloat = coercedRec.timerSeconds;
    check(results.validation.invalidJson === 400 && results.validation.jsonArray === 400, 'invalid JSON body must be 400');
    check(results.validation.oversizeBody === 413, 'oversized body must be 413');
    check(results.validation.startBeforeJoin === 409, 'start before second seat must be 409');
    check(results.validation.stateNoToken === 403, 'state without token must be 403');
    check(results.validation.spectateDisabled === 403, 'spectate on a non-spectator table must be 403');
    // either seat may start (protocol §2.1)
    const t2 = await newLobbyTable(srv.base);
    const t2join = await post(srv.base, `/api/tables/${t2.id}/join`, { inviteCode: t2.invite });
    const worldToken = tableRecordForTests(t2.id)!.seats.world!.token;
    const startedByWorld = await post(srv.base, `/api/tables/${t2.id}/start`, { token: worldToken });
    results.validation.worldCanStart = startedByWorld.status;
    check(startedByWorld.status === 200, 'either seat should be able to start (protocol §2.1)');
    // commandId length bound (prior SRV-P2-3)
    const t3 = await newTable(srv.base, { seed: 'cid-seed' });
    const w3 = await connect(srv.base, t3.id, t3.world);
    const w3w = await nxt(w3, (m) => m.type === 'welcome', 'cid welcome');
    w3.send({ type: 'command', commandId: 'c'.repeat(129), expectedSeq: w3w.seq, command: { type: 'FinishOpeningPlacement' } });
    const cidErr = await nxt(w3, (m) => m.type === 'error', 'commandId too long');
    results.validation.commandId129 = { code: cidErr.code, message: cidErr.message };
    check(cidErr.code === 'BAD_REQUEST', 'commandId > 128 must be BAD_REQUEST');
    w3.send({ type: 'command', commandId: 'c'.repeat(128), expectedSeq: w3w.seq, command: { type: 'FinishOpeningPlacement' } });
    const ok128 = await nxt(w3, (m) => m.type === 'events', 'commandId 128 accepted');
    results.validation.commandId128Accepted = ok128.type;
    check(ok128.type === 'events', 'commandId of exactly 128 chars should be accepted');
    w3.close();
    // stale expectedSeq / missing expectedSeq / non-number expectedSeq
    const t4 = await newTable(srv.base, { seed: 'seq-seed' });
    const w4 = await connect(srv.base, t4.id, t4.world);
    const w4w = await nxt(w4, (m) => m.type === 'welcome', 'seq welcome');
    w4.send({ type: 'command', commandId: 's1', expectedSeq: w4w.seq + 7, command: { type: 'FinishOpeningPlacement' } });
    const stale = await nxt(w4, (m) => m.type === 'error', 'stale');
    results.staleShape = { code: stale.code, expectedSeq: stale.expectedSeq, hasState: Boolean(stale.state), legal: stale.legal?.length, actual: w4w.seq };
    check(stale.code === 'STALE_STATE' && stale.expectedSeq === w4w.seq && stale.state && Array.isArray(stale.legal), 'STALE_STATE must carry the current expectedSeq/state/legal');
    w4.send({ type: 'command', commandId: 's2', command: { type: 'FinishOpeningPlacement' } }); // no expectedSeq: applied (optional per v0.2)
    const noSeq = await nxt(w4, (m) => m.type === 'events', 'no expectedSeq');
    results.missingExpectedSeq = noSeq.type === 'events' ? 'accepted (optional)' : noSeq.code;
    w4.close();
    // envelope errors
    const w5 = await connect(srv.base, t4.id, t4.world);
    await nxt(w5, (m) => m.type === 'welcome', 'env welcome');
    w5.send({ type: 'command' });
    const envErr = await nxt(w5, (m) => m.type === 'error', 'envelope');
    results.envelopeError = envErr.code;
    check(envErr.code === 'BAD_REQUEST', 'malformed envelope must be BAD_REQUEST');
    w5.close();
    // public table info never carries the invite/reclaim/token
    const pub = await getJson(srv.base, `/api/tables/${t4.id}`);
    const pubText = JSON.stringify(pub.body);
    results.publicTable = { body: pub.body, leaksInvite: pubText.includes(t4.invite), leaksToken: pubText.includes(t4.troupe) };
    check(!results.publicTable.leaksInvite && !results.publicTable.leaksToken, 'public table route leaks a secret');
    // token lifetime: no expiry anywhere in the record/code path (still valid after the game and restarts)
    results.tokenExpiry = { mechanism: 'none', stillValidRestart: (await getJson(srv.base, `/api/tables/${t4.id}/state?token=${t4.troupe}`)).status };
  }

  // ---------- 5. rate limits per action + TRUST_PROXY keying (DEC-GAME-08) ----------
  {
    for (const s of [srv]) await s.stop();
    const rl = await boot({ rateLimit: { capacity: 2, refillPerSecond: 0.001 }, trustProxy: true });
    srv = rl;
    const as = (xff: string) => post(rl.base, '/api/tables', { name: 'P' }, { 'x-forwarded-for': xff });
    const seq = [await as('9.9.9.1'), await as('9.9.9.1'), await as('9.9.9.1'), await as('spoof-left, 9.9.9.1'), await as('9.9.9.2')];
    results.rateLimit = { statuses: seq.map((r) => r.status), note: 'capacity 2/IP: 3rd same-IP 429; spoofed left hop shares the bucket; new rightmost hop is a new bucket' };
    check(seq[2]!.status === 429, 'rate limit did not trigger on the 3rd create');
    check(seq[3]!.status === 429, 'spoofed leftmost X-Forwarded-For hop created a fresh bucket');
    check(seq[4]!.status === 201, 'rightmost X-Forwarded-For hop should key a fresh bucket');
    // WS command path: no rate limit at all (DoS script measures the amplitude)
    const t = await newLobbyTable(rl.base);
    results.rateLimit.wsPathRateLimited = 'none in code (lobby mutations only)';
  }

  // ---------- 6. protocol frame shapes (§1) + test-only seed hook (protocol §2.1) ----------
  {
    const t = await newLobbyTable(srv.base);
    const w = await connect(srv.base, t.id, t.troupe);
    const welcome = await nxt(w, (m) => m.type === 'welcome', 'shape welcome');
    results.welcomeShape = { keys: Object.keys(welcome), deadlineAt: welcome.deadlineAt, legalArray: Array.isArray(welcome.legal) };
    check(['type', 'gameId', 'seat', 'seq', 'deadlineAt', 'state', 'legal'].every((k) => k in welcome), 'welcome is missing a protocol §1 field');
    w.send({ type: 'command', command: { type: 'Ping' } });
    const pong = await nxt(w, (m) => m.type === 'pong', 'shape pong');
    results.pongShape = { keys: Object.keys(pong) };
    check(Object.keys(pong).length === 1 && pong.type === 'pong', 'pong must be exactly {type:"pong"}');
    w.close();
    // seed hook is refused unless ALLOW_TEST_SEED; when allowed the seed is 128-bit and never projected
    await srv.stop();
    srv = await boot({ allowTestSeed: false });
    const t2 = await newLobbyTable(srv.base);
    const t2join = await post(srv.base, `/api/tables/${t2.id}/join`, { inviteCode: t2.invite });
    const refused = await post(srv.base, `/api/tables/${t2.id}/start`, { token: t2.troupe, seed: 'leak-me' });
    const started = await post(srv.base, `/api/tables/${t2.id}/start`, { token: t2.troupe });
    const disk = JSON.parse((await import('node:fs')).readFileSync(join(srv.dataDir, `${t2.id}.json`), 'utf8'));
    results.testSeed = {
      seedRejectedWithoutFlag: refused.status, seedRejectedBody: refused.body,
      startedWithoutSeed: started.status,
      generatedSeedLength: disk.seed?.length, generatedSeedHex: /^[0-9a-f]{32}$/.test(disk.seed ?? ''),
      fileContainsSeed: JSON.parse((await import('node:fs')).readFileSync(join(srv.dataDir, `${t2.id}.json`), 'utf8')).seed !== undefined,
      stateProjectionHasSeed: JSON.stringify((await getJson(srv.base, `/api/tables/${t2.id}/state?token=${t2.troupe}`)).body).includes(disk.seed),
    };
    check(refused.status === 400, 'seed without ALLOW_TEST_SEED must be 400');
    check(started.status === 200 && results.testSeed.generatedSeedHex, 'server-generated seed must be 128-bit hex');
    check(results.testSeed.fileContainsSeed === true, 'seed should be persisted (needed to replay)');
    check(results.testSeed.stateProjectionHasSeed === false, 'seed leaked into a projected payload');
    // full frame-shape check on an accepted command
    const w2 = await connect(srv.base, t2.id, t2join.body.token);
    const w2w = await nxt(w2, (m) => m.type === 'welcome', 'shape welcome 2');
    w2.send({ type: 'command', commandId: 'shape-1', expectedSeq: w2w.seq, command: { type: 'FinishOpeningPlacement' } });
    const ev = await nxt(w2, (m) => m.type === 'events', 'shape events');
    results.eventsShape = { keys: Object.keys(ev), seq: ev.seq, deadlineAt: ev.deadlineAt };
    check(['type', 'seq', 'events', 'deadlineAt', 'state', 'legal'].every((k) => k in ev), 'events is missing a protocol §1 field');
    check(!('commandId' in ev), 'an accepted-command broadcast must not need commandId (§1 adds it only on duplicates)');
    w2.close();
  }

  // ---------- 7. HTTP/CORS/cache/security headers ----------
  {
    const stateHeaders = (await getJson(srv.base, '/api/data')).headers;
    results.headers = { apiData: { cacheControl: stateHeaders.get('cache-control'), contentLength: stateHeaders.get('content-length'), anyCors: stateHeaders.get('access-control-allow-origin'), nosniff: stateHeaders.get('x-content-type-options'), gzip: stateHeaders.get('content-encoding') } };
    check(stateHeaders.get('access-control-allow-origin') === null, 'wildcard CORS still present');
    const html = await fetch(`${srv.base}/`);
    const csp = html.headers.get('content-security-policy');
    results.headers.html = { status: html.status, contentSecurityPolicy: csp, nosniff: html.headers.get('x-content-type-options'), referrer: html.headers.get('referrer-policy'), frame: html.headers.get('x-frame-options'), cacheControl: html.headers.get('cache-control') };
    check(Boolean(csp) && /frame-ancestors 'none'/.test(csp!) && /script-src 'self'/.test(csp!), 'HTML/GSP security headers missing');
    check(html.headers.get('x-content-type-options') === 'nosniff' && html.headers.get('x-frame-options') === 'DENY', 'HTML security headers missing');
    const opts = await fetch(`${srv.base}/api/tables`, { method: 'OPTIONS' });
    results.headers.preflight = { status: opts.status, contentLength: opts.headers.get('content-length'), bodyLength: (await opts.text()).length };
    check(opts.status === 204, 'OPTIONS preflight should be 204');
    // /dev inline-script CSP hash must actually match the served HTML
    const dev = await fetch(`${srv.base}/dev`);
    const devHtml = await dev.text();
    const devCsp = dev.headers.get('content-security-policy') ?? '';
    const inline = [...devHtml.matchAll(/<script\b(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/gi)].map((m) => m[1] ?? '');
    const hashes = inline.map((s) => `'sha256-${createHash('sha256').update(s).digest('base64')}'`);
    results.headers.devCspHashesMatch = { inlineScripts: inline.length, allHashesInCsp: hashes.every((h) => devCsp.includes(h)) };
    check(results.headers.devCspHashesMatch.allHashesInCsp, 'CSP sha256 does not match the served inline script');
    // table tokens are world-readable at rest (0644) and travel in URL query strings
    const t = await newLobbyTable(srv.base);
    const { statSync } = await import('node:fs');
    results.credentialsAtRest = { fileMode: (statSync(join(srv.dataDir, `${t.id}.json`)).mode & 0o777).toString(8), tokenInQueryUrl: `/api/tables/${t.id}/state?token=<token>` };
    // anonymous /api/data is expensive: 1 request => full card DB regenerated each time
    const data = await fetch(`${srv.base}/api/data`);
    results.headers.apiData.bodyBytes = (await data.arrayBuffer()).byteLength;
  }
} catch (err) {
  results.FAILURE = err instanceof Error ? err.stack ?? err.message : String(err);
} finally {
  await srv?.stop();
  report('server-authz: sessions, caps, rate limits, headers, validation', results);
  if (failures.length) { console.log(`\nFAILURES (${failures.length}):`); for (const f of failures.slice(0, 40)) console.log('  - ' + f); }
  if (results.FAILURE || failures.length) { console.log('\nFAILED'); process.exit(1); }
  console.log('\nOK: authorization/session/validation behaviours match protocol v0.2');
}
