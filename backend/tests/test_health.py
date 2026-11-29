import tomllib
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api import health as health_module


def test_health_reports_status_version_database_and_migration(client: TestClient) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"
    assert body["migration"] == "0001"
    expected = tomllib.loads((Path(__file__).resolve().parents[1] / "pyproject.toml").read_text())[
        "project"
    ]["version"]
    assert body["version"] == expected


def test_health_says_down_when_the_database_cannot_be_reached(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        health_module, "get_engine", lambda: (_ for _ in ()).throw(RuntimeError("no database"))
    )
    body = client.get("/api/health").json()
    assert body["database"] == "down"
    assert body["status"] == "degraded"
    assert set(body) == {"status", "version", "database", "migration"}


def test_every_response_has_a_request_id(client: TestClient) -> None:
    assert client.get("/api/health").headers["x-request-id"]
    assert (
        client.get("/api/health", headers={"x-request-id": "abc-12345678"}).headers["x-request-id"]
        == "abc-12345678"
    )


def test_docs_are_open_outside_production(client: TestClient) -> None:
    assert client.get("/api/docs").status_code == 200
