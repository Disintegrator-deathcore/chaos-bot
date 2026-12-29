
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class IncomingMessage:
    """Универсальное входящее сообщение, не зависящее от платформы."""

    chat_id: str
    sender_id: str
    text: str

    is_group_chat: bool
    is_from_bot: bool

    message_id: str | None = None
