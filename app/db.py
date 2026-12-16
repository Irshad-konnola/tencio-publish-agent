from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.config import get_settings

engine = create_engine(get_settings().database_url)


def get_session() -> Iterator[Session]:
    """One database session per request, closed afterwards."""
    with Session(engine) as session:
        yield session
