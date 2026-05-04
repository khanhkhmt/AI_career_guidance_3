from __future__ import annotations

from fastapi.testclient import TestClient

from backend.app.main import app


def _login() -> str:
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "student@example.com", "password": "student123"},
        )
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def test_health() -> None:
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_survey_template_contract() -> None:
    token = _login()
    with TestClient(app) as client:
        response = client.get("/api/v1/survey-templates/active", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["feature_set_version"]
    assert payload["sections"]
