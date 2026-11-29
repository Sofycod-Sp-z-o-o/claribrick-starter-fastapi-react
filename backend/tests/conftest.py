"""Tests run on a real PostgreSQL (docker compose up db): a throw-away database is created, migrated with Alembic and dropped at the end."""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest

TEST_URL = os.environ.get(
    "TEST_DATABASE_URL", "postgresql+psycopg://starter:starter@localhost:5432/starter_test"
)
ADMIN_URL = os.environ.get(
    "TEST_ADMIN_DATABASE_URL", "postgresql+psycopg://starter:starter@localhost:5432/postgres"
)

# The settings are read once: point them at the test database BEFORE the application is imported.
os.environ["DATABASE_URL"] = TEST_URL
os.environ["APP_ENV"] = "test"
os.environ["COOKIE_SECURE"] = "true"
os.environ["LOGIN_MAX_FAILURES"] = "5"
os.environ["TRUSTED_PROXY_COUNT"] = "0"
os.environ["STATIC_DIR"] = "does-not-exist"

from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine, make_url, text  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from alembic import command  # noqa: E402
from app.core.rate_limit import login_limiter  # noqa: E402
from app.db.session import get_sessionmaker  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def database() -> Iterator[None]:
    name = make_url(TEST_URL).database or "starter_test"
    admin = create_engine(ADMIN_URL, isolation_level="AUTOCOMMIT")
    with admin.connect() as connection:
        connection.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
        connection.execute(text(f'CREATE DATABASE "{name}"'))
    command.upgrade(Config(str(Path(__file__).resolve().parents[1] / "alembic.ini")), "head")
    yield
    get_sessionmaker().kw["bind"].dispose()
    with admin.connect() as connection:
        connection.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
    admin.dispose()


@pytest.fixture(autouse=True)
def clean() -> None:
    with get_sessionmaker()() as db:
        db.execute(text("TRUNCATE sessions, users CASCADE"))
        db.commit()
    login_limiter.clear()


@pytest.fixture
def db() -> Iterator[Session]:
    with get_sessionmaker()() as session:
        yield session


@pytest.fixture
def client() -> Iterator[TestClient]:
    # https: the session cookie is Secure, so the client only sends it over https.
    with TestClient(app, base_url="https://testserver", raise_server_exceptions=False) as c:
        yield c
