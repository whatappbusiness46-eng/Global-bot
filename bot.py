import os
import logging
from datetime import time
from urllib.parse import urlparse, parse_qsl, urlencode, urlunparse

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, ContextTypes,
    MessageHandler, filters,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("zyrox-global")

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_ID = int(os.getenv("ADMIN_ID", "0") or "0")
APP_NAME = os.getenv("APP_NAME", "ZYROX ARENA").strip()
APP_LINK = os.getenv("APP_LINK", "https://zyroxarena.site.je/?ref=ZY444999").strip()
CHANNEL_ID = os.getenv("CHANNEL_ID", "").strip()
AUTO_POST_ENABLED = os.getenv("AUTO_POST_ENABLED", "false").lower() == "true"
CAMPAIGN_ENABLED = os.getenv("CAMPAIGN_ENABLED", "true").lower() == "true"
POST_HOUR_UTC = max(0, min(23, int(os.getenv("POST_HOUR_UTC", "12"))))

# Runtime-editable values. On a free Render service, local changes may reset on restart/redeploy.
CUSTOM_AD = ""


def is_admin(user_id: int) -> bool:
    return bool(ADMIN_ID and user_id == ADMIN_ID)


def ad_text(language="bn"):
    if CUSTOM_AD:
        return CUSTOM_AD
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


def admin_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📢 Campaign ON/OFF", callback_data="toggle_campaign")],
        [InlineKeyboardButton("⏰ Auto Post ON/OFF", callback_data="toggle_auto")],
        [InlineKeyboardButton("✏️ বিজ্ঞাপন এডিট", callback_data="edit_ad")],
        [InlineKeyboardButton("👁️ বিজ্ঞাপন Preview", callback_data="preview_ad")],
        [InlineKeyboardButton("📤 নিজের Channel-এ পোস্ট", callback_data="publish")],
        [InlineKeyboardButton("🔗 Campaign Links", callback_data="links")],
    ])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keys = [
        [InlineKeyboardButton("✍️ বাংলা বিজ্ঞাপন", callback_data="ad_bn"),
         InlineKeyboardButton("✍️ English Ad", callback_data="ad_en")],
        [InlineKeyboardButton("🔗 Campaign Links", callback_data="links")],
        [InlineKeyboardButton("⚙️ Admin Panel", callback_data="admin")],
        [InlineKeyboardButton("ℹ️ Help", callback_data="help")],
    ]
    await update.message.reply_text(
        "🌍 ZYROX GLOBAL BOT\n\nবিজ্ঞাপন তৈরি ও অনুমোদিত জায়গায় প্রচারের জন্য ব্যবহার করুন।",
        reply_markup=InlineKeyboardMarkup(keys))


async def admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("এই প্যানেল শুধু Admin-এর জন্য।")
        return
    await update.message.reply_text("⚙️ ZYROX GLOBAL BOT — Admin Panel", reply_markup=admin_keyboard())


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Commands: /start, /admin\n\nঅন্য গ্রুপে পোস্ট করতে হলে গ্রুপের নিয়ম ও অ্যাডমিনের অনুমতি থাকতে হবে এবং বটকে সেখানে পোস্ট করার অনুমতি দিতে হবে।")


async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global AUTO_POST_ENABLED, CAMPAIGN_ENABLED
    q = update.callback_query
    await q.answer()
    data = q.data

    if data == "ad_bn":
        await q.message.reply_text(ad_text("bn"))
    elif data == "ad_en":
        await q.message.reply_text(ad_text("en"))
    elif data == "links":
        sources = ["facebook", "telegram", "reddit", "youtube", "discord", "tiktok"]
        await q.message.reply_text("\n".join(f"{s.title()}: {campaign_link(s)}" for s in sources),
                                   disable_web_page_preview=True)
    elif data == "help":
        await q.message.reply_text("Admin হলে /admin লিখে নিয়ন্ত্রণ প্যানেল খুলুন।")
    elif data == "admin":
        if not is_admin(q.from_user.id):
            await q.message.reply_text("এই প্যানেল শুধু Admin-এর জন্য।")
            return
        await q.message.reply_text("⚙️ Admin Panel", reply_markup=admin_keyboard())
    elif data in ("toggle_campaign", "toggle_auto", "edit_ad", "preview_ad", "publish"):
        if not is_admin(q.from_user.id):
            await q.message.reply_text("এই কাজটি শুধু Admin করতে পারবেন।")
            return
        if data == "toggle_campaign":
            CAMPAIGN_ENABLED = not CAMPAIGN_ENABLED
            await q.message.reply_text(f"Campaign: {'ON ✅' if CAMPAIGN_ENABLED else 'OFF ⛔'}",
                                       reply_markup=admin_keyboard())
        elif data == "toggle_auto":
            AUTO_POST_ENABLED = not AUTO_POST_ENABLED
            await q.message.reply_text(f"Auto Post: {'ON ✅' if AUTO_POST_ENABLED else 'OFF ⛔'}",
                                       reply_markup=admin_keyboard())
        elif data == "edit_ad":
            context.user_data["awaiting_ad"] = True
            await q.message.reply_text("নতুন বিজ্ঞাপনের সম্পূর্ণ লেখা এক মেসেজে পাঠাও।")
        elif data == "preview_ad":
            await q.message.reply_text(ad_text("bn"))
        elif data == "publish":
            if not CAMPAIGN_ENABLED:
                await q.message.reply_text("Campaign OFF আছে। আগে Campaign ON করো।")
            elif not CHANNEL_ID:
                await q.message.reply_text("CHANNEL_ID সেট করা নেই। Render Environment-এ @তোমারChannelUsername দাও।")
            else:
                try:
                    await context.bot.send_message(chat_id=CHANNEL_ID, text=ad_text("bn"))
                    await q.message.reply_text("তোমার configured Telegram Channel-এ পোস্ট হয়েছে।")
                except Exception:
                    log.exception("Channel publish failed")
                    await q.message.reply_text("পোস্ট হয়নি। Bot admin permission ও CHANNEL_ID পরীক্ষা করো।")


async def receive_admin_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global CUSTOM_AD
    if context.user_data.get("awaiting_ad"):
        if not is_admin(update.effective_user.id):
            context.user_data.pop("awaiting_ad", None)
            return
        text = (update.message.text or "").strip()
        if not text:
            await update.message.reply_text("বিজ্ঞাপনের লেখা খালি রাখা যাবে না। আবার পাঠাও।")
            return
        if len(text) > 3500:
            await update.message.reply_text("বিজ্ঞাপনটি ৩৫০০ অক্ষরের মধ্যে রাখো।")
            return
        CUSTOM_AD = text
        context.user_data.pop("awaiting_ad", None)
        await update.message.reply_text("✅ বিজ্ঞাপন আপডেট হয়েছে। /admin থেকে Preview বা Publish করো।")


async def scheduled_post(context: ContextTypes.DEFAULT_TYPE):
    if not (AUTO_POST_ENABLED and CAMPAIGN_ENABLED and CHANNEL_ID):
        return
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
    app.add_handler(CommandHandler("admin", admin_cmd))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, receive_admin_text))
    if app.job_queue:
        app.job_queue.run_daily(scheduled_post, time=time(hour=POST_HOUR_UTC, minute=0),
                                name="daily_channel_post")
    log.info("Starting webhook listener on port %s", port)
    app.run_webhook(listen="0.0.0.0", port=port, url_path=path,
                    webhook_url=webhook_url, allowed_updates=Update.ALL_TYPES,
                    drop_pending_updates=True)


if __name__ == "__main__":
    main()
