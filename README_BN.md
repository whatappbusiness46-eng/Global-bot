# ZYROX GLOBAL BOT (Starter)

এটি একটি আলাদা Telegram marketing assistant starter project।

## এখন যা কাজ করে
- `/start` দিয়ে bot menu
- বাংলা ও ইংরেজি promotional copy তৈরি
- Facebook, Telegram, Reddit, YouTube, Discord ও TikTok-এর জন্য আলাদা campaign-tagged link
- Admin অনুমোদন থাকলে নিজের Telegram channel-এ একটি পোস্ট পাঠানো
- Optional daily Telegram channel post scheduler (ডিফল্টে বন্ধ)

## যা এখনো স্বয়ংক্রিয় নয়
- Facebook/Instagram/TikTok/YouTube/Reddit-এ সরাসরি পোস্ট
- প্রকৃত AI API-ভিত্তিক লেখা
- country-level visitor analytics
- APK install attribution

এসবের জন্য সংশ্লিষ্ট প্ল্যাটফর্মের official API/OAuth permission এবং website/app analytics integration লাগবে। কোনো password বা session cookie bot-এ দেবেন না।

## সেটআপ
1. Telegram-এ `@BotFather` থেকে নতুন bot তৈরি করে token নিন।
2. নিজের Telegram numeric user ID জানুন (বিশ্বস্ত ID bot বা Telegram tooling দিয়ে)।
3. নিজের channel-এ bot-কে Admin করুন এবং শুধু Post Messages permission দিন।
4. Hosting-এ Environment Variables যোগ করুন:
   - `BOT_TOKEN`
   - `ADMIN_ID`
   - `APP_LINK`
   - `CHANNEL_ID` (ঐচ্ছিক)
   - `AUTO_POST_ENABLED=false` (প্রথমে বন্ধ রাখুন)
5. Render-এ নতুন Background Worker তৈরি করে এই folder-এর files upload/repository connect করুন; `render.yaml` ব্যবহার করতে পারেন।
6. Deploy হলে Telegram-এ bot খুলে `/start` দিন।

## নিরাপত্তা
- Bot token কখনো chat, screenshot, public GitHub repository বা code file-এ প্রকাশ করবেন না।
- প্রথমে `AUTO_POST_ENABLED=false` রাখুন।
- পোস্টের লেখা দেখে নিজে অনুমোদন দিন।
- Free hosting-এ sleep/usage limits থাকতে পারে; সবসময় 24/7 uptime নিশ্চিত নয়।
