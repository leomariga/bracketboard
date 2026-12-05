# syntax=docker/dockerfile:1

# ---- Frontend dependencies (shared by the dev server and the production build) ----
# Runs as the image's "node" user (uid 1000, the usual first user on Linux) so the dev
# container can write to node_modules. The frontend output is static files, so it always
# builds on the native platform, even when building images for other architectures.
FROM --platform=$BUILDPLATFORM node:26-alpine AS frontend-deps
ENV NPM_CONFIG_UPDATE_NOTIFIER=false
WORKDIR /app/frontend
RUN chown node:node /app/frontend
USER node
COPY --chown=node:node frontend/package.json frontend/package-lock.json ./
RUN --mount=type=cache,target=/home/node/.npm,uid=1000,gid=1000 npm ci

# ---- Frontend dev server (used by compose.dev.yaml) ----
FROM frontend-deps AS frontend-dev
COPY --chown=node:node frontend/ ./
CMD ["npm", "run", "dev"]

# ---- Frontend production build ----
FROM frontend-deps AS frontend-build
# Optional analytics (Umami), off unless these build args are set.
ARG UMAMI_SCRIPT_URL="" UMAMI_WEBSITE_ID="" UMAMI_DOMAINS=""
ENV VITE_UMAMI_SCRIPT_URL=$UMAMI_SCRIPT_URL \
    VITE_UMAMI_WEBSITE_ID=$UMAMI_WEBSITE_ID \
    VITE_UMAMI_DOMAINS=$UMAMI_DOMAINS
COPY --chown=node:node frontend/ ./
RUN npm run build

# ---- Backend base: Python + uv ----
FROM python:3.14-slim AS backend-base
COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /uvx /bin/
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH=/opt/venv/bin:$PATH \
    PYTHONUNBUFFERED=1
WORKDIR /app/backend

# ---- Backend dev: all dependencies (used by compose.dev.yaml and tests) ----
FROM backend-base AS dev
COPY backend/pyproject.toml backend/uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked --no-install-project
COPY backend/ ./
ENV LOG_FORMAT=console
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload", "--no-access-log"]

# ---- Production (default target, must stay last) ----
FROM backend-base AS prod
COPY backend/pyproject.toml backend/uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked --no-dev --no-install-project
COPY backend/ ./
COPY --from=frontend-build /app/frontend/dist /app/static
RUN useradd --uid 1000 --create-home app && mkdir -p /data && chown app:app /data
USER app
ENV STATIC_DIR=/app/static \
    DATABASE_URL=sqlite:////data/app.db \
    LOG_FORMAT=json
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health', timeout=4)"]
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips='*' --no-access-log"]
