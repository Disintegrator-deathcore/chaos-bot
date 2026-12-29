from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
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