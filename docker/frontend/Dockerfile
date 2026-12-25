# Support Ticket Management System — Frontend image scaffold
# Dependencies and Vite app are added in later milestones (M-03).

FROM node:22-alpine AS base

ENV NODE_ENV=development

WORKDIR /app

# node:22-alpine ships with the non-root "node" user (uid 1000).
# WORKDIR creates /app owned by root, so hand it to "node" before switching
# users; otherwise "npm ci" cannot create /app/node_modules.
RUN chown node:node /app
USER node

COPY --chown=node:node frontend/package.json frontend/package-lock.json ./
RUN npm ci

COPY --chown=node:node docker/frontend/healthcheck.sh /healthcheck.sh
RUN chmod +x /healthcheck.sh

EXPOSE 5173

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD ["/healthcheck.sh"]

# Dev command is set in docker-compose.yml (Vite + optional npm ci on first start).
CMD ["sleep", "infinity"]
