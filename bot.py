import os
import logging
from datetime import time
from urllib.parse import urlparse, parse_qsl, urlencode, urlunparse

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, ContextTypes
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
log = logging.getLogger("zyrox-global")

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_ID = int(os.getenv("ADMIN_ID", "0") or "0")
APP_NAME = os.getenv("APP_NAME", "ZYROX ARENA")
APP_LINK = os.getenv("APP_LINK", "https://zyroxarena.site.je/?ref=ZY444999").strip()
CHANNEL_ID = os.getenv("CHANNEL_ID", "").strip()
POST_HOUR_UTC = int(os.getenv("POST_HOUR_UTC", "12"))
AUTO_POST_ENABLED = os.getenv("AUTO_POST_ENABLED", "false").lower() == "true"

def is_admin(update: Update) -> bool:
    return bool(update.effective_user and ADMIN_ID and update.effective_user.id == ADMIN_ID)

def make_campaign_link(source: str) -> str:
    try:
        p = urlparse(APP_LINK)
        q = dict(parse_qsl(p.query, keep_blank_values=True))
        q["utm_source"] = source.lower().replace(" ", "_")
        q["utm_medium"] = "organic"
        q["utm_campaign"] = "zyrox_global"
        return urlunparse(p._replace(query=urlencode(q)))
    except Exception:
        return APP_LINK

def ad_text(language: str) -> str:
    if language == "en":
        return (
            f"🎮 Discover {APP_NAME}!\n"
            "Join the gaming community, explore tournament updates and stay connected.\n\n"
            f"Learn more: {APP_LINK}\n\n"
            "Please review the app details and rules before joining."
        )
    if language == "bn":
        return (
            f"🎮 {APP_NAME}-এর সঙ্গে যুক্ত হও!\n"
            "গেমিং কমিউনিটির খবর, টুর্নামেন্ট আপডেট এবং নতুন আয়োজন সম্পর্কে জানতে ভিজিট করো।\n\n"
            f"অ্যাপ সম্পর্কে জানতে: {APP_LINK}\n\n"
            "যোগ দেওয়ার আগে অ্যাপের নিয়ম ও শর্ত পড়ে নাও।"
        )
    return (
        f"🎮 {APP_NAME}\n"
        "Gaming community • Tournament updates • Community news\n\n"
        f"Visit: {APP_LINK}\n\n"
        "Check the app details and community rules before joining."
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("✍️ Create Bangla Ad", callback_data="ad_bn"),
         InlineKeyboardButton("✍️ Create English Ad", callback_data="ad_en")],
        [InlineKeyboardButton("🔗 Campaign Links", callback_data="links")],
        [InlineKeyboardButton("📢 Publish to My Telegram Channel", callback_data="publish")],
        [InlineKeyboardButton("ℹ️ What works without access?", callback_data="help")]
    ]
    await update.message.reply_text(
        "🌍 Welcome to ZYROX GLOBAL BOT\\n\\n"
        "আমি বিজ্ঞাপন তৈরি, campaign link এবং নিজের অনুমোদিত Telegram channel-এ পোস্ট করতে সাহায্য করি।\\n"
        "অন্য প্ল্যাটফর্মে পোস্ট করতে তাদের official permission/API connection লাগবে।",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Access ছাড়াই: ad draft, translation-ready copy, campaign link, content plan.\\n\\n"
        "Access/API ছাড়া: অন্যের Facebook/Telegram/Discord account-এ post, private analytics বা account actions করা যাবে না."
    )

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data

    if data.startswith("ad_"):
        lang = data.split("_", 1)[1]
        await q.message.reply_text(ad_text(lang))
    elif data == "links":
        sources = ["facebook", "telegram", "reddit", "youtube", "discord", "tiktok"]
        lines = ["🔗 Campaign links (source tag সহ):"]
        lines += [f"{s.title()}: {make_campaign_link(s)}" for s in sources]
        lines.append("\\nনোট: UTM tag নিজে থেকে install বা registration নিশ্চিতভাবে গণনা করে না। সঠিক হিসাবের জন্য website/app analytics integration লাগবে।")
        await q.message.reply_text("\\n".join(lines), disable_web_page_preview=True)
    elif data == "publish":
        if not (ADMIN_ID and q.from_user and q.from_user.id == ADMIN_ID):
            await q.message.reply_text("এই কাজটি শুধু Bot Admin করতে পারবেন।")
            return
        if not CHANNEL_ID:
            await q.message.reply_text("CHANNEL_ID সেট করা নেই। নিজের Telegram channel-এ bot-কে admin করে CHANNEL_ID environment variable সেট করুন।")
            return
        try:
            await context.bot.send_message(chat_id=CHANNEL_ID, text=ad_text("bn"))
            await q.message.reply_text("নিজের configured Telegram channel-এ পোস্ট পাঠানো হয়েছে।")
        except Exception as e:
            log.exception("Channel publish failed")
            await q.message.reply_text("পোস্ট করা যায়নি। Bot admin permission এবং CHANNEL_ID পরীক্ষা করুন।")
    elif data == "help":
        await help_cmd_from_query(q)

async def help_cmd_from_query(q):
    await q.message.reply_text(
        "Access ছাড়া bot বিজ্ঞাপন ও campaign link বানাতে পারে। "
        "অন্য platform-এ publish করতে official authorization/API connection দরকার।"
    )

async def post_scheduled(context: ContextTypes.DEFAULT_TYPE):
    if not AUTO_POST_ENABLED or not CHANNEL_ID:
        return
    try:
        await context.bot.send_message(chat_id=CHANNEL_ID, text=ad_text("bn"))
    except Exception:
        log.exception("Scheduled channel post failed")

def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable is required")
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CallbackQueryHandler(buttons))
    if app.job_queue:
        app.job_queue.run_daily(
            post_scheduled,
            time=time(hour=max(0, min(23, POST_HOUR_UTC)), minute=0),
            name="daily_channel_post"
        )
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
