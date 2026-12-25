
import os
import pytest

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.db_connection import Base
from app import orm_database
from app import conversation_database
from app import memory_database
from app.api import app


load_dotenv()

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise ValueError("TEST_DATABASE_URL is not configured")


test_engine = create_engine(
    TEST_DATABASE_URL,
    pool_pre_ping=True
)

TestSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False
)


@pytest.fixture
def postgres_test_db(monkeypatch):

    Base.metadata.create_all(bind=test_engine)

    # Redirect task database operations to the test database.
    monkeypatch.setattr(
        orm_database,
        "SessionLocal",
        TestSessionLocal
    )

    # Redirect conversation database operations as well.
    monkeypatch.setattr(
        conversation_database,
        "SessionLocal",
        TestSessionLocal
    )

    monkeypatch.setattr(memory_database, "SessionLocal", TestSessionLocal)

    try:
        yield

    finally:
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def client(postgres_test_db):

    with TestClient(app) as test_client:
        yield test_client
