from datetime import timedelta

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import session_id_of
from app.models import UserSession
from app.services.auth import now
from tests.helpers import make_user, new_password


def login(client: TestClient, email: str, password: str):  # type: ignore[no-untyped-def]
    return client.post("/api/auth/login", json={"email": email, "password": password})


def test_login_with_the_right_password_sets_the_session_cookie(
    client: TestClient, db: Session
) -> None:
    user, plain = make_user(db, "Person@Example.com", "user")
    response = login(client, "person@example.com", plain)
    assert response.status_code == 200
    assert response.json() == {
        "user": {"id": str(user.id), "email": "person@example.com", "role": "user"}
    }
    cookie = response.headers["set-cookie"].lower()
    assert get_settings().session_cookie_name in cookie
    for flag in ("httponly", "secure", "samesite=lax"):
        assert flag in cookie
    assert f"max-age={8 * 3600}" in cookie
    session = client.get("/api/auth/session")
    assert session.status_code == 200
    assert session.json()["user"]["email"] == "person@example.com"


def test_the_password_is_stored_as_argon2id_only(db: Session) -> None:
    user, plain = make_user(db)
    assert user.password_hash.startswith("$argon2id$")
    assert plain not in user.password_hash


def test_a_wrong_password_and_an_unknown_e_mail_look_the_same(
    client: TestClient, db: Session
) -> None:
    make_user(db, "person@example.com")
    wrong = login(client, "person@example.com", new_password())
    unknown = login(client, "nobody@example.com", new_password())
    for response in (wrong, unknown):
        assert response.status_code == 401
        assert response.headers["content-type"].startswith("application/problem+json")
        assert response.json()["code"] == "invalid_credentials"
    assert wrong.json()["detail"] == unknown.json()["detail"]
    assert "set-cookie" not in wrong.headers


def test_session_without_a_cookie_is_401(client: TestClient) -> None:
    response = client.get("/api/auth/session")
    assert response.status_code == 401
    assert response.json()["code"] == "not_authenticated"


def test_logout_ends_the_session(client: TestClient, db: Session) -> None:
    _, plain = make_user(db)
    login(client, "person@example.com", plain)
    assert client.post("/api/auth/logout").status_code == 204
    assert client.get("/api/auth/session").status_code == 401
    assert db.scalar(select(UserSession.id)) is None


def test_an_expired_session_is_refused_and_removed(client: TestClient, db: Session) -> None:
    _, plain = make_user(db)
    login(client, "person@example.com", plain)
    row = db.scalars(select(UserSession)).one()
    row.expires_at = now() - timedelta(seconds=1)
    db.commit()
    response = client.get("/api/auth/session")
    assert response.status_code == 401
    db.expire_all()
    assert db.scalar(select(UserSession.id)) is None


def test_each_use_moves_the_end_of_the_session(client: TestClient, db: Session) -> None:
    _, plain = make_user(db)
    login(client, "person@example.com", plain)
    row = db.scalars(select(UserSession)).one()
    row.expires_at = now() + timedelta(minutes=5)
    db.commit()
    assert client.get("/api/auth/session").status_code == 200
    db.expire_all()
    refreshed = db.scalars(select(UserSession)).one()
    assert refreshed.expires_at > now() + timedelta(hours=7)


def test_the_session_id_is_the_hash_of_the_cookie(client: TestClient, db: Session) -> None:
    _, plain = make_user(db)
    login(client, "person@example.com", plain)
    token = client.cookies.get(get_settings().session_cookie_name)
    assert token
    assert db.scalars(select(UserSession)).one().id == session_id_of(token) != token


def test_repeated_failed_sign_ins_from_one_address_are_limited(
    client: TestClient, db: Session
) -> None:
    _, plain = make_user(db)
    for _ in range(get_settings().login_max_failures):
        assert login(client, "person@example.com", new_password()).status_code == 401
    blocked = login(client, "person@example.com", plain)
    assert blocked.status_code == 429
    assert blocked.json()["code"] == "too_many_attempts"
    assert int(blocked.headers["retry-after"]) > 0
