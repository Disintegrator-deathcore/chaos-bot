
import re
from dataclasses import dataclass

from chaos_bot.core.events import IncomingMessage


@dataclass(frozen=True, slots=True)
class Decision:
    should_respond: bool
    reason: str


class DecisionEngine:
    BOT_NAME_PATTERN = re.compile(
        r"\b(?:бот\w*|хаос\w*)\b",
        re.IGNORECASE,
    )

    def decide(self, message: IncomingMessage) -> Decision:
        if not message.text.strip():
            return Decision(False, "empty_message")

        if message.is_from_bot:
            return Decision(False, "bot_message")

        if not message.is_group_chat:
            return Decision(False, "not_group_chat")

        if not self.BOT_NAME_PATTERN.search(message.text):
            return Decision(False, "not_addressed_to_bot")

        return Decision(True, "bot_mentioned")
