import asyncio
import shutil

import pytest
from httpx import AsyncClient

from maosm.orchestrator.config import settings
from maosm.orchestrator.db.sqlite_client import close_db, init_db
from maosm.orchestrator.main import app
from maosm.orchestrator.memory.qdrant_client import QdrantMemory


@pytest.fixture(scope="session", autouse=True)
def session_setup_teardown():
    """
    Manages session-scoped setup and teardown for tests.
    """
    # === Setup ===
    test_db_path = settings.DB_PATH.parent / "test_maosm.db"
    test_qdrant_path = settings.QDRANT_PATH.parent / "qdrant_test"

    original_db_path = settings.DB_PATH
    original_qdrant_path = settings.QDRANT_PATH

    settings.DB_PATH = test_db_path
    settings.QDRANT_PATH = test_qdrant_path

    if test_db_path.exists():
        test_db_path.unlink()
    if test_qdrant_path.exists():
        shutil.rmtree(test_qdrant_path)

    async def setup_db():
        await init_db()

    asyncio.run(setup_db())

    yield

    # === Teardown ===
    async def teardown_db():
        await close_db()

    asyncio.run(teardown_db())

    if test_db_path.exists():
        test_db_path.unlink(missing_ok=True)
    if test_qdrant_path.exists():
        shutil.rmtree(test_qdrant_path, ignore_errors=True)

    settings.DB_PATH = original_db_path
    settings.QDRANT_PATH = original_qdrant_path

@pytest.fixture(scope="session")
def qdrant_memory_instance():
    """
    Provides a Qdrant memory instance for the test session.
    """
    qdrant_memory = QdrantMemory()
    qdrant_memory.initialize_collections()
    return qdrant_memory

@pytest.fixture(scope="function")
async def test_client(qdrant_memory_instance):
    """
    Provides an asynchronous test client for making API requests.
    """
    app.state.qdrant_memory = qdrant_memory_instance
    from httpx import ASGITransport
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client
