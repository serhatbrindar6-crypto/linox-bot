import asyncio
import logging
import sqlite3
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder
from aiogram.types import WebAppInfo

BOT_TOKEN = "8735945485:AAEtOwDVws0y5rSa8es-bhqlDjyAIChU14A"
ADMIN_TELEGRAM_ID = 8735945485
DB_PATH = "/opt/linox_bot/linox_bot.db"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_user_points(user_id):
    with get_db_connection() as conn:
        user = conn.execute("SELECT points FROM users WHERE id = ?", (user_id,)).fetchone()
        return user['points'] if user else 0

def main_menu_keyboard():
    builder = ReplyKeyboardBuilder()
    builder.row(types.KeyboardButton(text="🛍️ فتح المتجر", web_app=WebAppInfo(url="https://uplifted-pruning-many.ngrok-free.dev")))
    builder.row(types.KeyboardButton(text="⭐ نقاطي"), types.KeyboardButton(text="📦 طلباتي"))
    builder.row(types.KeyboardButton(text="📞 الدعم الفني"), types.KeyboardButton(text="⚙️ الإعدادات"))
    return builder.as_markup(resize_keyboard=True)

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    user_id = message.from_user.id
    with get_db_connection() as conn:
        conn.execute("INSERT OR IGNORE INTO users (id, role, language, points) VALUES (?, 'customer', 'ar', 0)", (user_id, 0))
        conn.commit()
    
    await message.answer(
        f"أهلاً بك في **VORA Store** 🌟\n\nيمكنك التسوق مباشرة عبر المتجر أو الاستفسار عن نقاطك وطلباتك عبر الأزرار أدناه.",
        reply_markup=main_menu_keyboard(),
        parse_mode="Markdown"
    )

@dp.message(F.text == "⭐ نقاطي")
async def show_points(message: types.Message):
    points = get_user_points(message.from_user.id)
    await message.answer(f"👤 حسابك: {message.from_user.full_name}\n⭐ رصيد نقاطك: **{points:,}** نقطة\n\nاستمر في التسوق لزيادة نقاطك والحصول على خصومات!")

@dp.message(F.text == "📦 طلباتي")
async def show_orders(message: types.Message):
    await message.answer("ليس لديك طلبات نشطة حالياً. ابدأ التسوق الآن!")

@dp.message(F.text == "📞 الدعم الفني")
async def support(message: types.Message):
    await message.answer("للتواصل مع الدعم الفني أو الإدارة، يرجى مراسلة: @Admin_Username")

async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
