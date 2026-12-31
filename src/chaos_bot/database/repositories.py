from sqlalchemy import delete, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from chaos_bot.database.models import Chat, Consent, User
from datetime import datetime

from chaos_bot.database.models import Message


class UserRepository:
    """Операции с пользователями."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def ensure_exists(self, vk_id: int) -> None:
        """Создаёт пользователя, если он ещё не зарегистрирован."""

        statement = (
            insert(User)
            .values(vk_id=vk_id)
            .on_conflict_do_nothing(
                index_elements=[User.vk_id]
            )
        )

        await self.session.execute(statement)


class ChatRepository:
    """Операции с беседами."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def ensure_exists(self, peer_id: int) -> None:
        """Создаёт беседу, если она ещё не зарегистрирована."""

        statement = (
            insert(Chat)
            .values(vk_peer_id=peer_id)
            .on_conflict_do_nothing(
                index_elements=[Chat.vk_peer_id]
            )
        )

        await self.session.execute(statement)


class ConsentRepository:
    """Операции с согласиями участников."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def is_allowed(
        self,
        user_vk_id: int,
        chat_peer_id: int,
    ) -> bool:
        """Проверяет, разрешил ли пользователь обработку данных."""

        statement = select(Consent.is_allowed).where(
            Consent.user_vk_id == user_vk_id,
            Consent.chat_peer_id == chat_peer_id,
        )

        result = await self.session.execute(statement)
        consent = result.scalar_one_or_none()

        # Отсутствие записи означает отсутствие согласия.
        return consent is True

    async def set_consent(
        self,
        user_vk_id: int,
        chat_peer_id: int,
        is_allowed: bool,
    ) -> None:
        """Создаёт или обновляет согласие пользователя."""

        statement = insert(Consent).values(
            user_vk_id=user_vk_id,
            chat_peer_id=chat_peer_id,
            is_allowed=is_allowed,
        )

        statement = statement.on_conflict_do_update(
            index_elements=[
                Consent.user_vk_id,
                Consent.chat_peer_id,
            ],
            set_={
                "is_allowed": is_allowed,
                "updated_at": func.now(),
            },
        )

        await self.session.execute(statement)

class MessageRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def save(
        self,
        vk_message_id: int | None,
        conversation_message_id: int,
        chat_peer_id: int,
        sender_vk_id: int,
        text: str,
        sent_at: datetime,
    ) -> bool:
        statement = (
            insert(Message)
            .values(
                vk_message_id=vk_message_id,
                conversation_message_id=conversation_message_id,
                chat_peer_id=chat_peer_id,
                sender_vk_id=sender_vk_id,
                text=text,
                sent_at=sent_at,
            )
            .on_conflict_do_nothing(
                constraint="uq_messages_chat_peer_conversation_message"
            )
            .returning(Message.id)
        )

        result = await self.session.execute(statement)
        return result.scalar_one_or_none() is not None
    
    async def delete_by_sender_and_chat(
        self,
        sender_vk_id: int,
        chat_peer_id: int,
    ) -> int:
        """Удаляет сообщения пользователя из конкретной беседы."""

        statement = (
            delete(Message)
            .where(
                Message.sender_vk_id == sender_vk_id,
                Message.chat_peer_id == chat_peer_id,
            )
            .returning(Message.id)
        )

        result = await self.session.execute(statement)
        deleted_ids = result.scalars().all()

        return len(deleted_ids)