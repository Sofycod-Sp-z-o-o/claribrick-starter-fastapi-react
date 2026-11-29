"""GET /api/health: the service, the database and the last migration."""

import tomllib
from functools import lru_cache
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from fastapi import APIRouter
from sqlalchemy import text

from app.db.session import get_engine

router = APIRouter()
PACKAGE = "claribrick-starter-backend"


@lru_cache
def app_version() -> str:
    """The version from pyproject.toml (the installed package, else the file itself)."""
    try:
        return version(PACKAGE)
    except PackageNotFoundError:
        data = tomllib.loads((Path(__file__).resolve().parents[2] / "pyproject.toml").read_text())
        return str(data["project"]["version"])


def read_database() -> tuple[str, str]:
    """("ok" | "down", the current Alembic revision, or "none" before the first migration, "unknown" when the database is down)."""
    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
            try:
                revision = connection.execute(
                    text("SELECT version_num FROM alembic_version")
                ).scalar()
            except Exception:
                connection.rollback()
                revision = None
            return "ok", str(revision) if revision else "none"
    except Exception:
        return "down", "unknown"


@router.get("/api/health")
def health() -> dict[str, str]:
    database, migration = read_database()
    return {
        "status": "ok" if database == "ok" else "degraded",
        "version": app_version(),
        "database": database,
        "migration": migration,
    }
