from datetime import datetime

from chaos_bot.core.consent_service import ConsentService
from chaos_bot.database.connection import async_session_factory
from chaos_bot.database.repositories import (
    ChatRepository,
    MessageRepository,
    UserRepository,
)


class MessageService:
    """Управляет сохранением сообщений с учётом согласия."""

    def __init__(
        self,
        consent_service: ConsentService,
    ) -> None:
        self.consent_service = consent_service

    async def save_message(
        self,
        vk_message_id: int | None,
        conversation_message_id: int,
        chat_peer_id: int,
        sender_vk_id: int,
        text: str,
        sent_at: datetime,
    ) -> bool:
        """Сохраняет сообщение только при наличии согласия."""

        # Проверяем согласие до сохранения.
        is_allowed = await self.consent_service.is_allowed(
            user_vk_id=sender_vk_id,
            chat_peer_id=chat_peer_id,
        )

        if not is_allowed:
            return False

        async with async_session_factory() as session:
            try:
                users = UserRepository(session)
                chats = ChatRepository(session)
                messages = MessageRepository(session)

                await users.ensure_exists(sender_vk_id)
                await chats.ensure_exists(chat_peer_id)

                saved = await messages.save(
                    vk_message_id=vk_message_id,
                    conversation_message_id=conversation_message_id,
                    chat_peer_id=chat_peer_id,
                    sender_vk_id=sender_vk_id,
                    text=text,
                    sent_at=sent_at,
                )

                await session.commit()

                return saved

            except Exception:
                await session.rollback()
                raise