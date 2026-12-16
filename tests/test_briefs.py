import pytest
from fastapi.testclient import TestClient

from app.db import get_session
from app.main import app
from app.models import Brief


@pytest.fixture
def client(session):
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_create_brief_saves_trimmed_facts(client, session):
    response = client.post("/briefs", json={"facts": "  Gym opens Monday.  "})

    assert response.status_code == 201
    body = response.json()
    assert body["facts"] == "Gym opens Monday."
    assert session.get(Brief, body["id"]).facts == "Gym opens Monday."


@pytest.mark.parametrize(
    "payload",
    [{}, {"facts": "hi"}, {"facts": " " * 50}, {"facts": "x" * 2001}],
    ids=["missing", "too short", "only spaces", "too long"],
)
def test_create_brief_rejects_bad_input(client, payload):
    assert client.post("/briefs", json=payload).status_code == 422
