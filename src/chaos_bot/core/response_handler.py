
from chaos_bot.core.events import IncomingMessage


class ResponseHandler:
    """Подготавливает ответ на сообщение."""

    def generate(self, message: IncomingMessage) -> str:
        # Временный ответ для проверки архитектуры.
        return "Я проснулся. К сожалению, для вас."
