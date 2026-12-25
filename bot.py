import os
import logging
from datetime import time
from urllib.parse import urlparse, parse_qsl, urlencode, urlunparse

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("zyrox-global")

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_ID = int(os.getenv("ADMIN_ID", "0") or "0")
APP_NAME = os.getenv("APP_NAME", "ZYROX ARENA")
APP_LINK = os.getenv("APP_LINK", "https://zyroxarena.site.je/?ref=ZY444999").strip()
CHANNEL_ID = os.getenv("CHANNEL_ID", "").strip()
AUTO_POST_ENABLED = os.getenv("AUTO_POST_ENABLED", "false").lower() == "true"
POST_HOUR_UTC = max(0, min(23, int(os.getenv("POST_HOUR_UTC", "12"))))

def ad_text(language="bn"):
    if language == "en":
        return (f"🎮 Discover {APP_NAME}!\nJoin the gaming community and explore tournament updates.\n\n"
                f"Learn more: {APP_LINK}\nPlease review the app details and rules before joining.")
    return (f"🎮 {APP_NAME}-এর সঙ্গে যুক্ত হও!\nগেমিং কমিউনিটির খবর ও টুর্নামেন্ট আপডেট জানতে ভিজিট করো।\n\n"
            f"অ্যাপ সম্পর্কে জানতে: {APP_LINK}\nযোগ দেওয়ার আগে অ্যাপের নিয়ম ও শর্ত পড়ে নাও।")

def campaign_link(source):
    p = urlparse(APP_LINK)
    q = dict(parse_qsl(p.query, keep_blank_values=True))
    q.update({"utm_source": source, "utm_medium": "organic", "utm_campaign": "zyrox_global"})
    return urlunparse(p._replace(query=urlencode(q)))

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keys = [
        [InlineKeyboardButton("✍️ বাংলা বিজ্ঞাপন", callback_data="ad_bn"),
         InlineKeyboardButton("✍️ English Ad", callback_data="ad_en")],
        [InlineKeyboardButton("🔗 Campaign Links", callback_data="links")],
        [InlineKeyboardButton("📢 নিজের Telegram Channel-এ পোস্ট", callback_data="publish")],
        [InlineKeyboardButton("ℹ️ Help", callback_data="help")]
    ]
    await update.message.reply_text(
        "🌍 ZYROX GLOBAL BOT\n\nবিজ্ঞাপন তৈরি, campaign link এবং অনুমোদিত Telegram channel-এ পোস্ট করতে পারি।",
        reply_markup=InlineKeyboardMarkup(keys))

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Access ছাড়া বিজ্ঞাপনের draft ও campaign link তৈরি করা যায়। অন্য platform-এ publish করতে official permission/API access দরকার।")

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.data == "ad_bn":
        await q.message.reply_text(ad_text("bn"))
    elif q.data == "ad_en":
        await q.message.reply_text(ad_text("en"))
    elif q.data == "links":
        sources = ["facebook", "telegram", "reddit", "youtube", "discord", "tiktok"]
        await q.message.reply_text("\n".join([f"{s.title()}: {campaign_link(s)}" for s in sources]),
                                   disable_web_page_preview=True)
    elif q.data == "publish":
        if not ADMIN_ID or q.from_user.id != ADMIN_ID:
            await q.message.reply_text("এই কাজটি শুধু Bot Admin করতে পারবেন।")
            return
        if not CHANNEL_ID:
            await q.message.reply_text("CHANNEL_ID সেট করা নেই। নিজের channel-এ bot-কে Admin করে CHANNEL_ID দিন।")
            return
        try:
            await context.bot.send_message(chat_id=CHANNEL_ID, text=ad_text("bn"))
            await q.message.reply_text("নিজের configured Telegram channel-এ পোস্ট পাঠানো হয়েছে।")
        except Exception:
            log.exception("Channel publish failed")
            await q.message.reply_text("পোস্ট করা যায়নি। Bot admin permission ও CHANNEL_ID পরীক্ষা করুন।")
    elif q.data == "help":
        await q.message.reply_text("অন্য platform-এ পোস্ট করতে তাদের official API permission লাগবে।")

async def scheduled_post(context: ContextTypes.DEFAULT_TYPE):
    if AUTO_POST_ENABLED and CHANNEL_ID:
        try:
            await context.bot.send_message(chat_id=CHANNEL_ID, text=ad_text("bn"))
        except Exception:
            log.exception("Scheduled post failed")

def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable is required")
    external_url = os.getenv("RENDER_EXTERNAL_URL", "").rstrip("/")
    port = int(os.getenv("PORT", "10000"))
    if not external_url:
        raise RuntimeError("RENDER_EXTERNAL_URL missing: deploy this as a Render Web Service")
    path = "telegram-webhook-" + str(ADMIN_ID or "bot")
    webhook_url = f"{external_url}/{path}"

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CallbackQueryHandler(buttons))
    if app.job_queue:
        app.job_queue.run_daily(scheduled_post, time=time(hour=POST_HOUR_UTC, minute=0),
                                name="daily_channel_post")
    log.info("Starting webhook listener on port %s", port)
    app.run_webhook(listen="0.0.0.0", port=port, url_path=path,
                    webhook_url=webhook_url, allowed_updates=Update.ALL_TYPES,
                    drop_pending_updates=True)

if __name__ == "__main__":
    main()
