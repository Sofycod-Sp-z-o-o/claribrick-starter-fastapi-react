import io
import json
import logging

from fastapi.testclient import TestClient

from app.core.logging import JsonFormatter, redact
from tests.helpers import make_user, new_password


def test_unknown_api_path_is_problem_json(client: TestClient) -> None:
    response = client.get("/api/nothing-here")
    assert response.status_code == 404
    assert response.headers["content-type"].startswith("application/problem+json")
    body = response.json()
    assert set(body) == {"type", "title", "status", "code", "detail"}
    assert body["code"] == "not_found"


def test_invalid_body_is_problem_json_and_does_not_echo_the_values(client: TestClient) -> None:
    secret_value = new_password()
    response = client.post(
        "/api/auth/login", json={"email": "not-an-email", "password": secret_value}
    )
    assert response.status_code == 422
    assert response.headers["content-type"].startswith("application/problem+json")
    assert response.json()["code"] == "validation_error"
    assert secret_value not in response.text


def test_logs_are_json_with_the_request_id_and_never_hold_the_password(client: TestClient) -> None:
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.addHandler(handler)
    previous = root.level
    root.setLevel(logging.INFO)
    try:
        wrong = new_password()
        response = client.post(
            "/api/auth/login", json={"email": "nobody@example.com", "password": wrong}
        )
    finally:
        root.removeHandler(handler)
        root.setLevel(previous)
    lines = [json.loads(line) for line in stream.getvalue().splitlines() if line.strip()]
    assert lines, "the request wrote no log line"
    assert all(
        line["request_id"] == response.headers["x-request-id"]
        for line in lines
        if line["logger"].startswith("app.")
    )
    assert wrong not in stream.getvalue()


def test_redact_masks_sensitive_keys_and_text() -> None:
    cleaned = redact(
        {"password": "abc", "nested": {"token": "xyz"}, "note": "password=abc and token: xyz"}
    )
    text = json.dumps(cleaned)
    assert "abc" not in text
    assert "xyz" not in text


def test_a_crash_is_a_generic_problem_json(client: TestClient) -> None:
    from app.main import app

    @app.get("/api/test-crash")
    def crash() -> None:
        raise RuntimeError("secret internal detail")

    response = client.get("/api/test-crash")
    assert response.status_code == 500
    assert response.json()["code"] == "internal_error"
    assert "secret internal detail" not in response.text


def test_a_user_can_be_created_for_the_helpers(db) -> None:  # type: ignore[no-untyped-def]
    user, plain = make_user(db)
    assert user.password_hash.startswith("$argon2id$")
    assert plain not in user.password_hash
