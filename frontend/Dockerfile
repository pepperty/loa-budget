# frontend/Dockerfile
# --- Build stage ---
FROM node:20-alpine AS build
WORKDIR /app
COPY package.json package-lock.json* pnpm-lock.yaml* yarn.lock* .npmrc* ./
RUN \
  if [ -f package-lock.json ]; then npm ci; \
  elif [ -f pnpm-lock.yaml ]; then npm -g i pnpm && pnpm i --frozen-lockfile; \
  elif [ -f yarn.lock ]; then yarn install --frozen-lockfile; \
  else npm i; fi

COPY . .
# If you need env injection, set VITE_* at build-time:
#   docker build --build-arg VITE_BACKEND_BASE=... --build-arg VITE_LIFF_ID=...
ARG VITE_BACKEND_BASE
ARG VITE_LIFF_ID
ENV VITE_BACKEND_BASE=$VITE_BACKEND_BASE
ENV VITE_LIFF_ID=$VITE_LIFF_ID
RUN npm run build

# --- Runtime stage ---
FROM nginx:alpine
WORKDIR /usr/share/nginx/html
COPY --from=build /app/dist/ ./
# Basic SPA config: send all routes to index.html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
