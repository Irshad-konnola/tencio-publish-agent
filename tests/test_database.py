"""Runs against a real PostgreSQL. Start it with: docker compose up -d db"""

import os

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, make_url, text
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session

from app.models import Brief, Revision

TEST_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://publish:publish@127.0.0.1:5433/publish_test",
)


def create_test_database():
    url = make_url(TEST_URL)
    admin = create_engine(
        url.set(database="postgres"),
        isolation_level="AUTOCOMMIT",
        connect_args={"connect_timeout": 3},
    )
    try:
        with admin.connect() as connection:
            query = text("SELECT 1 FROM pg_database WHERE datname = :name")
            if not connection.execute(query, {"name": url.database}).scalar():
                connection.execute(text(f'CREATE DATABASE "{url.database}"'))
    except OperationalError:
        pytest.skip("PostgreSQL is not running")
    finally:
        admin.dispose()


@pytest.fixture(scope="module")
def alembic_config():
    create_test_database()
    config = Config("alembic.ini")
    config.set_main_option("sqlalchemy.url", TEST_URL)
    command.downgrade(config, "base")
    command.upgrade(config, "head")
    yield config
    command.downgrade(config, "base")


@pytest.fixture
def session(alembic_config):
    engine = create_engine(TEST_URL)
    with engine.connect() as connection:
        transaction = connection.begin()
        with Session(bind=connection, join_transaction_mode="create_savepoint") as session:
            yield session
        transaction.rollback()
    engine.dispose()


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
