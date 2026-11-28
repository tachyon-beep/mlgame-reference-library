/**
 * Re-verification of prior P0 crash findings at HEAD 11d0d61 (SRV-P0-1, SRV-P0-2), plus
 * additional HTTP/WS error-path probes: malformed request targets/Hosts, aborted bodies,
 * oversized headers, garbage bytes, oversized/invalid WS frames, invalid JSON/UTF-8.
 * The server runs as a real child process; "process survived" = /health still 200 afterwards
 * and the child has not exited.
 *
 * Run: npx tsx review2/repros/server-crash.ts
 */
import { bootChild, rawTcp, rawUpgrade, clientFrame, textFrame, newTable, post, healthAlive, sleep, report, type ChildServer } from './server-util.ts';

const PORT = 3401;
const results: Record<string, unknown> = {};
const srv: ChildServer = await bootChild(PORT);

async function alivePhase(label: string): Promise<void> {
  const h = await healthAlive(srv.base);
  results[`alive_after_${label}`] = h.alive ? 'process alive' : `PROCESS DEAD/FROZEN: ${h.error}`;
  if (!h.alive) throw new Error(`server died after ${label}`);
}

try {
  // ---- 1. prior SRV-P0-1: Host header must not be used to parse the request target
  const hostBad = await rawTcp(PORT, 'GET /api/tables/x HTTP/1.1\r\nHost: [\r\nConnection: close\r\n\r\n');
  results.host_bracket = { statusLine: hostBad.data.split('\r\n')[0], body: hostBad.data.split('\r\n\r\n')[1]?.slice(0, 80) };
  await alivePhase('host_bracket');

  const badTarget = await rawTcp(PORT, 'GET http://[bad HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n');
  results.absolute_bad_target = { statusLine: badTarget.data.split('\r\n')[0] };
  await alivePhase('absolute_bad_target');

  // ---- 2. prior SRV-P0-1: malformed Host on the WS upgrade path
  const upHostBad = await rawUpgrade(PORT, '/api/tables/x/socket', { host: '[' });
  results.ws_upgrade_bad_host = { statusOrError: upHostBad.status || upHostBad.error };
  await alivePhase('ws_upgrade_bad_host');

  const upNoRoute = await rawUpgrade(PORT, '/not-a-socket');
  results.ws_upgrade_unknown_path = { statusOrError: upNoRoute.status || upNoRoute.error };
  await alivePhase('ws_upgrade_unknown_path');

  // ---- 3. HTTP parser error paths
  const garbage = await rawTcp(PORT, Buffer.from('\x16\x03\x01\x00\xff\x00\x00\x00\x00garbage-not-http'));
  results.tls_garbage_status = garbage.data.split('\r\n')[0] || '(no response)';
  await alivePhase('tls_garbage');

  const headerBomb = await rawTcp(PORT, `GET / HTTP/1.1\r\nHost: 127.0.0.1\r\nX-${'a'.repeat(20_000)}: 1\r\n\r\n`);
  results.header_20k_status = headerBomb.data.split('\r\n')[0] || '(no response)';
  await alivePhase('header_20k');

  // aborted request body (headers promise 100 bytes, 10 sent, socket destroyed)
  {
    const sock = (await import('node:net')).connect({ port: PORT, host: '127.0.0.1' });
    sock.on('error', () => {});
    sock.write('POST /api/tables HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Type: application/json\r\nContent-Length: 100\r\n\r\n{"a":');
    await sleep(120);
    sock.destroy();
    await sleep(120);
    results.aborted_http_body = 'sent partial body then destroyed socket';
    await alivePhase('aborted_http_body');
  }

  // ---- 4. valid WS seat socket, then malformed WebSocket frames (prior SRV-P0-2)
  const t = await newTable(srv.base, { seed: 'crash-seed' });
  const up = await rawUpgrade(PORT, `/api/tables/${t.id}/socket?token=${t.troupe}`);
  results.valid_upgrade_status = up.status;
  const sock = up.sock;
  const received: Buffer[] = [up.rest];
  let wsClosed = false;
  sock.on('data', (d) => received.push(d));
  sock.on('close', () => { wsClosed = true; });
  sock.on('error', () => {});
  await sleep(150); // welcome

  // 4a. 2 MB frame > maxPayload (1 MB): prior P0-2 repro
  sock.write(clientFrame(0x1, Buffer.alloc(2_000_000, 0x61)));
  await sleep(500);
  results.oversize_frame = { socketClosed: wsClosed, serverAlive: (await healthAlive(srv.base)).alive };
  if (!results.oversize_frame.serverAlive) throw new Error('server died on oversize frame');
  sock.destroy();
  await sleep(100);

  // 4b. RSV1 set on a masked text frame (protocol error): prior P0-2 repro
  {
    const up2 = await rawUpgrade(PORT, `/api/tables/${t.id}/socket?token=${t.troupe}`);
    let closed2 = false; up2.sock.on('close', () => { closed2 = true; }); up2.sock.on('error', () => {});
    await sleep(150);
    up2.sock.write(textFrame({ type: 'command', command: { type: 'Ping' } }, { rsv1: true }));
    await sleep(400);
    results.rsv1_frame = { socketClosed: closed2, serverAlive: (await healthAlive(srv.base)).alive };
    up2.sock.destroy();
    await alivePhase('rsv1_frame');
  }

  // 4c. invalid JSON frame: BAD_REQUEST then still serving commands (Ping -> pong)
  {
    const up3 = await rawUpgrade(PORT, `/api/tables/${t.id}/socket?token=${t.troupe}`);
    const chunks: Buffer[] = [up3.rest];
    up3.sock.on('data', (d) => chunks.push(d)); up3.sock.on('error', () => {});
    await sleep(150);
    up3.sock.write(clientFrame(0x1, Buffer.from('{not json')));
    await sleep(150);
    up3.sock.write(textFrame({ type: 'command', command: { type: 'Ping' } }));
    await sleep(200);
    const all = Buffer.concat(chunks).toString('latin1');
    results.invalid_json_then_ping = { gotBadRequest: all.includes('invalid json'), gotPong: all.includes('"pong"') };
    up3.sock.destroy();
    await alivePhase('invalid_json');
  }

  // 4d. invalid UTF-8 text frame (close 1007 expected)
  {
    const up4 = await rawUpgrade(PORT, `/api/tables/${t.id}/socket?token=${t.troupe}`);
    let closed4 = false; up4.sock.on('close', () => { closed4 = true; }); up4.sock.on('error', () => {});
    await sleep(150);
    up4.sock.write(clientFrame(0x1, Buffer.from([0xff, 0xfe, 0xfd])));
    await sleep(300);
    results.invalid_utf8 = { socketClosed: closed4, serverAlive: (await healthAlive(srv.base)).alive };
    up4.sock.destroy();
    await alivePhase('invalid_utf8');
  }

  // ---- 5. HTTP request targets that are odd but valid
  for (const target of ['//evil.example/api/data', '/%2e%2e/%2e%2e/etc/passwd', '/assets/..%2f..%2fpackage.json', '*'.repeat(100)]) {
    const r = await rawTcp(PORT, `GET ${target} HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n`);
    results[`target_${target.slice(0, 24)}`] = r.data.split('\r\n')[0] || '(no response)';
  }
  await alivePhase('odd_targets');

  results.final_health = (await healthAlive(srv.base)).body;
  results.child_exit_code = 'still running';
} catch (err) {
  results.FAILURE = err instanceof Error ? err.stack ?? err.message : String(err);
  results.serverStderrTail = srv.stderr().split('\n').slice(-12).join('\n');
} finally {
  await srv.kill('SIGTERM');
  results.child_exit_after_sigterm = await Promise.race([srv.exit, sleep(5000).then(() => 'timeout')]);
  report('server-crash repro (HEAD 11d0d61)', results);
  if (results.FAILURE) { console.log('\nFAILED'); process.exit(1); }
  console.log('\nOK: every malformed input was survived');
}
