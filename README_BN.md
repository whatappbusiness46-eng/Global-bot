# ZYROX GLOBAL BOT — Render Web Service

এই সংস্করণ Telegram webhook ব্যবহার করে এবং Render Web Service-এর জন্য তৈরি।

## Render
- Service Type: Web Service
- Runtime: Python
- Build Command: `pip install -r requirements.txt`
- Start Command: `python bot.py`
- Plan: Free (আপনার অ্যাকাউন্টে Free Web Service উপলভ্য থাকলে)

## Environment Variables
- `BOT_TOKEN` = BotFather token
- `ADMIN_ID` = আপনার Telegram numeric user ID
- `APP_NAME` = ZYROX ARENA
- `APP_LINK` = https://zyroxarena.site.je/?ref=ZY444999
- `AUTO_POST_ENABLED` = false
- `POST_HOUR_UTC` = 12
- `CHANNEL_ID` = ঐচ্ছিক; নিজের channel-এ bot-কে Admin করার পর দিন

`PORT` ও `RENDER_EXTERNAL_URL` Render নিজে সরবরাহ করে। এগুলো manually যোগ করবেন না।

## Deploy
ZIP-এর ফাইলগুলো GitHub repository-র root-এ upload/replace করুন, Render Web Service-এ repository connect করুন, উপরের command ও variables দিন, তারপর deploy করুন।

## সীমাবদ্ধতা ও নিরাপত্তা
- Free Web Service inactivity-তে sleep করতে পারে; জেগে উঠতে দেরি হতে পারে।
- Free tier availability/limits Render বদলাতে পারে।
- অন্য platform-এ post করতে official API/OAuth permission লাগে।
- BotFather token কখনো public GitHub বা chat-এ দেবেন না।
- প্রথমে AUTO_POST_ENABLED=false রাখুন।
