# PUBG Mobile Sensitivity Bot
# Kerakli kutubxona: pip install python-telegram-bot --upgrade

import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

# ==========================================================
# 1) BOT TOKEN
# Railway'da bu qiymatni "Variables" bo'limida BOT_TOKEN nomi bilan
# kiritasiz — kodga tokenni yozib qo'yish shart emas (xavfsizroq).
# ==========================================================
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")

if not BOT_TOKEN:
    raise RuntimeError(
        "BOT_TOKEN topilmadi! Railway'da Variables bo'limiga BOT_TOKEN qo'shing."
    )

# ==========================================================
# 2) STREAMERLAR MA'LUMOTLARI
# Har bir streamer uchun:
#   - name: ko'rsatiladigan ism
#   - photo: rasm manzili (local fayl "photos/ism.jpg" YOKI internetdagi rasm URL)
#   - sensitivity: chustvitolnost sozlamalari matni
# Xohlagancha streamer qo'shishingiz mumkin, faqat shu formatda.
# ==========================================================
STREAMERS = {
    "streamer1": {
        "name": "Streamer Bir",
        "photo": "photos/streamer1.jpg",  # yoki "https://..." rasm link
        "sensitivity": (
            "📱 *Kamera sozlamalari*\n"
            "3rd Person: 100\n"
            "TPP Aim: 100\n"
            "FPP: 100\n"
            "3rd Scope: 60\n"
            "1st Scope: 55\n\n"
            "🎯 *ADS sozlamalari*\n"
            "Red Dot, Holo, Iron: 100\n"
            "2x Scope: 55\n"
            "3x Scope: 40\n"
            "4x Scope: 35\n"
            "6x Scope: 20\n"
            "8x Scope: 18\n\n"
            "🔫 *Gyroscope*\n"
            "Hammasi: 200\n\n"
            "DPI: 400"
        ),
    },
    "streamer2": {
        "name": "Streamer Ikki",
        "photo": "photos/streamer2.jpg",
        "sensitivity": (
            "📱 *Kamera sozlamalari*\n"
            "3rd Person: 90\n"
            "TPP Aim: 85\n"
            "FPP: 90\n\n"
            "🎯 *ADS sozlamalari*\n"
            "Red Dot: 90\n"
            "2x: 50\n"
            "4x: 30\n\n"
            "DPI: 350"
        ),
    },
    # Yana streamer qo'shish uchun shu yerga davom ettiring:
    # "streamer3": {
    #     "name": "...",
    #     "photo": "photos/streamer3.jpg",
    #     "sensitivity": "...",
    # },
}


def build_main_menu() -> InlineKeyboardMarkup:
    """Barcha streamerlar ro'yxatidan tugmalar yasaydi (har qatorda 1 tadan)."""
    buttons = [
        [InlineKeyboardButton(data["name"], callback_data=key)]
        for key, data in STREAMERS.items()
    ]
    return InlineKeyboardMarkup(buttons)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "👋 Salom!\n\n"
        "Bu bot orqali mashhur PUBG Mobile streamer va yutuberlarning "
        "chustvitolnost (sensitivity) sozlamalarini ko'rishingiz mumkin.\n\n"
        "Quyidagi ro'yxatdan birortasini tanlang 👇"
    )
    await update.message.reply_text(text, reply_markup=build_main_menu())


async def show_streamer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    key = query.data
    data = STREAMERS.get(key)

    if not data:
        await query.message.reply_text("Ma'lumot topilmadi.")
        return

    caption = f"👤 *{data['name']}*\n\n{data['sensitivity']}"

    # "Orqaga" tugmasi
    back_button = InlineKeyboardMarkup(
        [[InlineKeyboardButton("⬅️ Orqaga", callback_data="back_to_menu")]]
    )

    photo_source = data["photo"]
    try:
        if photo_source.startswith("http"):
            await query.message.reply_photo(
                photo=photo_source, caption=caption,
                parse_mode="Markdown", reply_markup=back_button,
            )
        else:
            with open(photo_source, "rb") as photo_file:
                await query.message.reply_photo(
                    photo=photo_file, caption=caption,
                    parse_mode="Markdown", reply_markup=back_button,
                )
    except FileNotFoundError:
        # Rasm topilmasa, faqat matn yuboradi
        await query.message.reply_text(
            caption, parse_mode="Markdown", reply_markup=back_button
        )


async def back_to_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.message.reply_text(
        "Ro'yxatdan birortasini tanlang 👇", reply_markup=build_main_menu()
    )


def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(back_to_menu, pattern="^back_to_menu$"))
    app.add_handler(CallbackQueryHandler(show_streamer))

    print("Bot ishga tushdi...")
    app.run_polling()


if __name__ == "__main__":
    main()
