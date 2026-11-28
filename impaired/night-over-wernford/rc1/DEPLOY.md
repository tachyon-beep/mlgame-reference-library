# Deploying Night Over Wernford (RC1.0)

One Node process serves the built web client, the REST lobby (`/api/tables`) and the game WebSocket
(`/api/tables/:id/socket`). Tables are JSON files in `DATA_DIR`. It is built for a small, trusted group
(one instance, no accounts); see `systems/ENHANCEMENTS-2026-11.md` Track B4 before hosting publicly.

## Docker

```bash
docker build -t wernford --build-arg GIT_SHA=$(git rev-parse HEAD) .
docker volume create wernford-data
docker run -d --init --name wernford --restart unless-stopped \
  -p 127.0.0.1:3000:3000 -v wernford-data:/data \
  -e TRUST_PROXY=1 wernford
curl -s http://127.0.0.1:3000/health   # {"ok":true,"tables":0,"specVersion":"RC1.0.0","schemaVersion":2}
```

The image builds the client, installs production dependencies only, and runs the TypeScript server with `tsx`
as the non-root `node` user. `HOST=0.0.0.0`, `PORT=3000` and `DATA_DIR=/data` (a volume) are preset; Docker's
`HEALTHCHECK` polls `/health` (60 s start period, see *Upgrades*). The runtime stage normalises file modes
(`chmod -R a+rX,go-w /app`), so a build from a checkout with restrictive file modes (e.g. a generated `0600`
schema) still starts as `node`; tests are not shipped. Smoke-check an image before deploying:

```bash
docker run --rm --entrypoint sh wernford -c 'id -un; test -r /app/packages/data/schema/card.schema.json && echo readable'
docker run -d --name wernford-smoke -p 127.0.0.1:3299:3000 wernford && sleep 5 \
  && curl -sf http://127.0.0.1:3299/health; docker rm -f wernford-smoke
```

`docker stop` sends SIGTERM, which closes the server cleanly. Use `--init`
(compose: `init: true`): the server runs as `tsx` → `node`, and the init process forwards signals and reaps
children, so neither process is left behind as PID 1.

Without Docker: `npm ci && npm run build:web && HOST=127.0.0.1 PORT=3000 DATA_DIR=/var/lib/wernford npm start`
under systemd (`Restart=always`) or similar. `npm start` runs npm → tsx → node: stop the whole process group
(systemd's default `KillMode=control-group` does; by hand, `kill -TERM -- -<pgid>`), not just the npm PID.

## Environment

| Variable | Default | Meaning |
|---|---|---|
| `PORT` | `3000` | listen port (integer 0–65535; invalid → exit 1) |
| `HOST` | `127.0.0.1` | listen address. Use `0.0.0.0` in a container (the image sets it); keep loopback on a bare host behind a proxy |
| `DATA_DIR` | `apps/server/data` | table files (`<id>.json`, previous write `<id>.json.bak`). Files hold seat tokens and reclaim codes: they are written `0600`, and on start the server removes group/other access from the directory and existing table files (owner bits are left alone) |
| `TRUST_PROXY` | off | `1` = the server sits behind exactly one trusted reverse proxy; rate limits key on the X-Forwarded-For hop that proxy appended (DEC-GAME-08). Only set it when the port is reachable **only** through that proxy |
| `RATE_LIMIT` | on | `off` disables the lobby rate limits and the per-socket WebSocket message budget (40 burst, 20/s). Other transport limits stay on: commands ≤ 4 KB, 4 MiB unsent data per socket (slow consumers closed 1013), HTTP headers 10 s / request 30 s |
| `GIT_SHA` | `git rev-parse HEAD` if available | recorded in new table files (informational only; not used to skip verification) |
| `FSYNC` | on | `off` skips fsync on saves — dev/test only |
| `ALLOW_TEST_SEED` | off | `1` lets `POST /api/tables/:id/start` take a `seed` (deterministic e2e tests). **Never set in production** |

## Reverse proxy (TLS + WebSocket)

Caddy obtains certificates automatically and proxies WebSocket upgrades without extra configuration:

```caddyfile
wernford.example.org {
	encode zstd gzip
	reverse_proxy 127.0.0.1:3000
}
```

Caddy sets `X-Forwarded-For` to the connecting client address (it ignores a client-supplied header unless
`trusted_proxies` is configured), which is what `TRUST_PROXY=1` expects. With nginx, forward the upgrade
(`proxy_http_version 1.1; proxy_set_header Upgrade $http_upgrade; proxy_set_header Connection "upgrade";`)
and set `proxy_set_header X-Forwarded-For $remote_addr;`, and raise `proxy_read_timeout` above the server's
25 s WebSocket heartbeat (the default 60 s is fine).

## Backups

Each table is one small JSON file, written atomically (temp file, fsync, rename; the previous version kept as
`.bak`). Copying the directory while the server runs is safe:

```bash
# nightly, e.g. from cron
docker run --rm -v wernford-data:/data:ro -v /srv/backups:/backup alpine \
  tar czf /backup/wernford-$(date +%F).tgz -C /data .
find /srv/backups -name 'wernford-*.tgz' -mtime +30 -delete
```

Restore: stop the container, unpack into the volume, start it. If a table file is corrupt on load, the server
logs `PERSISTENCE ERROR … RECOVERED FROM BACKUP` and uses `<id>.json.bak` (losing at most the last change).

## Upgrades: deploy engine changes only between games

Every table records its command log, setup (seed), schema version and the engine/data version. On start the
server replays each in-progress game's log and compares the result with the stored state (finished games are
checked the first time someone opens them). If an engine or card-data change
makes an in-progress game replay differently, that table becomes **legacy**: still viewable (`/state`,
`/replay`), but every command is rejected with `LEGACY_TABLE`. There are no state migrations yet, so:

- deploy engine/data changes when no game is in progress (check `/health` and the data dir), or accept that
  running games freeze as view-only;
- server-only changes (lobby, transport, headers) are safe at any time — a restart reconnects clients
  automatically and re-arms turn timers;
- older files without a command log (schema 1): unstarted tables are upgraded; games in progress keep working
  but cannot be verified; finished ones are view-only (DEC-STACK-11).

To keep restarts fast, each save records a replay verdict keyed by spec version, card-data hash and a **build
hash**: sha256 of `packages/engine/src`, `packages/data/{src,data,schema}`, `apps/server/src` and
`package-lock.json`, computed from the shipped files at startup (no `.git` or `GIT_SHA` needed). Any change to
those files — committed or not — re-verifies every table once on the next start. If the hash cannot be computed
(missing source directory), the server logs a warning and replays every table on every load.

Boot cost: loading parses every table file (~0.4 s for 1,000 files) and replays only the **games in progress**
whose cached verdict is stale — after a deploy that changed engine/data/server files, roughly 0.1 s per game
(a 136-command game) on a small host; `/health` answers once that is done. Finished games are verified lazily,
so they add nothing. The Docker healthcheck allows 60 s; with hundreds of games in progress across an engine
upgrade, raise `--health-start-period` accordingly. A server-only deploy that does not touch those files
(e.g. a new `GIT_SHA` alone) replays nothing.
