from collections.abc import Iterator

import pytest
from fastapi import Depends
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.main import app
from app.models import User
from tests.helpers import make_user


@pytest.fixture(autouse=True)
def admin_only_route() -> Iterator[None]:
    @app.get("/api/test-admin-only")
    def admin_only(user: User = Depends(require_role("admin"))) -> dict[str, str]:
        return {"email": user.email}

    yield
    app.router.routes[:] = [
        r for r in app.router.routes if getattr(r, "path", "") != "/api/test-admin-only"
    ]


def sign_in(client: TestClient, email: str, password: str) -> None:
    assert (
        client.post("/api/auth/login", json={"email": email, "password": password}).status_code
        == 200
    )


def test_an_admin_passes_the_role_guard(client: TestClient, db: Session) -> None:
    _, plain = make_user(db, "boss@example.com", "admin")
    sign_in(client, "boss@example.com", plain)
    response = client.get("/api/test-admin-only")
    assert response.status_code == 200
    assert response.json() == {"email": "boss@example.com"}


def test_a_user_without_the_role_gets_403(client: TestClient, db: Session) -> None:
    _, plain = make_user(db, "person@example.com", "user")
    sign_in(client, "person@example.com", plain)
    response = client.get("/api/test-admin-only")
    assert response.status_code == 403
    assert response.headers["content-type"].startswith("application/problem+json")
    assert response.json()["code"] == "forbidden"


def test_without_a_session_the_guard_answers_401(client: TestClient) -> None:
    assert client.get("/api/test-admin-only").status_code == 401
