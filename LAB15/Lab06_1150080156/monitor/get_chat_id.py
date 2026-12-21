import asyncio
from getpass import getpass

from telegram import Bot
from telegram.error import InvalidToken, TelegramError


async def main() -> None:
    token = getpass("Bot token (hidden): ").strip()
    if not token:
        print("[LOI] Token rong")
        return

    bot = Bot(token=token)
    try:
        me = await bot.get_me()
        print(f"Bot: @{me.username}")
        updates = await bot.get_updates(timeout=10)
    except InvalidToken:
        print("[LOI] Token sai")
        return
    except TelegramError as exc:
        print(f"[LOI] {type(exc).__name__}")
        return

    found = False
    for upd in updates:
        msg = upd.effective_message
        chat = upd.effective_chat
        if msg and chat and msg.text and (
            msg.text.startswith("/start") or msg.text.startswith("/id")
        ):
            print(f"Type: {chat.type} | Chat ID: {chat.id}")
            found = True

    if not found:
        print("Chua thay /start hoac /id. Hay gui /start cho bot roi chay lai.")


if __name__ == "__main__":
    asyncio.run(main())
