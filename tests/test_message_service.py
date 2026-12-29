from datetime import UTC, datetime
from uuid import uuid4

import pytest
from sqlalchemy import delete, func, select

from chaos_bot.core.consent_service import ConsentService
from chaos_bot.core.message_service import MessageService
from chaos_bot.database.connection import async_session_factory
from chaos_bot.database.models import Chat, Consent, Message, User


def generate_test_ids() -> tuple[int, int, int]:
    """Генерирует уникальные идентификаторы для теста."""

    suffix = uuid4().int % 1_000_000_000

    user_id = 1_000_000_000 + suffix
    chat_id = 2_000_000_000 + suffix
    message_id = uuid4().int % 9_000_000_000_000_000_000

    return user_id, chat_id, message_id


async def cleanup_test_data(
    user_id: int,
    chat_id: int,
    message_id: int,
) -> None:
    """Удаляет тестовые данные после проверки."""

    async with async_session_factory() as session:
        await session.execute(
            delete(Message).where(
                Message.chat_peer_id == chat_id,
                Message.conversation_message_id == message_id,
            )
        )

        await session.execute(
            delete(Consent).where(
                Consent.user_vk_id == user_id,
                Consent.chat_peer_id == chat_id,
            )
        )

        await session.execute(
            delete(User).where(User.vk_id == user_id)
        )

        await session.execute(
            delete(Chat).where(Chat.vk_peer_id == chat_id)
        )

        await session.commit()

@pytest.mark.asyncio
async def test_message_is_not_saved_without_consent():
    user_id, chat_id, message_id = generate_test_ids()

    service = MessageService(ConsentService())

    saved = await service.save_message(
        vk_message_id=message_id,
        chat_peer_id=chat_id,
        sender_vk_id=user_id,
        text="Тестовое сообщение",
        sent_at=datetime.now(UTC),
        conversation_message_id=message_id,
    )

    assert saved is False


@pytest.mark.asyncio
async def test_message_is_saved_with_consent():
    user_id, chat_id, message_id = generate_test_ids()

    consent_service = ConsentService()
    message_service = MessageService(consent_service)

    try:
        await consent_service.set_consent(
            user_vk_id=user_id,
            chat_peer_id=chat_id,
            is_allowed=True,
        )

        saved = await message_service.save_message(
            vk_message_id=message_id,
            chat_peer_id=chat_id,
            sender_vk_id=user_id,
            text="Тестовое сообщение",
            sent_at=datetime.now(UTC),
            conversation_message_id=message_id,
        )

        assert saved is True

        # Повторное сохранение не должно создавать дубликат.
        duplicate = await message_service.save_message(
            vk_message_id=message_id,
            chat_peer_id=chat_id,
            sender_vk_id=user_id,
            text="Тестовое сообщение",
            sent_at=datetime.now(UTC),
            conversation_message_id=message_id,
        )

        assert duplicate is False

        async with async_session_factory() as session:
            statement = (
                select(func.count())
                .select_from(Message)
                .where(Message.vk_message_id == message_id)
            )

            result = await session.execute(statement)

            assert result.scalar_one() == 1

    finally:
        await cleanup_test_data(
            user_id,
            chat_id,
            message_id,
        )