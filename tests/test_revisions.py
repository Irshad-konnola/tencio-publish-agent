from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_session
from app.main import app, create_revision
from app.models import Brief
from app.schemas import RevisionCreate
from tests.conftest import TEST_URL


@pytest.fixture
def client(session):
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()


def new_brief(client) -> int:
    return client.post("/briefs", json={"facts": "Gym opens Monday."}).json()["id"]


def test_each_edit_is_a_new_numbered_revision(client):
    url = f"/briefs/{new_brief(client)}/revisions"

    assert client.post(url, json={"caption": "First"}).status_code == 201
    assert client.post(url, json={"caption": "Second"}).json()["number"] == 2

    saved = client.get(url).json()
    assert [(r["number"], r["caption"]) for r in saved] == [(1, "First"), (2, "Second")]


def test_unknown_brief_is_404(client):
    assert client.post("/briefs/999999/revisions", json={"caption": "x"}).status_code == 404
    assert client.get("/briefs/999999/revisions").status_code == 404


@pytest.mark.parametrize("caption", ["   ", "x" * 2201], ids=["blank", "too long"])
def test_bad_caption_is_rejected(client, caption):
    url = f"/briefs/{new_brief(client)}/revisions"
    assert client.post(url, json={"caption": caption}).status_code == 422


@pytest.mark.parametrize(
    "statement",
    ["UPDATE revisions SET caption = 'changed' WHERE id = :id", "DELETE FROM revisions WHERE id = :id"],
    ids=["update", "delete"],
)
def test_database_refuses_to_change_a_revision(client, session, statement):
    url = f"/briefs/{new_brief(client)}/revisions"
    revision_id = client.post(url, json={"caption": "Original"}).json()["id"]

    with pytest.raises(IntegrityError, match="cannot be changed or deleted"):
        session.execute(text(statement), {"id": revision_id})


def test_requests_at_the_same_time_get_different_numbers(alembic_config):
    engine = create_engine(TEST_URL, pool_size=8)
    with Session(engine) as session:
        brief = Brief(facts="Gym opens Monday.")
        session.add(brief)
        session.commit()
        brief_id = brief.id

    def add_one(_):
        with Session(engine) as session:
            return create_revision(brief_id, RevisionCreate(caption="x"), session).number

    with ThreadPoolExecutor(max_workers=8) as pool:
        numbers = list(pool.map(add_one, range(8)))

    engine.dispose()
    assert sorted(numbers) == list(range(1, 9))
