# Self-hosted TOWS playtest table.
# Build from the game folder (games/tows-card) so the card builder can read ../playtest and ../edition:
#   docker build -f web-table/Dockerfile -t tows-table ..      (run inside web-table)
# or just: docker compose up -d --build   (see docker-compose.yml)
FROM node:22-alpine AS build
WORKDIR /src/web-table
COPY web-table/package.json web-table/package-lock.json ./
RUN npm ci --omit=dev
COPY playtest /src/playtest
COPY edition/master-manual/design-system/assets /src/edition/master-manual/design-system/assets
COPY edition/programme-endings.md /src/edition/programme-endings.md
COPY web-table/ ./
RUN npm run build

FROM node:22-alpine
ENV NODE_ENV=production PORT=8047 DATA_DIR=/data
WORKDIR /app
COPY --from=build /src/web-table/node_modules ./node_modules
COPY --from=build /src/web-table/package.json ./
COPY --from=build /src/web-table/server ./server
COPY --from=build /src/web-table/public ./public
RUN mkdir -p /data && chown node:node /data
USER node
VOLUME /data
EXPOSE 8047
HEALTHCHECK --interval=30s --timeout=3s CMD wget -qO- http://127.0.0.1:8047/healthz || exit 1
CMD ["node", "server/server.mjs"]
