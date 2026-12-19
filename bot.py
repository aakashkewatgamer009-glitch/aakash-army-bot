import os
import logging
import sqlite3

from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    ChatJoinRequestHandler,
)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = 8535723981

VIP_CHANNEL_LINK = "https://t.me/+g3r0cIwnAYFmNGM1"

JOIN_TEXT = "💎 आपका VIP CHANNEL लिंक नीचे है। JOIN करने के लिए बटन दबाएं।"

db = sqlite3.connect("users.db", check_same_thread=False)

db.execute("""
CREATE TABLE IF NOT EXISTS users (
    uid INTEGER PRIMARY KEY
)
""")
db.commit()

logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

logger = logging.getLogger(__name__)


def save_user(uid):
    db.execute(
        "INSERT OR IGNORE INTO users (uid) VALUES (?)",
        (uid,)
    )
    db.commit()


def vip_button():
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(
            "💎 JOIN VIP CHANNEL 💎",
            url=VIP_CHANNEL_LINK
        )
    ]])


async def start(update, context):
    save_user(update.effective_user.id)

    await update.message.reply_text(
        JOIN_TEXT,
        reply_markup=vip_button()
    )


async def join_request(update, context):
    req = update.chat_join_request

    print("JOIN REQUEST RECEIVED!")

    save_user(req.from_user.id)

    try:
        await context.bot.send_message(
            chat_id=req.user_chat_id,
            text=JOIN_TEXT,
            reply_markup=vip_button()
        )

        logger.info("VIP link sent to %s", req.from_user.id)

    except Exception:
        logger.exception("Could not send VIP link")


async def stats(update, context):
    if update.effective_user.id != ADMIN_ID:
        return

    total = db.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0]

    await update.message.reply_text(
        f"👑 AAKASH ARMY BOT STATS\n\n"
        f"👤 Total Users: {total}"
    )


async def error_handler(update, context):
    logger.exception("Bot error: %s", context.error)


def main():
    if not TOKEN:
        raise SystemExit("BOT_TOKEN environment variable missing!")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stats", stats))

    app.add_handler(
        ChatJoinRequestHandler(join_request)
    )

    app.add_error_handler(error_handler)

    print("AAKASH ARMY PREMIUM BOT IS RUNNING!")

    app.run_polling(
        allowed_updates=[
            "message",
            "chat_join_request"
        ]
    )


if __name__ == "__main__":
    main()