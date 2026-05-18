import asyncio
from aiogram import Bot

BOT_TOKEN = "8735945485:AAEtOwDVws0y5rSa8es-bhqlDjyAIChU14A"

async def main():
    bot = Bot(token=BOT_TOKEN)
    await bot.delete_webhook(drop_pending_updates=True)
    await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
