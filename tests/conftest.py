"""Pytest fixtures: test DB session and API client."""

import os

# Set before app imports so config has test API keys
os.environ.setdefault("API_KEY_READ", "read-api-key-for-demo")
os.environ.setdefault("API_KEY_WRITE", "write-api-key-for-demo")

from collections.abc import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# Load test DB URL from .env (via app config) or env so correct password is used
from app.config import settings  # noqa: E402

TEST_DATABASE_URL = settings.database_url_test

from app.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"


@pytest_asyncio.fixture
async def db_engine():
    """Create test engine and tables."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(db_engine) -> AsyncGenerator[AsyncSession, None]:
    """Provide a session; tests roll back so DB stays clean."""
    factory = async_sessionmaker(
        db_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )
    async with factory() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession):
    """HTTP client with DB override."""

    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield db_session
        # Do not rollback here; same session is used for all requests in the test.
        # Rollback happens once when db_session fixture tears down.

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac
    app.dependency_overrides.clear()


# API keys for tests (match .env.example or set in env)
READ_KEY = os.getenv("API_KEY_READ", "read-api-key-for-demo")
WRITE_KEY = os.getenv("API_KEY_WRITE", "write-api-key-for-demo")
