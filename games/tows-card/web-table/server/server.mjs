// SPDX-License-Identifier: MIT
// HTTP + WebSocket server for the shared table. One authoritative state per room,
// redacted per seat. Every action is appended to a JSONL playtest log.
import http from "node:http";
import { readFileSync, existsSync, mkdirSync, writeFileSync, appendFileSync, readdirSync, statSync, renameSync, createReadStream } from "node:fs";
import { join, dirname, extname, normalize } from "node:path";
import { fileURLToPath } from "node:url";
import { randomBytes, timingSafeEqual } from "node:crypto";
import { WebSocketServer } from "ws";
import { newState, apply, viewFor, SEATS, RuleError } from "./game.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const PUBLIC = join(HERE, "..", "public");
const DATA_DIR = process.env.DATA_DIR || join(HERE, "..", "data");
const PORT = +process.env.PORT || 8047;
const ADMIN_KEY = process.env.ADMIN_KEY || "";
const DATA = JSON.parse(readFileSync(join(PUBLIC, "data", "cards.json"), "utf8"));
mkdirSync(join(DATA_DIR, "rooms"), { recursive: true });
mkdirSync(join(DATA_DIR, "logs"), { recursive: true });

const rooms = new Map(); // id -> { state, clients:Set, undo:[], feed:[], seq }
const validRoom = (id) => /^[a-z0-9-]{4,40}$/.test(id || "");
const roomFile = (id) => join(DATA_DIR, "rooms", `${id}.json`);
const logFile = (gameId) => join(DATA_DIR, "logs", `${gameId}.jsonl`);

function loadRoom(id) {
  if (rooms.has(id)) return rooms.get(id);
  let saved = null;
  if (existsSync(roomFile(id))) { try { saved = JSON.parse(readFileSync(roomFile(id), "utf8")); } catch { saved = null; } }
  const room = { state: saved?.state || newState(id), feed: saved?.feed || [], seq: saved?.seq || 0, undo: [], clients: new Set() };
  for (const k of SEATS) if (room.state.seats[k]) room.state.seats[k].connected = false;
  rooms.set(id, room);
  return room;
}
function saveRoom(room) {
  const f = roomFile(room.state.roomId);
  writeFileSync(f + ".tmp", JSON.stringify({ state: room.state, feed: room.feed.slice(-300), seq: room.seq }));
  renameSync(f + ".tmp", f);
}
function log(room, rec) {
  const gameId = room.state.gameId || `lobby-${room.state.roomId}`;
  appendFileSync(logFile(gameId), JSON.stringify(rec) + "\n");
}

function broadcast(room) {
  for (const c of room.clients) send(c, { type: "state", state: viewFor(room.state, c.seat, DATA), feed: feedFor(room, c.seat), you: { seat: c.seat, name: c.name } });
}
function feedFor(room, seat) {
  return room.feed.slice(-200).map((e) => ({ seq: e.seq, t: e.t, cycle: e.cycle, phase: e.phase, seat: e.seat, player: e.player, action: e.action, text: textFor(e, seat) }));
}
function textFor(e, seat) {
  if (e.hideFrom) return e.hideFrom.includes(seat) || !SEATS.includes(seat) ? e.pub || e.summary : e.summary;
  if (e.seat === seat) return e.summary;
  return e.pub || e.summary;
}
function send(ws, msg) { if (ws.readyState === 1) ws.send(JSON.stringify(msg)); }

