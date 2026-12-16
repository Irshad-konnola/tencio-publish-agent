import pytest
from fastapi.testclient import TestClient

from app.db import get_session
from app.main import app


@pytest.fixture
def client(session):
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def brief(client) -> str:
    brief_id = client.post("/briefs", json={"facts": "Gym opens Monday."}).json()["id"]
    client.post(f"/briefs/{brief_id}/revisions", json={"caption": "First"})
    return f"/briefs/{brief_id}"


def test_nothing_is_approved_until_someone_approves(client, brief):
    assert client.get(brief).json()["approved_revision"] is None

    response = client.post(f"{brief}/revisions/1/approve")

    assert response.status_code == 200
    assert response.json()["approved_at"] is not None
    assert client.get(brief).json()["approved_revision"] == 1


def test_an_edit_removes_the_approval(client, brief):
    client.post(f"{brief}/revisions/1/approve")

    client.post(f"{brief}/revisions", json={"caption": "Edited"})

    assert client.get(brief).json()["approved_revision"] is None
    first, second = client.get(f"{brief}/revisions").json()
    assert first["approved_at"] is not None
    assert second["approved_at"] is None


def test_an_old_revision_cannot_be_approved(client, brief):
    client.post(f"{brief}/revisions", json={"caption": "Edited"})

    assert client.post(f"{brief}/revisions/1/approve").status_code == 409


def test_approving_twice_keeps_the_first_approval(client, brief):
    first = client.post(f"{brief}/revisions/1/approve").json()
    second = client.post(f"{brief}/revisions/1/approve")

    assert second.status_code == 200
    assert second.json()["approved_at"] == first["approved_at"]


def test_unknown_brief_or_revision_is_404(client, brief):
    assert client.post(f"{brief}/revisions/9/approve").status_code == 404
    assert client.post("/briefs/999999/revisions/1/approve").status_code == 404
    assert client.get("/briefs/999999").status_code == 404
