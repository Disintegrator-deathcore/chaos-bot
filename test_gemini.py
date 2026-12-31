
import asyncio

from google import genai

from chaos_bot.config import get_settings


async def main() -> None:
    settings = get_settings()

    client = genai.Client(
        api_key=settings.gemini_api_key.get_secret_value()
    )

    print("Отправляю запрос Gemini...")

    response = await client.aio.models.generate_content(
        model="gemini-3.8-flash",
        contents="Придумай одну короткую абсурдную шутку на русском языке.",
    )

    print("\nОтвет Gemini:")
    print(response.text or "Модель вернула пустой ответ.")


if __name__ == "__main__":
    asyncio.run(main())
