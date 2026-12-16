"""Runs against a real PostgreSQL. Start it with: docker compose up -d db"""

import pytest
from alembic import command
from sqlalchemy.exc import IntegrityError

from app.models import Brief, Revision


def test_migration_matches_models(alembic_config):
    command.check(alembic_config)


def test_brief_keeps_its_revisions_in_order(session):
    brief = Brief(facts="Gym opens Monday")
    brief.revisions = [Revision(number=2, caption="second"), Revision(number=1, caption="first")]
    session.add(brief)
    session.commit()
    session.expire_all()

    assert [r.caption for r in brief.revisions] == ["first", "second"]
    assert brief.created_at is not None


def test_revision_number_is_unique_per_brief(session):
    brief = Brief(facts="Gym opens Monday")
    brief.revisions = [Revision(number=1, caption="a"), Revision(number=1, caption="b")]
    session.add(brief)

    with pytest.raises(IntegrityError):
        session.commit()
