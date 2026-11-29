"""Database engine and session factory.

The portfolio can run without a database — the main content is served from
static files. The database is only needed for contact messages, analytics
events and GitHub cache.
"""
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

engine = None
AsyncSessionLocal = None


class Base(DeclarativeBase):
    pass


def _make_engine():
    """Create the async engine only if DATABASE_URL is set."""
    url = settings.database_url
    if not url:
        return None
    # Convert sync postgres:// URLs to async postgresql+asyncpg://
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+asyncpg://", 1)
    elif url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
    return create_async_engine(
        url,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        echo=settings.debug,
        future=True,
    )


engine = _make_engine()

if engine:
    AsyncSessionLocal = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
    )


async def get_db() -> AsyncGenerator[AsyncSession | None, None]:
    """FastAPI dependency — yields a DB session or None when DB is unconfigured."""
    if AsyncSessionLocal is None:
        yield None
        return
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
