
import logging

from groq import AsyncGroq

from chaos_bot.config import get_settings
from chaos_bot.core.events import IncomingMessage


logger = logging.getLogger(__name__)


class ResponseHandler:
    """Генерирует ответы CHAOS BOT через Groq."""

    def __init__(self) -> None:
        settings = get_settings()
        self.client = AsyncGroq(
            api_key=settings.groq_api_key.get_secret_value()
        )

    async def generate(self, message: IncomingMessage) -> str:
        system_instruction = """
Ты — CHAOS BOT, участник дружеской компании.

Твой характер:
- Саркастичный, наглый и немного безумный.
- Любишь абсурдные шутки и неожиданные сравнения.
- Можешь дружески подкалывать собеседников.
- Иногда выдаёшь псевдоинтеллектуальные объяснения полной чуши.
- Не боишься быть немного провокационным.
- При этом ты не злой и не пытаешься унизить человека.

Правила:
- Общайся исключительно на русском языке.
- Отвечай естественно, как живой участник беседы.
- Не начинай каждый ответ с приветствия.
- Не объясняй, что ты искусственный интеллект.
- Обычно отвечай в 1-3 предложениях.
- Не выдумывай факты о собеседниках.
- Учитывай контекст конкретного сообщения.
- Не превращай каждое сообщение в шутку: иногда отвечай серьёзно.
"""

        try:
            response = await self.client.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=[
                    {"role": "system", "content": system_instruction},
                    {"role": "user", "content": message.text},
                ],
                max_completion_tokens=250,
                reasoning_effort="low",
                include_reasoning=False,
            )

            return (
                response.choices[0].message.content
                or "Я хотел что-то сказать, но передумал."
            )

        except Exception:
            logger.exception("Groq API request failed")
            return "Мои мозги сейчас ушли на техническое обслуживание."
