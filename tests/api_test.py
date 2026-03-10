from fastapi.testclient import TestClient

from stealth_browser_framework.api import create_app


def test_session_creation_endpoint_returns_session() -> None:
    with TestClient(create_app()) as client:
        response = client.post("/sessions", json={"profile_id": "market-intel", "start_url": "https://example.test/dashboard"})

        assert response.status_code == 200
        payload = response.json()
        assert payload["session_id"] == "session_0001"
        assert payload["backend"] == "mock"


def test_action_endpoint_persists_latest_action() -> None:
    with TestClient(create_app()) as client:
        created = client.post("/sessions", json={"profile_id": "market-intel", "start_url": "https://example.test/dashboard"})
        session_id = created.json()["session_id"]

        response = client.post(f"/sessions/{session_id}/actions", json={"action": "capture_text"})

        assert response.status_code == 200
        payload = response.json()
        assert payload["actions"] == ["capture_text"]
        assert payload["metadata"]["last_action"]["action"] == "capture_text"
