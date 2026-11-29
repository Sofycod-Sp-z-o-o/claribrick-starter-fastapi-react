# One image: the built frontend (a static bundle) served by the FastAPI backend.
FROM node:22-alpine AS web
WORKDIR /repo
COPY frontend/package.json frontend/package-lock.json frontend/
RUN npm --prefix frontend ci
COPY frontend frontend
COPY styles styles
RUN npm --prefix frontend run build

FROM python:3.12-slim AS runtime
COPY --from=ghcr.io/astral-sh/uv:0.11.32 /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy PYTHONUNBUFFERED=1
WORKDIR /app
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY backend/ ./
RUN uv sync --frozen --no-dev
COPY --from=web /repo/frontend/dist /app/static
ENV PATH="/app/.venv/bin:$PATH" STATIC_DIR=/app/static PORT=8080 APP_ENV=production
RUN useradd --system --no-create-home app && chown -R app /app
USER app
EXPOSE 8080
HEALTHCHECK --interval=15s --timeout=3s --start-period=20s --retries=5 \
  CMD python -c "import os,urllib.request as u; u.urlopen('http://127.0.0.1:%s/api/health' % os.environ.get('PORT','8080'), timeout=2)"
CMD ["./entrypoint.sh"]
