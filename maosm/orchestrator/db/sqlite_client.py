import asyncio

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from maosm.orchestrator.config import settings

_engine = None

def get_engine():
    """
    Returns a cached instance of the SQLAlchemy async engine.
    The engine is created on the first call.
    """
    global _engine
    if _engine is None:
        _engine = create_async_engine(
            f"sqlite+aiosqlite:///{settings.DB_PATH}",
            echo=False,
        )
    return _engine

async def get_db() -> AsyncSession:
    """
    Dependency to get a DB session.
    """
    engine = get_engine()
    AsyncSessionLocal = sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    async with AsyncSessionLocal() as session:
        yield session

from .models import metadata


async def init_db():
    """
    Initializes the database by creating all tables defined in the metadata.
    """
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(metadata.create_all)
    print("Database initialized successfully.")

async def close_db():
    """
    Closes the database engine connection.
    """
    engine = get_engine()
    if engine:
        await engine.dispose()
        global _engine
        _engine = None

if __name__ == "__main__":
    # Example of how to run the initialization
    async def main():
        await init_db()
        await close_db()

    asyncio.run(main())
