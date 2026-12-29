import pytest_asyncio

from chaos_bot.database.connection import engine


@pytest_asyncio.fixture(autouse=True)
async def dispose_database_engine():
    """Закрывает пул соединений после каждого теста."""

    yield

    await engine.dispose()