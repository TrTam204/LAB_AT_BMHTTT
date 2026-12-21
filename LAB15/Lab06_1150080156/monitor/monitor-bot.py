import asyncio
import os
from getpass import getpass

import psutil
from telegram import Bot
from telegram.error import InvalidToken, TelegramError

SLEEP_SECONDS = float(os.environ.get("LAB6_BOT_SLEEP", "60"))


async def main() -> None:
    token = getpass("Bot token (hidden): ").strip()
    chat_id_raw = input("Chat ID: ").strip()
    try:
        chat_id = int(chat_id_raw)
    except ValueError:
        print("[LOI] Chat ID phai la so")
        return

    bot = Bot(token=token)
    for sample in range(1, 4):
        cpu = psutil.cpu_percent(interval=1)
        ram = psutil.virtual_memory().percent
        text = f"Lab 6 | Sample {sample}\nCPU: {cpu:.1f}%\nRAM: {ram:.1f}%"
        try:
            await bot.send_message(chat_id=chat_id, text=text)
            print(f"Sent | Sample {sample} | CPU: {cpu:.1f}% | RAM: {ram:.1f}%")
        except InvalidToken:
            print("[LOI] Token sai")
            return
        except TelegramError as exc:
            print(f"[LOI] {type(exc).__name__}")
            return
        if sample < 3:
            await asyncio.sleep(SLEEP_SECONDS)


if __name__ == "__main__":
    asyncio.run(main())