function act(room, client, action) {
  const s = room.state;
  if (s.meta.ended && !["note", "survey", "reopen", "setup"].includes(action.type)) throw new Error("The game has ended. Reopen it or set up a new one.");
  if (action.type === "undo") return undo(room, client);
  const before = JSON.stringify(s);
  let res;
  try { res = apply(s, DATA, client.seat, action); } catch (e) {
    // Nothing half-done survives a refused action.
    const seats = room.state.seats;
    room.state = JSON.parse(before); room.state.seats = seats;
    throw e;
  }
  s.version++;
  room.seq++;
  const rec = {
    seq: room.seq, t: new Date().toISOString(), room: s.roomId, game: s.gameId, cycle: s.meta.cycle, phase: s.meta.phase,
    seat: client.seat, player: client.name, action: action.type, payload: action, summary: res.summary, pub: res.pub || null, hideFrom: res.hideFrom || null, extra: res.extra || null,
  };
  if (action.type !== "note" && action.type !== "survey") { room.undo.push({ before, seat: client.seat, seq: room.seq }); if (room.undo.length > 40) room.undo.shift(); }
  room.feed.push(rec);
  log(room, rec);
  if (res.snapshot || room.seq % 25 === 0) log(room, { seq: room.seq, t: rec.t, room: s.roomId, game: s.gameId, type: "snapshot", state: { ...s, seats: undefined } });
  saveRoom(room);
  broadcast(room);
}
function undo(room, client) {
  const last = room.undo[room.undo.length - 1];
  if (!last) throw new Error("Nothing to undo.");
  if (last.seat !== client.seat) throw new Error("The last change was the other player's. Ask them to undo it.");
  room.undo.pop();
  const seats = room.state.seats;
  room.state = JSON.parse(last.before);
  room.state.seats = seats;
  room.state.version = (room.state.version || 0) + 1;
  room.seq++;
  const undone = room.feed.find((e) => e.seq === last.seq);
  const rec = { seq: room.seq, t: new Date().toISOString(), room: room.state.roomId, game: room.state.gameId, cycle: room.state.meta.cycle, phase: room.state.meta.phase, seat: client.seat, player: client.name, action: "undo", payload: { undoneSeq: last.seq }, summary: `undid: ${undone?.summary || "#" + last.seq}`, pub: `undid: ${undone?.pub || undone?.summary || "#" + last.seq}`, hideFrom: undone?.hideFrom || null };
  room.feed.push(rec);
  log(room, rec);
  saveRoom(room);
  broadcast(room);
}

// ---------- HTTP ----------
const TYPES = { ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".mjs": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".json": "application/json", ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".ico": "image/x-icon" };
const keyOk = (k) => ADMIN_KEY && k && k.length === ADMIN_KEY.length && timingSafeEqual(Buffer.from(k), Buffer.from(ADMIN_KEY));

const server = http.createServer((req, res) => {
  try { handle(req, res); } catch (e) {
    console.error(e);
    if (!res.headersSent) res.writeHead(400);
    res.end("bad request");
  }
});
function handle(req, res) {
  const url = new URL(req.url, "http://x");
  const p = url.pathname;
  if (p === "/healthz") return res.end("ok");
  if (p === "/api/new-room") {
    const id = randomBytes(4).toString("hex").replace(/(.{4})(.{4})/, "$1-$2");
    res.writeHead(200, { "content-type": "application/json" });
    return res.end(JSON.stringify({ room: id }));
  }
  // Full log for one game: open to its players once the game has ended, or with the admin key.
  let m;
  if ((m = p.match(/^\/api\/log\/([a-z0-9-]+)$/))) {
    const room = validRoom(m[1]) ? loadRoom(m[1]) : null;
    const tokenOk = room && SEATS.some((k) => room.state.seats[k]?.token && room.state.seats[k].token === url.searchParams.get("token"));
    const gameId = url.searchParams.get("game") || room?.state.gameId;
    const allowed = keyOk(url.searchParams.get("key")) || (tokenOk && room.state.meta.ended && gameId === room.state.gameId);
    if (!allowed) { res.writeHead(403); return res.end("The full log opens to the players once the game has ended (End game), or with the admin key."); }
    if (!/^[a-z0-9-]+$/.test(gameId || "") || !existsSync(logFile(gameId))) { res.writeHead(404); return res.end("no log"); }
    res.writeHead(200, { "content-type": "application/x-ndjson", "content-disposition": `attachment; filename="tows-${gameId}.jsonl"` });
    return createReadStream(logFile(gameId)).pipe(res);
  }
  if (p === "/admin") {
    if (!keyOk(url.searchParams.get("key"))) { res.writeHead(403); return res.end("Set ADMIN_KEY on the server and open /admin?key=..."); }
    const files = readdirSync(join(DATA_DIR, "logs")).filter((f) => f.endsWith(".jsonl")).map((f) => ({ f, st: statSync(join(DATA_DIR, "logs", f)) })).sort((a, b) => b.st.mtimeMs - a.st.mtimeMs);
    const k = encodeURIComponent(url.searchParams.get("key"));
    const rowsHtml = files.map(({ f, st }) => {
      const g = f.replace(/\.jsonl$/, "");
      let room = ""; try { room = JSON.parse(readFileSync(join(DATA_DIR, "logs", f), "utf8").split("\n")[0]).room || ""; } catch {}
      return `<tr><td>${g}</td><td>${room}</td><td>${st.mtime.toISOString().slice(0, 16)}</td><td>${(st.size / 1024).toFixed(1)} KB</td><td><a href="/api/log/${room || "x"}?game=${g}&key=${k}">download</a></td></tr>`;
    }).join("");
    res.writeHead(200, { "content-type": "text/html; charset=utf-8" });
    return res.end(`<!doctype html><meta charset=utf-8><title>TOWS logs</title><style>body{font:14px system-ui;margin:2rem}td,th{padding:4px 10px;text-align:left}</style><h1>Playtest logs</h1><p><a href="/api/all-logs?key=${k}">Download every log as one JSONL file</a></p><table><tr><th>game</th><th>room</th><th>last write (UTC)</th><th>size</th><th></th></tr>${rowsHtml}</table>`);
  }
  if (p === "/api/all-logs") {
    if (!keyOk(url.searchParams.get("key"))) { res.writeHead(403); return res.end("forbidden"); }
    res.writeHead(200, { "content-type": "application/x-ndjson", "content-disposition": `attachment; filename="tows-all-logs-${new Date().toISOString().slice(0, 10)}.jsonl"` });
    for (const f of readdirSync(join(DATA_DIR, "logs")).filter((f) => f.endsWith(".jsonl")).sort()) res.write(readFileSync(join(DATA_DIR, "logs", f)));
    return res.end();
  }
  // Static files.
  let decoded;
  try { decoded = decodeURIComponent(p); } catch { res.writeHead(400); return res.end("bad path"); }
  let file = normalize(join(PUBLIC, p === "/" ? "index.html" : decoded));
  if (!file.startsWith(PUBLIC) || !existsSync(file) || statSync(file).isDirectory()) file = join(PUBLIC, "index.html");
  res.writeHead(200, { "content-type": TYPES[extname(file)] || "application/octet-stream", "cache-control": "no-cache" });
  createReadStream(file).pipe(res);
}

