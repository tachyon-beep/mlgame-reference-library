# Night Over Wernford RC1.0 — game server + built web client in one image.
#   docker build -t wernford --build-arg GIT_SHA=$(git rev-parse HEAD) .
#   docker run -d --init --name wernford -p 127.0.0.1:3000:3000 -v wernford-data:/data --restart unless-stopped wernford
# See DEPLOY.md (reverse proxy/TLS, backups, env vars, upgrade policy).

# Node 24 = CI's version (DEC-STACK-02).
ARG NODE_IMAGE=node:24-bookworm-slim

# ---- 1. install (all workspaces, dev deps included) + build the web client
FROM ${NODE_IMAGE} AS build
WORKDIR /app
COPY . .
RUN npm ci --no-audit --no-fund && npm run build:web

# ---- 2. runtime: production deps only, TypeScript run directly with tsx (no compile step)
FROM ${NODE_IMAGE} AS run
WORKDIR /app
COPY package.json package-lock.json ./
COPY packages packages
# (test code — packages/*/test, apps/server/test — and the test-only @rc1/testkit sources are removed after install;
# testkit's package.json stays for the workspace link)
COPY apps/server apps/server
COPY apps/web/package.json apps/web/package.json
COPY apps/web/public apps/web/public
COPY --from=build /app/apps/web/dist apps/web/dist
# tsx is a root devDependency; install the locked version globally instead of shipping every dev dependency.
RUN npm ci --omit=dev --ignore-scripts --no-audit --no-fund \
 && npm install -g --no-audit --no-fund "tsx@$(node -p "require('./package-lock.json').packages['node_modules/tsx'].version")" \
 && npm cache clean --force \
 && rm -rf packages/*/test packages/testkit/src apps/server/test \
 && chmod -R a+rX,go-w /app \
 && mkdir -p /data && chown node:node /data && chmod 700 /data
# ↑ R5 NEW-10: COPY keeps the build host's file modes; a 0600 file (e.g. a generated schema) would be unreadable by
# the non-root `node` user and the server would fail to start. Normalise to world-readable, root-owned, not writable.

# GIT_SHA is informational (recorded in table files). Replay-verdict caching keys on a content hash of the
# shipped engine/data/server sources computed at startup, so an empty GIT_SHA cannot bypass re-verification.
ARG GIT_SHA=""
ENV NODE_ENV=production \
    HOST=0.0.0.0 \
    PORT=3000 \
    DATA_DIR=/data \
    GIT_SHA=${GIT_SHA}
VOLUME ["/data"]
EXPOSE 3000
USER node
# start-period: boot replays only games in progress whose cached verdict is stale (after an engine/data/server change,
# ~0.1 s per game); finished games verify lazily. 60 s leaves room for a few hundred live games on a small host.
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
  CMD ["node", "-e", "fetch('http://127.0.0.1:'+(process.env.PORT||3000)+'/health').then(r=>process.exit(r.ok?0:1),()=>process.exit(1))"]
CMD ["tsx", "apps/server/src/index.ts"]
