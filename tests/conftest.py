import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
import app.db.models  # noqa: F401  (registers every model on Base.metadata)
from app.db.session import get_db
from app.main import app


# Each test gets a fresh in-memory SQLite database, so tests never touch
# your real PostgreSQL data. StaticPool keeps one shared connection so the
# in-memory database survives across sessions within a test.
@pytest.fixture
def session_factory():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False
    )
    Base.metadata.create_all(bind=engine)

    yield TestingSessionLocal

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def db_session(session_factory):
    """A database session for tests that need to inspect rows directly."""
    db = session_factory()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client(session_factory):
    def override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def register_and_login(client: TestClient, prefix: str) -> dict:
    """Register a company owner through the real API and return auth headers."""
    password = "StrongPass123"

    response = client.post("/api/v1/auth/register", json={
        "company_name": f"{prefix} Company",
        "company_email": f"{prefix}@company.com",
        "name": f"{prefix} Owner",
        "email": f"{prefix}.owner@company.com",
        "password": password,
    })
    assert response.status_code == 201, response.text

    response = client.post("/api/v1/auth/login", json={
        "email": f"{prefix}.owner@company.com",
        "password": password,
    })
    assert response.status_code == 200, response.text

    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def company_a_headers(client):
    return register_and_login(client, "alpha")


@pytest.fixture
def company_b_headers(client):
    return register_and_login(client, "beta")
