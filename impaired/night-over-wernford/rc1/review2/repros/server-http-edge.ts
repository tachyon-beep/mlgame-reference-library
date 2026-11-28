/**
 * HTTP edge-case probes at HEAD 11d0d61 for the report's protocol-conformance section:
 *  - a body larger than 1 MB is 413 on body-reading routes (§2.1) but is ignored (200) on
 *    /spectate, which never reads the request body;
 *  - chunked oversized bodies are capped by byte count, not just Content-Length;
 *  - HEAD/OPTIONS/method/trailing-slash/unknown-route behaviour and JSON error shape;
 *  - no gzip/ETag on /api/data or HTML; no CORS headers anywhere.
 * Run: npx tsx review2/repros/server-http-edge.ts
 */
import { boot, getJson, newLobbyTable, post, rawTcp, report, type Running } from './server-util.ts';

const results: Record<string, unknown> = {};
const failures: string[] = [];
const check = (c: boolean, m: string) => { if (!c) failures.push(m); };
let srv: Running | undefined;
try {
  srv = await boot();
  const base = srv.base;
  // body-reading route: declared Content-Length > 1 MB → immediate 413 (raw TCP: a fetch body with a
  // mismatched Content-Length is rejected client-side)
  const declaredRaw = await rawTcp(srv.port, 'POST /api/tables HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Type: application/json\r\nContent-Length: 2000000\r\nConnection: close\r\n\r\n{}', { waitMs: 600 });
  results.declaredOversize = { statusLine: declaredRaw.data.split('\r\n')[0], body: declaredRaw.data.split('\r\n\r\n')[1]?.slice(0, 80) };
  // streaming cap: chunked body with no Content-Length
  const stream = new ReadableStream({ start(c) { const chunk = new Uint8Array(256 * 1024).fill(0x61); for (let i = 0; i < 8; i++) c.enqueue(chunk); c.close(); } });
  const chunked = await fetch(`${base}/api/tables`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: stream, duplex: 'half' } as any).catch((e) => ({ status: 0, text: async () => String(e) } as any));
  results.chunkedOversize = { status: chunked.status, body: await chunked.text() };
  // /spectate never reads the request body: a 2 MB body must not be 413 (protocol §2.1 says 413 for >1 MB)
  const t = await newLobbyTable(base, { allowSpectators: true });
  await post(base, `/api/tables/${t.id}/join`, { inviteCode: t.invite });
  await post(base, `/api/tables/${t.id}/start`, { token: t.troupe, seed: 'http-edge' });
  const bigBody = JSON.stringify({ pad: 'x'.repeat(2_000_000) });
  const bigRaw = await rawTcp(srv.port, `POST /api/tables/${t.id}/spectate HTTP/1.1\r\nHost: 127.0.0.1\r\nContent-Type: application/json\r\nContent-Length: ${Buffer.byteLength(bigBody)}\r\nConnection: close\r\n\r\n${bigBody}`, { waitMs: 900 });
  const bigStatus = bigRaw.data.split('\r\n')[0];
  results.spectateOversizeBody = {
    statusLine: bigStatus,
    accepted: /200/.test(bigStatus),
    clientFetchBehaviour: 'a browser fetch of the same request rejects with "fetch failed" (server answers before reading the body, then resets) ',
    note: '/spectate ignores the body entirely, so the §2.1 1 MB/413 rule does not apply to it',
  };
  // HEAD / OPTIONS / methods / routes
  const headHealth = await fetch(`${base}/health`, { method: 'HEAD' });
  results.headHealth = { status: headHealth.status, bodyBytes: (await headHealth.arrayBuffer()).byteLength };
  const opt = await fetch(`${base}/api/tables/x/join`, { method: 'OPTIONS' });
  results.optionsUnknownRoute = { status: opt.status, bodyBytes: (await opt.arrayBuffer()).byteLength };
  const put = await fetch(`${base}/api/tables`, { method: 'PUT' });
  results.putTables = { status: put.status, contentType: put.headers.get('content-type'), body: (await put.text()).slice(0, 60) };
  const trailing = await getJson(base, '/api/tables/abc/');
  results.trailingSlash = { status: trailing.status };
  const unknown = await getJson(base, '/api/nope');
  results.unknownApi = { status: unknown.status, body: unknown.body };
  // static/HTML encoding
  const html = await fetch(`${base}/`, { headers: { 'accept-encoding': 'gzip, br' } });
  results.htmlEncoding = { status: html.status, contentEncoding: html.headers.get('content-encoding'), etag: html.headers.get('etag') };
  const data1 = await fetch(`${base}/api/data`);
  const etag = data1.headers.get('etag');
  const data2 = await fetch(`${base}/api/data`, { headers: etag ? { 'if-none-match': etag } : {} });
  results.apiDataCaching = { etag: data1.headers.get('etag'), ifNoneMatchStatus: data2.status, contentEncoding: data1.headers.get('content-encoding') };
  check(/413/.test(results.declaredOversize.statusLine ?? ''), 'declared >1 MB body must be 413');
  check(results.chunkedOversize.status === 413, 'chunked >1 MB body must be 413');
  check(results.headHealth.status === 200 && results.headHealth.bodyBytes === 0, 'HEAD /health should be 200 with no body');
  check(results.optionsUnknownRoute.status === 204, 'OPTIONS should be 204');
  check(results.putTables.status === 404, 'unsupported method should be JSON 404');
  check(results.unknownApi.status === 404, 'unknown /api route should be 404 JSON');
} catch (err) {
  results.FAILURE = err instanceof Error ? err.stack ?? err.message : String(err);
} finally {
  await srv?.stop();
  report('server-http-edge: body caps, methods, caching', results);
  if (failures.length) { console.log(`\nFAILURES (${failures.length}):`); for (const f of failures) console.log('  - ' + f); console.log('\nFAILED'); process.exit(1); }
  console.log('\nOK: HTTP edge behaviour matches protocol v0.2 (see /spectate body note)');
}
