# syntax=docker/dockerfile:1

# ==============================================================================
# STAGE 1: Builder (compiles dependencies, stripped from final runtime image)
# ==============================================================================
FROM node:22-alpine AS builder
WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci --ignore-scripts

COPY . .
RUN npm run build && npm prune --omit=dev

# ==============================================================================
# STAGE 2: Hardened Production Runtime (non-root, minimal attack surface)
# ==============================================================================
FROM node:22-alpine AS runtime
WORKDIR /app

ENV NODE_ENV=production \
    PORT=8080

# Create dedicated unprivileged user & group
RUN addgroup -S appgroup && adduser -S appuser -G appgroup

# Copy only compiled artifacts & production node_modules
COPY --from=builder --chown=appuser:appgroup /app/dist ./dist
COPY --from=builder --chown=appuser:appgroup /app/node_modules ./node_modules
COPY --from=builder --chown=appuser:appgroup /app/package.json ./package.json

USER appuser
EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD wget -qO- http://127.0.0.1:8080/health || exit 1

CMD ["node", "dist/server.js"]
