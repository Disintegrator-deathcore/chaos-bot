import pytest

from chaos_bot.database.connection import async_session_factory
from chaos_bot.database.repositories import (
    ChatRepository,
    ConsentRepository,
    UserRepository,
)


@pytest.mark.asyncio
async def test_repositories():
    """Проверяет основные операции с пользователями, беседами и согласиями."""

    user_id = 987654321
    chat_id = 2_987_654_321

    async with async_session_factory() as session:
        try:
            users = UserRepository(session)
            chats = ChatRepository(session)
            consents = ConsentRepository(session)

            # Регистрация пользователя и беседы.
            await users.ensure_exists(user_id)
            await chats.ensure_exists(chat_id)

            # Повторная регистрация не должна вызывать ошибку.
            await users.ensure_exists(user_id)
            await chats.ensure_exists(chat_id)

            # Без согласия доступ запрещён.
            assert await consents.is_allowed(user_id, chat_id) is False

            # Выдаём согласие.
            await consents.set_consent(user_id, chat_id, True)
            assert await consents.is_allowed(user_id, chat_id) is True

            # Отзываем согласие.
            await consents.set_consent(user_id, chat_id, False)
            assert await consents.is_allowed(user_id, chat_id) is False

        finally:
            # Тестовые изменения не сохраняются в базе.
            await session.rollback()