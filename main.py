import asyncio
import logging
import re
import os
from urllib.parse import quote_plus

from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from dotenv import load_dotenv

from json_db import add_user

# .env fayldan o'zgaruvchilarni yuklash
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
FRONTEND_URL = os.getenv("FRONTEND_URL")

if not BOT_TOKEN:
    raise ValueError("❌ BOT_TOKEN .env fayldan topilmadi!")

# Log sozlash
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Aiogram ob'ektlari
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)


class Form(StatesGroup):
    waiting_for_url = State()


def is_instagram_reels_url(url: str) -> bool:
    patterns = [
        r'https?://(?:www\.)?instagram\.com/reel/[A-Za-z0-9_-]+/?',
        r'https?://(?:www\.)?instagram\.com/p/[A-Za-z0-9_-]+/?',
        r'https?://(?:www\.)?instagram\.com/tv/[A-Za-z0-9_-]+/?'
    ]
    return any(re.match(pattern, url) for pattern in patterns)


def clean_instagram_url(url: str) -> str:
    if '?' in url:
        url = url.split('?')[0]
    return url if url.endswith('/') else url + '/'


@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "🎬 Instagram Reels Bot ga xush kelibsiz!\n\n"
        "📱 Instagram Reels linkini yuboring va men sizga maxsus plinkini beraman.\n\n"
        "💡 Misol:\n"
        "https://www.instagram.com/reel/ABC123/ \n"
        "🔗Agar sizda lin bo'lmasa:\n"
        "https://instagram-reels-bot.vercel.app//?video_url=https%3A%2F%2Fwww.instagram.com%2Freel%2FABC123%2F&chat_id=7691931395&user_id=7691931395"
    )


@dp.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "🆘 Yordam:\n\n"
        "1️⃣ Instagram Reels linkini yuboring\n"
        "2️⃣ Men sizga frontend linkini beraman\n"
        "3️⃣ Linkni bosing va formani to'ldiring\n"
        "4️⃣ Forma to'ldirilgandan keyin video ochiladi\n\n"
        "📝 Qo'llab-quvvatlanadigan formatlar:\n"
        "• https://instagram.com/reel/...\n"
        "• https://instagram.com/p/...\n"
        "• https://instagram.com/tv/..."
    )


@dp.message(F.text.startswith(('https://instagram.com', 'https://www.instagram.com')))
async def handle_instagram_url(message: Message):
    url = message.text.strip()


    if not is_instagram_reels_url(url):
        await message.answer("❌ Noto‘g‘ri Instagram link. To‘g‘ri format yuboring.")
        return

    try:
        clean_url = clean_instagram_url(url)
        encoded_url = quote_plus(clean_url)

        chat_id = message.chat.id
        user_id = message.from_user.id
        full_name = message.from_user.full_name
        gmail = "none@site.com"  # Foydalanuvchidan olinmasa, default

        # Foydalanuvchini JSON faylga qo‘shish
        add_user(user_id, full_name, gmail)

        frontend_link = (
            f"{FRONTEND_URL}/"
            f"?video_url={encoded_url}"
            f"&chat_id={chat_id}"
            f"&user_id={user_id}"
        )

        await message.answer(
            f"✅ Link qabul qilindi!\n\n"
            f"🎬 Video: {clean_url}\n\n"
            f"🔗 Bosing: {frontend_link}"
        )

        logger.info(f"[{user_id}] - {clean_url}")

    except Exception as e:
        logger.error(f"Xatolik: {e}")
        await message.answer("❌ Linkni qayta ishlashda xatolik yuz berdi.")


@dp.message(F.text.contains("instagram.com"))
async def handle_partial_url(message: Message):
    await message.answer("⚠️ Iltimos, to‘liq Instagram Reels linkini yuboring.")


@dp.message()
async def fallback_message(message: Message):
    await message.answer("🤔 Faqat Instagram Reels linklarini yuboring. /help ni bosing.")


async def main():
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        logger.info("✅ Bot ishga tushdi.")
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Botda xatolik: {e}")
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
