
import logging

from chaos_bot.config import get_settings
from chaos_bot.vk.bot import bot


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(name)s | "
            "%(message)s"
        ),
    )

    settings = get_settings()

    logger = logging.getLogger(__name__)

    logger.info("Starting CHAOS BOT...")
    logger.info("Community ID: %s", settings.vk_group_id)

    bot.run()


if __name__ == "__main__":
    main()
