
import asyncio

from chaos_bot.core.events import IncomingMessage
from chaos_bot.core.decision_engine import DecisionEngine
from chaos_bot.core.message_processor import MessageProcessor


class FakeResponseHandler:
    """Имитация генератора ответов для тестирования."""

    async def generate(self, message: IncomingMessage) -> str:
        return "Тестовый ответ"


def test_processor_sends_response() -> None:
    processor = MessageProcessor(
        decision_engine=DecisionEngine(),
        response_handler=FakeResponseHandler(),
    )

    message = IncomingMessage(
        chat_id="2000000001",
        sender_id="123",
        text="Привет!",
        is_group_chat=True,
        is_from_bot=False,
    )

    sent_messages: list[str] = []

    async def reply(text: str) -> None:
        sent_messages.append(text)

    asyncio.run(processor.process(message, reply))

    assert sent_messages == ["Тестовый ответ"]


def test_processor_does_not_reply_to_empty_message() -> None:
    processor = MessageProcessor(
        decision_engine=DecisionEngine(),
        response_handler=FakeResponseHandler(),
    )

    message = IncomingMessage(
        chat_id="2000000001",
        sender_id="123",
        text="   ",
        is_group_chat=True,
        is_from_bot=False,
    )

    sent_messages: list[str] = []

    async def reply(text: str) -> None:
        sent_messages.append(text)

    asyncio.run(processor.process(message, reply))

    assert sent_messages == []
