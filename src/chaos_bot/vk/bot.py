
import logging

import re

from vkbottle import Bot
from vkbottle.bot import Message

from chaos_bot.config import get_settings
from chaos_bot.core.events import IncomingMessage
from chaos_bot.core.decision_engine import DecisionEngine
from chaos_bot.core.message_processor import MessageProcessor
from chaos_bot.core.response_handler import ResponseHandler
from chaos_bot.core.consent_service import ConsentService
from chaos_bot.core.message_service import MessageService


logger = logging.getLogger(__name__)

settings = get_settings()

bot = Bot(
    token=settings.vk_token.get_secret_value()
)

processor = MessageProcessor(
    decision_engine=DecisionEngine(),
    response_handler=ResponseHandler(),
)

consent_service = ConsentService()
message_service = MessageService(consent_service)

def normalize_name(value: str) -> str:
    return value.casefold().replace("ё", "е").strip()


async def find_chat_member(peer_id: int, name: str):
    members = await bot.api.messages.get_conversation_members(
        peer_id=peer_id,
        extended=True,
    )

    profiles = members.profiles or []
    search_name = normalize_name(name)

    matches = [
        profile
        for profile in profiles
        if search_name in normalize_name(
            f"{profile.first_name} {profile.last_name}"
        )
    ]

    return matches


@bot.on.message()
async def handle_message(message: Message) -> None:
    """Обрабатывает входящие сообщения VK."""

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

    # Игнорируем сообщения от сообществ и других ботов.
    if event.is_from_bot:
        return

    # Обрабатываем команды согласия только в групповых беседах.
    if event.is_group_chat:
        command = event.text.strip().casefold()

        if command == "!согласие":
            await consent_service.set_consent(
                user_vk_id=message.from_id,
                chat_peer_id=message.peer_id,
                is_allowed=True,
            )

            await reply(
                "Согласие сохранено. Ты разрешил CHAOS BOT "
                "обрабатывать твои сообщения в этой беседе, "
                "сохранять их и извлекать из них факты, "
                "предпочтения и внутренние шутки для памяти бота. "
                "Пока эта функциональность ещё разрабатывается."
            )
            return

        if command == "!отозвать":
            deleted_count = await consent_service.revoke_consent(
                user_vk_id=message.from_id,
                chat_peer_id=message.peer_id,
            )

            await reply(
                "Согласие отозвано. Дальнейшее сохранение твоих "
                "сообщений прекращено. "
                f"Удалено ранее сохранённых сообщений: {deleted_count}."
            )
            return
        
                # Обработка просьб упомянуть участника беседы.
        tag_match = re.match(
            r"^\s*(?:(?:ботик?|хаос)\s*[,!?:-]?\s*)?"
            r"(?:тегни|позови|упомяни)\s+(.+?)\s*[.!?]*$",
            event.text,
            re.IGNORECASE,
        )

        if tag_match:
            target_name = tag_match.group(1).strip()

            try:
                matches = await find_chat_member(
                    peer_id=message.peer_id,
                    name=target_name,
                )

                if not matches:
                    await reply(
                        f"Не нашёл участника «{target_name}». "
                        "Может, он уже покинул этот цирк?"
                    )
                    return

                if len(matches) > 1:
                    names = [
                        f"{p.first_name} {p.last_name}"
                        for p in matches[:5]
                    ]
                    await reply(
                        "Нашёл несколько кандидатов: "
                        + ", ".join(names)
                        + ". Уточни, кого именно."
                    )
                    return

                person = matches[0]

                await reply(
                    f"По вашему приказу вызываю: "
                    f"[id{person.id}|{person.first_name}]!"
                )
                return

            except Exception:
                logger.exception("Failed to mention chat member")
                await reply(
                    "Не получилось никого позвать. "
                    "VK опять решил испортить вечеринку."
                )
                return
        
        # Не отправляем сообщения в Gemini без согласия участника.
        is_allowed = await consent_service.is_allowed(
            user_vk_id=message.from_id,
            chat_peer_id=message.peer_id,
        )

        if not is_allowed:
            logger.debug(
                "Message ignored: no consent, sender_id=%s",
                message.from_id,
            )
            return
        
        logger.info(
            "Storage check: message_id=%s, conversation_message_id=%s, "
            "peer_id=%s, sender_id=%s, text_length=%s",
            message.id,
            message.conversation_message_id,
            message.peer_id,
            message.from_id,
            len(event.text),
        )

        if event.text.strip() and message.conversation_message_id:
            try:
                saved = await message_service.save_message(
                    vk_message_id=message.id or None,
                    conversation_message_id=message.conversation_message_id,
                    chat_peer_id=message.peer_id,
                    sender_vk_id=message.from_id,
                    text=event.text,
                    sent_at=message.date,
                )

                logger.info(
                    "Storage result: saved=%s, message_id=%s, "
                    "conversation_message_id=%s",
                    saved,
                    message.id,
                    message.conversation_message_id,
                )

            except Exception:
                logger.exception(
                    "Failed to save message: chat_id=%s, sender_id=%s",
                    message.peer_id,
                    message.from_id,
                )

    await processor.process(event, reply)
