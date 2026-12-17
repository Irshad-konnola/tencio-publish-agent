import pytest

from app.captions import MAX_CAPTION, CaptionGenerationError, Draft, FakeCaptionGenerator, get_generator
from app.main import app


def test_fake_model_is_predictable_and_uses_only_the_facts():
    facts = "Gym opens Monday. First week is free."

    first = FakeCaptionGenerator().generate(facts)
    second = FakeCaptionGenerator().generate(facts)

    assert first == second
    assert first.caption.startswith(facts)
    assert first.model == "fake-v1"


def test_fake_model_never_exceeds_the_instagram_limit():
    draft = FakeCaptionGenerator().generate("x" * 2000 + "y" * 200)

    assert len(draft.caption) <= MAX_CAPTION


class BrokenGenerator:
    def generate(self, facts):
        raise CaptionGenerationError("timeout")


class StubGenerator:
    def generate(self, facts):
        return Draft(caption=f"STUB: {facts}", model="stub")


@pytest.fixture
def brief_url(client):
    brief_id = client.post("/briefs", json={"facts": "Gym opens Monday."}).json()["id"]
    return f"/briefs/{brief_id}"


def test_draft_is_saved_as_an_unapproved_revision(client, brief_url):
    response = client.post(f"{brief_url}/draft")

    assert response.status_code == 201
    body = response.json()
    assert body["number"] == 1
    assert body["caption"].startswith("Gym opens Monday.")
    assert body["approved_at"] is None


def test_each_draft_is_a_new_revision_after_the_manual_ones(client, brief_url):
    client.post(f"{brief_url}/revisions", json={"caption": "My own words"})

    assert client.post(f"{brief_url}/draft").json()["number"] == 2


def test_a_different_model_can_be_plugged_in(client, brief_url):
    app.dependency_overrides[get_generator] = lambda: StubGenerator()

    assert client.post(f"{brief_url}/draft").json()["caption"] == "STUB: Gym opens Monday."


def test_a_failing_model_gives_502_and_saves_nothing(client, brief_url):
    app.dependency_overrides[get_generator] = lambda: BrokenGenerator()

    assert client.post(f"{brief_url}/draft").status_code == 502
    assert client.get(f"{brief_url}/revisions").json() == []


def test_draft_for_unknown_brief_is_404(client):
    assert client.post("/briefs/999999/draft").status_code == 404
