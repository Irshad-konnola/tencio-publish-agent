import pytest

from app.config import Settings
from app import security

PROTECTED = [
    ("POST", "/briefs", {"facts": "Gym opens Monday."}),
    ("GET", "/briefs/1", None),
    ("POST", "/briefs/1/revisions", {"caption": "x"}),
    ("GET", "/briefs/1/revisions", None),
    ("POST", "/briefs/1/draft", None),
    ("POST", "/briefs/1/revisions/1/approve", None),
]


@pytest.mark.parametrize(("method", "url", "body"), PROTECTED)
def test_no_key_is_rejected(anonymous_client, method, url, body):
    response = anonymous_client.request(method, url, json=body)
    assert response.status_code == 401


@pytest.mark.parametrize(("method", "url", "body"), PROTECTED)
def test_wrong_key_is_rejected(anonymous_client, method, url, body):
    response = anonymous_client.request(method, url, json=body, headers={"X-API-Key": "wrong"})
    assert response.status_code == 401


def test_health_needs_no_key(anonymous_client):
    assert anonymous_client.get("/health").status_code == 200


def test_correct_key_is_accepted(client):
    assert client.post("/briefs", json={"facts": "Gym opens Monday."}).status_code == 201


def test_server_without_a_key_refuses_everything(anonymous_client, monkeypatch):
    monkeypatch.setattr(security, "get_settings", lambda: Settings(_env_file=None, api_key=None))

    response = anonymous_client.get("/briefs/1", headers={"X-API-Key": "test-key"})

    assert response.status_code == 503
