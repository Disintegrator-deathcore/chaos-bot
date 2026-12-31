
from chaos_bot.database.connection import async_session_factory
from chaos_bot.database.repositories import (
    ChatRepository,
    ConsentRepository,
    MessageRepository,
    UserRepository,
)


class ConsentService:
    async def set_consent(
        self,
        user_vk_id: int,
        chat_peer_id: int,
        is_allowed: bool,
    ) -> None:
        async with async_session_factory() as session:
            try:
                users = UserRepository(session)
                chats = ChatRepository(session)
                consents = ConsentRepository(session)

                await users.ensure_exists(user_vk_id)
                await chats.ensure_exists(chat_peer_id)

                await consents.set_consent(
                    user_vk_id=user_vk_id,
                    chat_peer_id=chat_peer_id,
                    is_allowed=is_allowed,
                )

                await session.commit()
            except Exception:
                await session.rollback()
                raise

    async def revoke_consent(
        self,
        user_vk_id: int,
        chat_peer_id: int,
    ) -> int:
        """Отзывает согласие и удаляет сохранённые сообщения пользователя."""

        async with async_session_factory() as session:
            try:
                users = UserRepository(session)
                chats = ChatRepository(session)
                consents = ConsentRepository(session)
                messages = MessageRepository(session)

                await users.ensure_exists(user_vk_id)
                await chats.ensure_exists(chat_peer_id)

                await consents.set_consent(
                    user_vk_id=user_vk_id,
                    chat_peer_id=chat_peer_id,
                    is_allowed=False,
                )

                deleted_count = await messages.delete_by_sender_and_chat(
                    sender_vk_id=user_vk_id,
                    chat_peer_id=chat_peer_id,
                )

                await session.commit()
                return deleted_count

            except Exception:
                await session.rollback()
                raise

    async def is_allowed(
        self,
        user_vk_id: int,
        chat_peer_id: int,
    ) -> bool:
        async with async_session_factory() as session:
            consents = ConsentRepository(session)
            return await consents.is_allowed(
                user_vk_id=user_vk_id,
                chat_peer_id=chat_peer_id,
            )
