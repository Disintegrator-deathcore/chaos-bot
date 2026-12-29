
import pytest

from chaos_bot.core.events import IncomingMessage
from chaos_bot.core.decision_engine import DecisionEngine


@pytest.fixture
def engine() -> DecisionEngine:
    return DecisionEngine()


def test_accepts_group_message(engine: DecisionEngine) -> None:
    message = IncomingMessage(
        chat_id="2000000001",
        sender_id="123",
        text="Привет!",
        is_group_chat=True,
        is_from_bot=False,
    )

    decision = engine.decide(message)

    assert decision.should_respond is True
    assert decision.reason == "message_accepted"


def test_ignores_empty_message(engine: DecisionEngine) -> None:
    message = IncomingMessage(
        chat_id="2000000001",
        sender_id="123",
        text="   ",
        is_group_chat=True,
        is_from_bot=False,
    )

    decision = engine.decide(message)

    assert decision.should_respond is False
    assert decision.reason == "empty_message"


def test_ignores_bot_message(engine: DecisionEngine) -> None:
    message = IncomingMessage(
        chat_id="2000000001",
        sender_id="-123",
        text="Сообщение от бота",
        is_group_chat=True,
        is_from_bot=True,
    )

    decision = engine.decide(message)

    assert decision.should_respond is False
    assert decision.reason == "bot_message"


def test_ignores_private_message(engine: DecisionEngine) -> None:
    message = IncomingMessage(
        chat_id="123",
        sender_id="456",
        text="Привет!",
        is_group_chat=False,
        is_from_bot=False,
    )

    decision = engine.decide(message)

    assert decision.should_respond is False
    assert decision.reason == "not_group_chat"
