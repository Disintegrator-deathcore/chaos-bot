from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    false,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from chaos_bot.database.base import Base


class User(Base):
    """Пользователь ВКонтакте."""

    __tablename__ = "users"

    vk_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )


class Chat(Base):
    """Беседа ВКонтакте."""

    __tablename__ = "chats"

    vk_peer_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )


class Consent(Base):
    """Согласие пользователя на обработку данных в беседе."""

    __tablename__ = "consents"

    user_vk_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.vk_id", ondelete="CASCADE"),
        primary_key=True,
    )

    chat_peer_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("chats.vk_peer_id", ondelete="CASCADE"),
        primary_key=True,
    )

    is_allowed: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=false(),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
    
class Message(Base):
    __tablename__ = "messages"

    __table_args__ = (
        UniqueConstraint(
            "chat_peer_id",
            "conversation_message_id",
            name="uq_messages_chat_peer_conversation_message",
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )

    vk_message_id: Mapped[int | None] = mapped_column(
        BigInteger, unique=True, nullable=True
    )

    conversation_message_id: Mapped[int] = mapped_column(
        BigInteger, nullable=False
    )

    chat_peer_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("chats.vk_peer_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    sender_vk_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.vk_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    text: Mapped[str] = mapped_column(nullable=False)

    sent_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )