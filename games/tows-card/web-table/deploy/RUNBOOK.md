# Running the table on your own server

This covers a Linux server behind Cloudflare, sized for a few dozen players. One Node process serves the page and the WebSocket (`/ws`) on one port. Games and logs live in one data folder. Back up that folder and you have everything.

## 1. Run it

**With Docker (recommended).** On the server:

```sh
git clone https://github.com/tachyon-beep/mlgame-reference-library.git /opt/mlgame-reference-library   # private repo: use a deploy key or token
cd /opt/mlgame-reference-library/games/tows-card/web-table
echo "ADMIN_KEY=$(openssl rand -hex 16)" > .env      # keep this; it opens /admin
docker compose up -d --build
curl -s http://127.0.0.1:8047/healthz                # prints ok
```

The container listens on `127.0.0.1:8047` only, restarts on its own, and keeps games and logs in the `tows-data` volume. Set `TOWS_PORT` in `.env` to use another port.

**Without Docker.** Install Node 20 or later. Then:

```sh
cd /opt/mlgame-reference-library/games/tows-card/web-table
npm ci --omit=dev && npm run build
sudo useradd --system --no-create-home tows
echo "ADMIN_KEY=$(openssl rand -hex 16)" | sudo tee /etc/tows-table.env
sudo cp deploy/tows-table.service /etc/systemd/system/    # edit WorkingDirectory if you cloned elsewhere
sudo systemctl daemon-reload && sudo systemctl enable --now tows-table
```

Data goes to `/var/lib/tows-table`.

## 2. Put Cloudflare in front

**Cloudflare Tunnel (simplest; no open ports).** In Zero Trust › Networks › Tunnels, create a tunnel and install `cloudflared` on the server as it shows you. Then add a public hostname, for example `tows.example.com`, with service `http://127.0.0.1:8047`. WebSockets work through a tunnel with no extra settings.

**Proxied DNS and your own reverse proxy.** Point an orange-cloud record at the server. Make sure Network › WebSockets is on (it is by default). Pass the upgrade headers. For nginx:

```nginx
location / {
    proxy_pass http://127.0.0.1:8047;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_set_header Host $host;
    proxy_read_timeout 1h;
}
```

The page connects back with `wss://` when it is served over HTTPS, so Cloudflare's certificate is all you need. The server pings every 30 seconds, well inside Cloudflare's 100-second idle limit. Every response is sent `no-cache`, so Cloudflare never serves an old `app.js` after an update.

## 3. Use it

- Open `https://tows.example.com`, choose **Open a new table**, and send the link to the other player. Each table is a pair of seats plus any number of watchers. Twenty people means about ten tables at once, which is light work for one process.
- Each player's browser remembers its seat. Closing the tab or losing the connection is safe: open the same link and you are back in your seat.
- `https://tows.example.com/admin?key=<ADMIN_KEY>` lists every game log and downloads them one at a time or as one file. The key travels in the URL, so share the admin link only with people who should read every log.

## 4. Update

```sh
cd /opt/mlgame-reference-library && git pull
cd games/tows-card/web-table
docker compose up -d --build        # or: npm ci --omit=dev && npm run build && sudo systemctl restart tows-table
```

Tables are saved to disk after every move. A restart drops the connections for a few seconds, and the players' pages reconnect them to the same game. Update between moves, not in the middle of a Night attempt.

## 5. Back up

Everything is in the data folder: `rooms/` holds the live tables and `logs/` holds one JSONL file per game.

```sh
docker run --rm -v tows-table_tows-data:/data -v "$PWD":/out alpine tar czf /out/tows-data-$(date +%F).tgz -C /data .
# without Docker: sudo tar czf tows-data-$(date +%F).tgz -C /var/lib/tows-table .
```

`docker-compose.yml` fixes the project name to `tows-table`, so the volume is always `tows-table_tows-data`. Check with `docker volume ls`.
