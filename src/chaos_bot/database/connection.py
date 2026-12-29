from collections.abc import AsyncGenerator

from sqlalchemy import URL
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from chaos_bot.config import get_settings


settings = get_settings()

# Формируем адрес подключения.
# URL.create корректно обрабатывает спецсимволы в пароле.
database_url = URL.create(
    drivername="postgresql+asyncpg",
    username=settings.db_user,
    password=settings.db_password.get_secret_value(),
    host=settings.db_host,
    port=settings.db_port,
    database=settings.db_name,
)

# Асинхронный движок SQLAlchemy.
engine = create_async_engine(
    database_url,
    echo=False,
    pool_pre_ping=True,
)

# Фабрика асинхронных сессий.
async_session_factory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Создаёт и закрывает сессию базы данных."""

    async with async_session_factory() as session:
        yield session


async def close_database() -> None:
    """Закрывает соединения с базой данных."""

    await engine.dispose()