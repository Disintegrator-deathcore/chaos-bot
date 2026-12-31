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
        
async def cleanup_chat_test_data(
    user_ids: list[int],
    chat_id: int,
) -> None:
    """Удаляет все тестовые данные конкретной беседы."""

    async with async_session_factory() as session:
        await session.execute(
            delete(Message).where(Message.chat_peer_id == chat_id)
        )
        await session.execute(
            delete(Consent).where(Consent.chat_peer_id == chat_id)
        )
        await session.execute(
            delete(User).where(User.vk_id.in_(user_ids))
        )
        await session.execute(
            delete(Chat).where(Chat.vk_peer_id == chat_id)
        )
        await session.commit()
        

@pytest.mark.asyncio
async def test_revoke_consent_deletes_user_messages():
    user_id, chat_id, message_id = generate_test_ids()

    consent_service = ConsentService()
    message_service = MessageService(consent_service)

    try:
        await consent_service.set_consent(
            user_vk_id=user_id,
            chat_peer_id=chat_id,
            is_allowed=True,
        )

        for offset in range(2):
            saved = await message_service.save_message(
                vk_message_id=None,
                conversation_message_id=message_id + offset,
                chat_peer_id=chat_id,
                sender_vk_id=user_id,
                text=f"Тестовое сообщение {offset}",
                sent_at=datetime.now(UTC),
            )
            assert saved is True

        deleted_count = await consent_service.revoke_consent(
            user_vk_id=user_id,
            chat_peer_id=chat_id,
        )

        assert deleted_count == 2

        async with async_session_factory() as session:
            result = await session.execute(
                select(func.count())
                .select_from(Message)
                .where(
                    Message.sender_vk_id == user_id,
                    Message.chat_peer_id == chat_id,
                )
            )

            assert result.scalar_one() == 0

    finally:
        await cleanup_chat_test_data([user_id], chat_id)


@pytest.mark.asyncio
async def test_revoke_consent_does_not_delete_other_users_messages():
    user_id, chat_id, message_id = generate_test_ids()
    other_user_id, _, _ = generate_test_ids()

    consent_service = ConsentService()
    message_service = MessageService(consent_service)

    try:
        for current_user_id in (user_id, other_user_id):
            await consent_service.set_consent(
                user_vk_id=current_user_id,
                chat_peer_id=chat_id,
                is_allowed=True,
            )

        for current_user_id, current_message_id in (
            (user_id, message_id),
            (other_user_id, message_id + 1),
        ):
            saved = await message_service.save_message(
                vk_message_id=None,
                conversation_message_id=current_message_id,
                chat_peer_id=chat_id,
                sender_vk_id=current_user_id,
                text="Тестовое сообщение",
                sent_at=datetime.now(UTC),
            )
            assert saved is True

        await consent_service.revoke_consent(
            user_vk_id=user_id,
            chat_peer_id=chat_id,
        )

        async with async_session_factory() as session:
            result = await session.execute(
                select(func.count())
                .select_from(Message)
                .where(
                    Message.sender_vk_id == other_user_id,
                    Message.chat_peer_id == chat_id,
                )
            )

            assert result.scalar_one() == 1

    finally:
        await cleanup_chat_test_data(
            [user_id, other_user_id],
            chat_id,
        )


@pytest.mark.asyncio
async def test_message_is_not_saved_after_consent_revocation():
    user_id, chat_id, message_id = generate_test_ids()

    consent_service = ConsentService()
    message_service = MessageService(consent_service)

    try:
        await consent_service.set_consent(
            user_vk_id=user_id,
            chat_peer_id=chat_id,
            is_allowed=True,
        )

        await consent_service.revoke_consent(
            user_vk_id=user_id,
            chat_peer_id=chat_id,
        )

        saved = await message_service.save_message(
            vk_message_id=None,
            conversation_message_id=message_id,
            chat_peer_id=chat_id,
            sender_vk_id=user_id,
            text="Сообщение после отзыва согласия",
            sent_at=datetime.now(UTC),
        )

        assert saved is False

    finally:
        await cleanup_chat_test_data([user_id], chat_id)
