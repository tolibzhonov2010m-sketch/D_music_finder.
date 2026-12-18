
import os
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)

TOKEN = os.getenv("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎵 Привет! Я D Music Finder.\n\n"
        "Напиши название песни или имя исполнителя."
    )

async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text

    await update.message.reply_text("🔎 Ищу музыку...")

    try:
        url = "https://itunes.apple.com/search"
        params = {
            "term": query,
            "media": "music",
            "entity": "song",
            "limit": 5
        }

        data = requests.get(url, params=params, timeout=15).json()
        results = data.get("results", [])

        if not results:
            await update.message.reply_text("😔 Ничего не найдено.")
            return

        for song in results:
            title = song.get("trackName", "Неизвестно")
            artist = song.get("artistName", "Неизвестно")
            preview = song.get("previewUrl")
            link = song.get("trackViewUrl")

            text = f"🎵 {title}\n🎤 {artist}"

            if preview:
                text += "\n\n🎧 Предпрослушивание:"
                await update.message.reply_audio(
                    audio=preview,
                    caption=text
                )
            elif link:
                await update.message.reply_text(
                    text + f"\n\n🔗 {link}"
                )

    except Exception as e:
        await update.message.reply_text(
            "⚠️ Ошибка поиска. Попробуй ещё раз."
        )

async def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, search)
    )

    print("D Music Finder запущен!")
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    await __import__("asyncio").Event().wait()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
