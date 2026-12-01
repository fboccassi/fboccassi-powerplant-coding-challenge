"""HTTP-level tests for the production plan endpoint."""

import json
import logging
from pathlib import Path

from fastapi.testclient import TestClient

from powerplant_api.api import routes
from powerplant_api.main import app

FIXTURES = Path(__file__).parent / "fixtures"
client = TestClient(app)


def load_json_fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def test_productionplan_endpoint_returns_official_response() -> None:
    payload = load_json_fixture("payload3.json")
    expected = load_json_fixture("response3.json")

    response = client.post("/productionplan", json=payload)

    assert response.status_code == 200
    assert response.json() == expected


def test_productionplan_endpoint_returns_422_when_load_is_impossible() -> None:
    payload = load_json_fixture("payload3.json")
    payload["load"] = 2000

    response = client.post("/productionplan", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"] == (
        "No combination of power plants can meet the requested load exactly"
    )


def test_productionplan_endpoint_logs_unexpected_error(
    monkeypatch, caplog
) -> None:
    def fail_unexpectedly(request):
        raise RuntimeError("database-like internal failure")

    monkeypatch.setattr(routes, "calculate_production_plan", fail_unexpectedly)
    payload = load_json_fixture("payload3.json")

    with caplog.at_level(logging.ERROR):
        response = client.post("/productionplan", json=payload)

    assert response.status_code == 500
    assert response.json() == {"detail": "Internal server error"}
    assert "Unexpected error while creating a production plan" in caplog.text


def test_productionplan_endpoint_rejects_invalid_input() -> None:
    response = client.post("/productionplan", json={"load": -1})

    assert response.status_code == 422
