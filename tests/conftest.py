import pytest
from sqlalchemy.orm import Session

from app.db.database import SessionLocal


@pytest.fixture
def db():
    session = SessionLocal()

    try:
        yield session
    finally:
        session.close()