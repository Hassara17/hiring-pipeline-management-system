
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from fastapi.testclient import TestClient

from app.main import app as fastapi_app
from app.database import Base, get_db
from app.config import settings

# Import all models so SQLAlchemy registers their tables.
import app.models


# Separate test database URL.
TEST_DATABASE_URL = settings.database_url.set(
    database="hiring_pipeline_test"
)

# Create a separate engine for automated tests.
test_engine = create_engine(
    TEST_DATABASE_URL,
    poolclass=NullPool,
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    autocommit=False,
)


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    """
    Create all tables before the test session
    and drop them after the test session.
    """
    Base.metadata.create_all(bind=test_engine)

    yield

    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


@pytest.fixture
def db_session():
    """
    Provide a database session for an individual test.
    Roll back changes after the test.
    """
    connection = test_engine.connect()
    transaction = connection.begin()

    session = TestingSessionLocal(bind=connection)

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db_session):
    """
    Provide a FastAPI test client using the test database.
    """

    def override_get_db():
        yield db_session

    fastapi_app.dependency_overrides[get_db] = override_get_db

    with TestClient(fastapi_app) as test_client:
        yield test_client

    fastapi_app.dependency_overrides.clear()
