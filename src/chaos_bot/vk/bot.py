from vkbottle import Bot

from chaos_bot.config import get_settings


settings = get_settings()

bot = Bot(token=settings.vk_token.get_secret_value())



import logging

from vkbottle import Bot
from vkbottle.bot import Message

from chaos_bot.config import get_settings
from chaos_bot.core.events import IncomingMessage
from chaos_bot.core.decision_engine import DecisionEngine
from chaos_bot.core.response_handler import ResponseHandler
from chaos_bot.core.message_processor import MessageProcessor


logger = logging.getLogger(__name__)

settings = get_settings()

bot = Bot(
    token=settings.vk_token.get_secret_value()
)

processor = MessageProcessor(
    decision_engine=DecisionEngine(),
    response_handler=ResponseHandler(),
)


@bot.on.message()
async def handle_message(message: Message) -> None:
    """Преобразует событие VK в универсальное сообщение."""

    event = IncomingMessage(
        chat_id=str(message.peer_id),
        sender_id=str(message.from_id),
        text=message.text or "",
        is_group_chat=message.peer_id >= 2_000_000_000,
        is_from_bot=message.from_id < 0,
        message_id=str(message.id) if message.id else None,
    )

    async def reply(text: str) -> None:
        await message.answer(text)

    await processor.process(event, reply)
