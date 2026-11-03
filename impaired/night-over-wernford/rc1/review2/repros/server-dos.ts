/**
 * DoS / resource-amplification probes at HEAD 11d0d61:
 *  A. persisted command log has no per-command size cap: the engine tolerates unknown command keys,
 *     so any accepted command can carry ~900 KB of padding inside the 1 MB WS payload limit; every
 *     accepted command is appended verbatim to `commands` and the whole record is rewritten+fsynced.
 *  B. no rate limit / backpressure on the WS command path: duplicate-commandId replays each cost a
 *     full per-viewer `project()` + `legalFor()` (~28 KB frame) for a tiny request.
 *  C. slow-consumer: send() has no `bufferedAmount` guard, so a client that never reads accumulates
 *     unbounded server-side socket buffers while the 25 s heartbeat still sees it alive.
 *  D. `/api/data` is regenerated and sent uncompressed for every unauthenticated request (331 KB,
 *     no ETag/gzip) — egress/CPU amplification from a ~100-byte request.
 *  E. permessage-deflate welcome: compressed size vs raw JSON (protocol §6 claim).
 * Uses a child server so measured latencies/RSS are not polluted by the probe process.
 * Run: npx tsx review2/repros/server-dos.ts
 */
import { readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { walk } from '@rc1/testkit';
import { bootChild, clientFrame, connect, getJson, newLobbyTable, newTable, rawUpgrade, report, sleep, textFrame, type ChildServer } from './server-util.ts';

const PORT = 3405;
const DIR = `/tmp/now-srv-dos-${process.pid}`;
const results: Record<string, unknown> = {};
const failures: string[] = [];
const check = (c: boolean, m: string) => { if (!c) failures.push(m); };
const readDisk = (id: string) => JSON.parse(readFileSync(join(DIR, `${id}.json`), 'utf8'));
const sleepMs = sleep;
let srv: ChildServer | undefined;

async function pings(c: Awaited<ReturnType<typeof connect>>, n: number): Promise<number[]> {
  const out: number[] = [];
  for (let i = 0; i < n; i++) { const t = performance.now(); c.send({ type: 'command', command: { type: 'Ping' } }); await c.next((m: any) => m.type === 'pong', 30_000); out.push(performance.now() - t); }
  return out;
}
function pctl(xs: number[], p: number): number { const a = [...xs].sort((x, y) => x - y); return a[Math.min(a.length - 1, Math.floor((p / 100) * a.length))]!; }
const rssKb = (pid?: number): number => { try { const t = readFileSync(`/proc/${pid}/status`, 'utf8'); const m = /VmRSS:\s+(\d+) kB/.exec(t); return m ? Number(m[1]) : NaN; } catch { return NaN; } };

try {
  srv = await bootChild(PORT, DIR);
  const SEED = 'dos-seed';

  // ---------- A. padded accepted command inflates the persisted command log ----------
  {
    const t = await newTable(srv.base, { seed: SEED });
    const tro = await connect(srv.base, t.id, t.troupe); const wd = await connect(srv.base, t.id, t.world);
    await tro.next((m: any) => m.type === 'welcome'); await wd.next((m: any) => m.type === 'welcome');
    const w = walk({ seed: SEED, botSeed: 1, maxCommands: 30 });
    const fileOf = (id: string) => join(DIR, `${id}.json`);
    const sizes: number[] = [statSync(fileOf(t.id)).size];
    const rtts: number[] = [];
    let padded = 0; let acceptedId = '';
    let lastCommand: any = null; let lastSeq = 0;
    for (const [i, step] of w.steps.slice(0, 12).entries()) {
      const size = i === 0 ? 900_000 : 100_000; // first command carries the near-max WS payload
      const command = JSON.parse(JSON.stringify(step.command));
      command.pad = 'p'.repeat(size);
      if (JSON.stringify(command).length > 950_000) break;
      const cur = readDisk(t.id);
      const socket = step.actor === 'troupe' ? tro : wd;
      const t0 = performance.now();
      socket.send({ type: 'command', commandId: `pad-${i}`, expectedSeq: cur.state.log.seq, command });
      // each accepted command broadcasts one frame to *both* seat sockets: consume both to stay in sync
      const [mt, mw] = await Promise.all([
        tro.next((x: any) => x.type === 'events' || x.type === 'error', 30_000),
        wd.next((x: any) => x.type === 'events' || x.type === 'error', 30_000),
      ]);
      rtts.push(performance.now() - t0);
      const m = socket === tro ? mt : mw;
      if (m.type !== 'events') { results.padError = m.code + ': ' + m.message; break; }
      padded += 1; acceptedId = `pad-${i}`; lastCommand = command; lastSeq = cur.state.log.seq;
      sizes.push(statSync(fileOf(t.id)).size);
    }
    const rec = readDisk(t.id);
    results.commandLogAmplification = {
      paddedCommandsAccepted: padded,
      commandLogEntries: rec.commands.length,
      fileSizeStartBytes: sizes[0], fileSizeAfterBytes: sizes[sizes.length - 1],
      growthBytes: sizes[sizes.length - 1]! - sizes[0]!,
      persistedCommandBytes: rec.commands.map((c: any) => JSON.stringify(c.command).length),
      roundTripMs: rtts.map((x) => Math.round(x)),
      maxWsPayloadBytes: 1_000_000,
      note: 'each accepted command is stored verbatim in the immutable command log and the whole record is rewritten on every save',
    };
    check(padded > 0 && sizes[sizes.length - 1]! > sizes[0]! + 500_000, 'padded command did not inflate the record');

    // ---------- B. duplicate-commandId replay flood: CPU/latency amplification, no WS rate limit ----------
    const lastRec = readDisk(t.id);
    const dup = { type: 'command', commandId: acceptedId, expectedSeq: lastSeq, command: lastCommand };
    const world = wd;
    tro.all.length = 0;
    const baseline = await pings(world, 10);
    const floodN = 800;
    let floodBytes = 0;
    const floodStart = performance.now();
    for (let i = 0; i < floodN; i++) tro.send(dup);
    // measure pings on the *other* seat while the flood is processed
    const during = await pings(world, 10);
    const floodWallMs = performance.now() - floodStart;
    // drain the duplicate replies and count them
    let received = 0;
    const until = Date.now() + 30_000;
    while (received < floodN && Date.now() < until) {
      try { const m = await tro.next((x: any) => x.type === 'events' || x.type === 'error', 5_000); received += 1; floodBytes += JSON.stringify(m).length; } catch { break; }
    }
    results.duplicateFlood = {
      baselinePingP50Ms: +pctl(baseline, 50).toFixed(2), baselinePingP95Ms: +pctl(baseline, 95).toFixed(2),
      duringFloodP50Ms: +pctl(during, 50).toFixed(2), duringFloodP95Ms: +pctl(during, 95).toFixed(2),
      floodMessages: floodN, repliesDrained: received, replyBytes: floodBytes, floodWallMs: Math.round(floodWallMs),
      replyBytesPerMessage: Math.round(floodBytes / Math.max(1, received)),
      note: 'one tiny frame per reply; no WS rate limit; each reply carries project(state)+legalFor (~28 KB)',
    };
    check(received > 0, 'no duplicate replies received');
    tro.close(); world.close();
  }

  // ---------- C. slow consumer: no bufferedAmount guard ----------
  try {
    const t = await newLobbyTable(srv.base);
    const joined = await (await import('./server-util.ts')).post(srv.base, `/api/tables/${t.id}/join`, { inviteCode: t.invite });
    check(joined.status === 200, 'slow-consumer join failed');
    const started = await (await import('./server-util.ts')).post(srv.base, `/api/tables/${t.id}/start`, { token: t.troupe, seed: 'slow-seed' });
    check(started.status === 200, 'could not start slow-consumer table');
    const wd = await connect(srv.base, t.id, joined.body.token);
    await wd.next((m: any) => m.type === 'welcome');
    // world sends FinishOpeningPlacement so there is an accepted commandId to replay
    wd.send({ type: 'command', commandId: 'slow-0', expectedSeq: started.body.snapshot.log.seq, command: { type: 'FinishOpeningPlacement' } });
    await wd.next((m: any) => m.type === 'events');
    const rec = readDisk(t.id);
    const last = rec.commands[rec.commands.length - 1];
    // raw seat socket that completes the handshake and then never reads application data
    const raw = await rawUpgrade(PORT, `/api/tables/${t.id}/socket?token=${joined.body.token}`);
    raw.sock.pause(); // stop reading at TCP level: the server cannot flush its send buffers to us
    await sleepMs(200);
    const beforeKb = rssKb(srv.proc.pid);
    const dup = { type: 'command', commandId: 'slow-0', expectedSeq: rec.state.log.seq, command: last.command };
    const N = 1200;
    for (let i = 0; i < N; i++) raw.sock.write(textFrame(dup));
    await sleepMs(2500); // server keeps replying; this client never reads
    const afterKb = rssKb(srv.proc.pid);
    // now start reading: every queued reply must arrive (server had to buffer it meanwhile)
    let bytes = raw.rest.length; let quiet = 0;
    raw.sock.on('data', (d) => { bytes += d.length; quiet = 0; });
    raw.sock.resume();
    const readUntil = Date.now() + 20_000;
    while (Date.now() < readUntil) { const prev = bytes; await sleepMs(500); if (bytes === prev) { quiet += 1; if (quiet >= 4) break; } }
    const afterDrainKb = rssKb(srv.proc.pid);
    results.slowConsumer = {
      duplicateFramesSent: N, bytesReceivedAfterWeStartReading: bytes,
      approxReplyBytesEach: Math.round(bytes / N),
      serverRssBeforeKb: beforeKb, serverRssAfterKb: afterKb, rssGrowthKb: afterKb - beforeKb, serverRssAfterDrainKb: afterDrainKb,
      note: 'send() checks readyState only — a non-reading client is still answered; buffers grow until the 25 s heartbeat reaps a socket that misses a pong',
    };
    check(bytes > N * 2_000, `server did not queue the replies for the non-reading client (got ${bytes} bytes)`);
    raw.sock.destroy(); wd.close();
  } catch (e) { results.slowConsumerError = e instanceof Error ? e.stack ?? e.message : String(e); }

  // ---------- D. /api/data amplification ----------
  {
    const t0 = performance.now();
    let bytes = 0;
    for (let i = 0; i < 50; i++) { const r = await fetch(`${srv.base}/api/data`); bytes += (await r.arrayBuffer()).byteLength; }
    const ms = performance.now() - t0;
    const r = await fetch(`${srv.base}/api/data`);
    results.apiData = {
      requests: 50, totalBytes: bytes, perRequestBytes: Math.round(bytes / 50), wallMs: Math.round(ms), perRequestMs: +(ms / 50).toFixed(2),
      contentEncoding: r.headers.get('content-encoding'), etag: r.headers.get('etag'), cacheControl: r.headers.get('cache-control'),
      note: 'unauthenticated, regenerated (JSON.stringify of the card DB) on every request, uncompressed, no ETag; DEC-GAME-08 rate limits only cover create/join/spectate/reclaim',
    };
  }

  // ---------- E. permessage-deflate welcome ----------
  {
    const t = await newLobbyTable(srv.base);
    await (await import('./server-util.ts')).post(srv.base, `/api/tables/${t.id}/join`, { inviteCode: t.invite });
    await (await import('./server-util.ts')).post(srv.base, `/api/tables/${t.id}/start`, { token: t.troupe, seed: 'deflate-seed' });
    const key = 'dGhlIHNhbXBsZSBub25jZQ==';
    const ext = 'permessage-deflate; client_max_window_bits';
    const req = `GET /api/tables/${t.id}/socket?token=${t.troupe} HTTP/1.1\r\nHost: 127.0.0.1:${PORT}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: ${key}\r\nSec-WebSocket-Version: 13\r\nSec-WebSocket-Extensions: ${ext}\r\n\r\n`;
    const { connect: netConnect } = await import('node:net');
    const bytes = await new Promise<{ negotiated: string; wakeBytes: number; appBytes: number }>((resolve) => {
      const sock = netConnect({ port: PORT, host: '127.0.0.1' }); let buf = Buffer.alloc(0); let headerDone = false; let welcomeBytes = 0; let negotiated = '';
      sock.on('connect', () => sock.write(req));
      sock.on('data', (d) => {
        buf = Buffer.concat([buf, d]);
        if (!headerDone) {
          const i = buf.indexOf('\r\n\r\n'); if (i < 0) return;
          headerDone = true; negotiated = buf.subarray(0, i).toString('latin1').split('\r\n').find((l) => /sec-websocket-extensions/i.test(l)) ?? 'none';
          welcomeBytes += buf.subarray(i + 4).length; buf = Buffer.alloc(0);
          setTimeout(() => { sock.destroy(); resolve({ negotiated, wakeBytes: welcomeBytes, appBytes: 0 }); }, 600);
        } else welcomeBytes += d.length;
      });
      sock.on('error', () => resolve({ negotiated, wakeBytes: welcomeBytes, appBytes: 0 }));
    });
    // reference: raw JSON of the uncompressed welcome from a normal ws client
    const wsc = await connect(srv.base, t.id, t.troupe);
    const welcome = await wsc.next((m: any) => m.type === 'welcome');
    wsc.close();
    results.deflate = { negotiated: bytes.negotiated, compressedWelcomeBytes: bytes.wakeBytes, rawWelcomeJsonBytes: JSON.stringify(welcome).length, ratio: +(JSON.stringify(welcome).length / bytes.wakeBytes).toFixed(2) };
  }

  results.servedTables = (await getJson(srv.base, '/health')).body;
} catch (err) {
  results.FAILURE = err instanceof Error ? err.stack ?? err.message : String(err);
  results.serverStderrTail = srv?.stderr().split('\n').slice(-12).join('\n');
} finally {
  await srv?.kill('SIGTERM');
  report('server-dos: command-log amplification, WS flood/backpressure, data egress', results);
  if (failures.length) { console.log(`\nFAILURES (${failures.length}):`); for (const f of failures.slice(0, 20)) console.log('  - ' + f); }
  if (results.FAILURE || failures.length) { console.log('\nFAILED'); process.exit(1); }
  console.log('\nDONE (findings above are behavioural evidence, not gate failures)');
}
