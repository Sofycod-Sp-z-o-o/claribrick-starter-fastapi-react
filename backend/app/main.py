"""The FastAPI application: routers, errors, logs and (when built) the static frontend."""

import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, Response

from app.api import auth, health
from app.core.config import get_settings
from app.core.errors import ProblemError, install_error_handlers
from app.core.logging import configure_logging
from app.core.middleware import RequestContextMiddleware


def mount_frontend(app: FastAPI, static_dir: Path) -> None:
    """Serves the built frontend (a static bundle) with the single-page-app fallback; /api is never answered with the page."""
    index = static_dir / "index.html"
    root = static_dir.resolve()

    @app.get("/{path:path}", include_in_schema=False)
    def frontend(path: str) -> Response:
        if path == "api" or path.startswith("api/"):
            raise ProblemError(404, "not_found", "There is no such endpoint.")
        candidate = (root / path).resolve()
        if path and candidate.is_file() and candidate.is_relative_to(root):
            return FileResponse(candidate)
        return FileResponse(index)


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)
    docs = not settings.is_production
    app = FastAPI(
        title="Claribrick starter API",
        docs_url="/api/docs" if docs else None,
        redoc_url=None,
        openapi_url="/api/openapi.json" if docs else None,
    )
    app.add_middleware(RequestContextMiddleware)
    install_error_handlers(app)
    app.include_router(health.router)
    app.include_router(auth.router)
    static_dir = Path(settings.static_dir)
    if (static_dir / "index.html").is_file():
        mount_frontend(app, static_dir)
    logging.getLogger("app").info("started", extra={"env": settings.app_env})
    return app


app = create_app()
