# ZYROX GLOBAL BOT — Render Web Service

## Render settings
- Service Type: Web Service
- Build Command: `pip install -r requirements.txt`
- Start Command: `python bot.py`
- Python: 3.12.11

## Environment Variables
- `BOT_TOKEN` = BotFather token (গোপন রাখবেন)
- `ADMIN_ID` = আপনার Telegram numeric user ID
- `APP_NAME` = ZYROX ARENA
- `APP_LINK` = https://zyroxarena.site.je/?ref=ZY444999
- `CHANNEL_ID` = @zyroxbd (ঐচ্ছিক; বটকে Channel Admin ও Post Messages permission দিতে হবে)
- `AUTO_POST_ENABLED` = false
- `CAMPAIGN_ENABLED` = true
- `POST_HOUR_UTC` = 12

Render নিজে `PORT` ও `RENDER_EXTERNAL_URL` দেয়।

## ব্যবহার
- `/start` — বট চালু
- `/admin` — Admin Panel
- Campaign ON/OFF
- Auto Post ON/OFF
- বিজ্ঞাপন এডিট ও Preview
- নিজের configured Telegram Channel-এ পোস্ট

## গুরুত্বপূর্ণ সীমাবদ্ধতা
এই সংস্করণ নিজে থেকে ইন্টারনেটের সব Public Group খুঁজে বের করে না এবং অনুমতি ছাড়া গ্রুপে বিজ্ঞাপন পাঠায় না। Telegram-এ কোনো গ্রুপে পোস্ট করতে হলে বটকে সেই গ্রুপে যুক্ত করতে হবে এবং গ্রুপের নিয়ম/অ্যাডমিনের অনুমতি থাকতে হবে। অন্য প্ল্যাটফর্মের জন্য তাদের নিজস্ব অনুমোদিত API/OAuth access প্রয়োজন।

Admin Panel-এর ON/OFF ও বিজ্ঞাপন পরিবর্তন বর্তমানে চলমান প্রক্রিয়ায় কার্যকর; Render-এর সাধারণ ephemeral filesystem/instance restart হলে এই runtime পরিবর্তন reset হতে পারে।

Bot token কখনো GitHub, ZIP, বা chat-এ প্রকাশ করবেন না।
