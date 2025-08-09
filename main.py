    import os
    import logging
    from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
    from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters, CallbackQueryHandler

    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

    TOKEN = os.getenv("TOKEN")
    if not TOKEN:
        logger.error("TOKEN env var not set. Set TOKEN in environment variables before running.")
        raise RuntimeError("Missing TOKEN environment variable")

    # simple in-memory language preference and temporary user state
    USER_LANG = {}
    USER_EXPECT = {}  # user_id -> "analyze" or "wallet"

    def kb_for_lang(lang):
        if lang == "fa":
            buttons = [
                [InlineKeyboardButton("🔍 تحلیل توکن", callback_data="analyze")],
                [InlineKeyboardButton("💼 تحلیل پرتفوی", callback_data="wallet")],
                [InlineKeyboardButton("🌐 تغییر زبان / Change Language", callback_data="change_lang")],
            ]
        else:
            buttons = [
                [InlineKeyboardButton("🔍 Token Analysis", callback_data="analyze")],
                [InlineKeyboardButton("💼 Wallet Analysis", callback_data="wallet")],
                [InlineKeyboardButton("🌐 تغییر زبان / Change Language", callback_data="change_lang")],
            ]
        return InlineKeyboardMarkup(buttons)

    async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        lang = USER_LANG.get(user_id, "fa")
        if lang == "fa":
            text = "👋 سلام! خوش اومدی به ربات تحلیل‌گر دکس دانیال.

برای شروع روی دکمه «🔍 تحلیل توکن» بزن یا آدرس/اسم توکن رو ارسال کن."
        else:
            text = "👋 Welcome to Dex Danial token analyzer.

Press 🔍 Token Analysis or send a token address/name to start."
        await update.message.reply_text(text, reply_markup=kb_for_lang(lang))

    async def button_router(update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        await query.answer()
        user_id = query.from_user.id
        lang = USER_LANG.get(user_id, "fa")
        if query.data == "change_lang":
            USER_LANG[user_id] = "en" if lang == "fa" else "fa"
            new_lang = USER_LANG[user_id]
            if new_lang == "fa":
                await query.edit_message_text("زبان به فارسی تغییر کرد.", reply_markup=kb_for_lang("fa"))
            else:
                await query.edit_message_text("Language changed to English.", reply_markup=kb_for_lang("en"))
        elif query.data == "analyze":
            USER_EXPECT[user_id] = "analyze"
            if lang == "fa":
                await query.edit_message_text("🧾 لطفاً آدرس کانترکت یا اسم توکن را ارسال کنید:")
            else:
                await query.edit_message_text("🧾 Please send the token contract address or name:")
        elif query.data == "wallet":
            USER_EXPECT[user_id] = "wallet"
            if lang == "fa":
                await query.edit_message_text("💼 لطفاً آدرس کیف پول (wallet) را ارسال کنید:")
            else:
                await query.edit_message_text("💼 Please send the wallet address:")

    async def analyze_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        text = update.message.text.strip()
        lang = USER_LANG.get(user_id, "fa")
        expect = USER_EXPECT.get(user_id)

        # If user didn't press buttons, allow direct token address
        if not expect:
            # treat as analyze attempt
            expect = "analyze"

        try:
            if expect == "analyze":
                # Placeholder analysis - replace with real API calls
                report = []
                report.append(f"🔍 تحلیل توکن: {text}" if lang=="fa" else f"🔍 Token analysis: {text}")
                report.append("🔐 امنیت قرارداد: 7/10 (placeholder)")
                report.append("📱 سوشال: Twitter 12K, Telegram active (placeholder)")
                report.append("💧 نقدینگی: 45K USDT (placeholder) — قفل: unknown (placeholder)")
                report.append("📊 Order Book: buyer/seller balance — (placeholder)")
                report.append("🐋 هولدرهای برتر: Top 20 checked — (placeholder)")
                report.append("📉 چارت 1h: (placeholder)")
                report.append("🧠 امتیاز کلی: 38 / 60 (placeholder)")
                out = "\n\n".join(report)
                await update.message.reply_text(out)
            elif expect == "wallet":
                await update.message.reply_text("💼 تحلیل پرتفوی برای: {}\n\n(Placeholder) Approx. value: 1,234 USDT\nTokens: ...".format(text))
        except Exception as e:
            logger.exception("Error while processing message")
            await update.message.reply_text("خطا در پردازش. لطفا بعدا تلاش کنید." if USER_LANG.get(user_id,"fa")=="fa" else "Processing error. Please try later.")

        # Clear expectation
        USER_EXPECT.pop(user_id, None)

    async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text("متوجه نشدم. از منوی ربات استفاده کن یا /start رو بزن.")

    def main():
        app = ApplicationBuilder().token(TOKEN).build()
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CallbackQueryHandler(button_router))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, analyze_message))
        app.add_handler(MessageHandler(filters.COMMAND, unknown))
        logger.info("Bot is running...")
        app.run_polling()

    if __name__ == '__main__':
        main()