// ---------- WebSocket ----------
const wss = new WebSocketServer({ server, path: "/ws", maxPayload: 64 * 1024 });
wss.on("connection", (ws) => {
  ws.seat = null; ws.room = null; ws.name = "?";
  ws.isAlive = true;
  ws.on("pong", () => { ws.isAlive = true; });
  ws.on("error", (e) => { console.warn("socket error:", e.message); ws.terminate(); });
  ws.on("message", (buf) => {
    let msg;
    try { msg = JSON.parse(buf); } catch { return; }
    try {
      if (msg.type === "join") return join_(ws, msg);
      if (!ws.room) throw new Error("Join a room first.");
      act(ws.room, ws, msg.action || {});
    } catch (e) {
      if (e instanceof RuleError) return send(ws, { type: "rule", violations: e.violations, action: msg.action });
      send(ws, { type: "error", message: e.message || String(e) });
    }
  });
  ws.on("close", () => {
    const room = ws.room;
    if (!room) return;
    room.clients.delete(ws);
    if (SEATS.includes(ws.seat) && room.state.seats[ws.seat] && ![...room.clients].some((c) => c.seat === ws.seat)) room.state.seats[ws.seat].connected = false;
    broadcast(room);
  });
});
function join_(ws, msg) {
  if (ws.room) throw new Error("Already at a table. Reload the page to change seat or table.");
  if (!validRoom(msg.room)) throw new Error("Bad room name.");
  const room = loadRoom(msg.room);
  const name = String(msg.name || "Player").slice(0, 30);
  let seat = SEATS.includes(msg.seat) ? msg.seat : "spectator";
  let token = null;
  if (seat !== "spectator") {
    const held = room.state.seats[seat];
    if (held && held.token !== msg.token && held.connected) throw new Error(`${held.name} is already sitting in the ${seat} seat. Pick the other seat or watch.`);
    token = held && held.token === msg.token ? held.token : randomBytes(12).toString("hex");
    const takeover = held && held.token !== msg.token;
    room.state.seats[seat] = { name, token, connected: true };
    room.seq++;
    const rec = { seq: room.seq, t: new Date().toISOString(), room: room.state.roomId, game: room.state.gameId, cycle: room.state.meta.cycle, phase: room.state.meta.phase, seat, player: name, action: "join", payload: { takeover }, summary: `${name} took the ${seat} seat${takeover ? " (replacing " + held.name + ")" : ""}` };
    room.feed.push(rec); log(room, rec);
    saveRoom(room);
  }
  ws.room = room; ws.seat = seat; ws.name = name;
  room.clients.add(ws);
  send(ws, { type: "joined", seat, token, room: msg.room });
  broadcast(room);
}
setInterval(() => { for (const ws of wss.clients) { if (!ws.isAlive) ws.terminate(); else { ws.isAlive = false; ws.ping(); } } }, 30000);

const HOST = process.env.HOST || undefined; // e.g. 127.0.0.1 behind a reverse proxy; unset listens on all interfaces
server.listen(PORT, HOST, () => console.log(`TOWS table on http://${HOST || "localhost"}:${PORT} (data in ${DATA_DIR})`));
export { server };
