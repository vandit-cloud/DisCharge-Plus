# Image for the AIT DevOps demo app (Practical 6)
FROM node:22-alpine

WORKDIR /app

# Install dependencies first so this layer is cached when only the code changes
COPY package.json package-lock.json ./
RUN npm ci --omit=dev

COPY src ./src

ARG APP_VERSION=1.0.0
ENV NODE_ENV=production PORT=3000 APP_VERSION=$APP_VERSION
EXPOSE 3000

# Do not run as root inside the container
USER node

HEALTHCHECK --interval=30s --timeout=3s CMD wget -qO- http://localhost:3000/api/health || exit 1
CMD ["node", "src/server.js"]
