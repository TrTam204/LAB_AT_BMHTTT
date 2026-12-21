import asyncio
from getpass import getpass

from telegram import Bot
from telegram.error import InvalidToken, TelegramError


async def main() -> None:
    token = getpass("Bot token (hidden): ").strip()
    chat_id_raw = input("Chat ID: ").strip()
    try:
        chat_id = int(chat_id_raw)
    except ValueError:
        print("[LOI] Chat ID phai la so")
        return

    bot = Bot(token=token)
    try:
        await bot.send_message(chat_id=chat_id, text="Lab 6 | Tin nhan thu nghiem")
        print("Sent: Lab 6 | Tin nhan thu nghiem")
    except InvalidToken:
        print("[LOI] Token sai")
    except TelegramError as exc:
        print(f"[LOI] {type(exc).__name__}")


if __name__ == "__main__":
    asyncio.run(main())
