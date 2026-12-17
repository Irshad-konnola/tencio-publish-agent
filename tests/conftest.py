"""Shared test setup. Database tests need PostgreSQL: docker compose up -d db"""

import os

os.environ["API_KEY"] = "test-key"  # before the app reads its settings

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, make_url, text
from sqlalchemy.exc import OperationalError
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.db import get_session
from app.main import app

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


@pytest.fixture(scope="session")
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


@pytest.fixture
def anonymous_client(session):
    """Talks to the API with the test database but sends no API key."""
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def client(anonymous_client):
    anonymous_client.headers["X-API-Key"] = "test-key"
    return anonymous_client
