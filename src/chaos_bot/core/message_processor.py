
import logging
from collections.abc import Awaitable, Callable
from typing import Protocol

from chaos_bot.core.events import IncomingMessage
from chaos_bot.core.decision_engine import DecisionEngine


logger = logging.getLogger(__name__)

ReplyCallback = Callable[[str], Awaitable[None]]


class ResponseGenerator(Protocol):
    """Интерфейс генератора ответов."""

    async def generate(self, message: IncomingMessage) -> str:
        ...


class MessageProcessor:
    """Координирует обработку входящих сообщений."""

    def __init__(
        self,
        decision_engine: DecisionEngine,
        response_handler: ResponseGenerator,
    ) -> None:
        self.decision_engine = decision_engine
        self.response_handler = response_handler

    async def process(
        self,
        message: IncomingMessage,
        reply: ReplyCallback,
    ) -> None:
        decision = self.decision_engine.decide(message)

        if not decision.should_respond:
            logger.debug(
                "Message ignored: %s",
                decision.reason,
            )
            return

        logger.info(
            "Message accepted: chat_id=%s, sender_id=%s",
            message.chat_id,
            message.sender_id,
        )

        response = await self.response_handler.generate(message)

        await reply(response)

        logger.info(
            "Response sent: chat_id=%s",
            message.chat_id,
        )
