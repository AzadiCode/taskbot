# -*- coding: utf-8 -*-
"""
Memberland (ممبرلند) — ربات دوزبانه‌ی تبادل تسک تلگرام (عضویت / واکنش / بازدید)
Memberland (ممبرلند) — bilingual (English / Persian) Telegram task-exchange bot

Stack : Flask + MongoDB (pymongo) + Webhook — چندفایله (شماره‌دار) + مینی‌اپ
Run   : gunicorn taskbot:app
Deps  : flask pymongo requests gunicorn  (mongomock فقط برای اجرای آزمایشی بدون MongoDB)

مدل کار / How it works
- کاربر با انجام تسک «کوین» می‌گیرد و با کوین، سفارش خودش را ثبت می‌کند (هزینه‌ی ثبت > پاداش؛ اقتصاد تورم نمی‌کند).
- عضویت  : getChatMember (ربات باید ادمین مقصد باشد) + بازبینی در پایان دوره‌ی معلق (خروج = برگشت کوین + اخطار)
- واکنش  : گروه → تأیید فردی با message_reaction | کانال → تأیید تجمیعی با message_reaction_count
           (هر واحد افزایش شمارش حداکثر یک ادعا را تأیید می‌کند؛ هویت واکنش‌دهنده اثبات نمی‌شود)
- بازدید  : فقط تأیید زمانی (با Bot API قابل راستی‌آزمایی نیست) → پاداش کم
- دعوت    : پاداش دومرحله‌ای (ورود دوست + فعال‌شدن دوست) با لینک start=ref_<uid>

زبان / Language
- هر کاربر زبان خودش را انتخاب می‌کند (English / فارسی)؛ پیش‌فرض: انگلیسی.
- پست‌های عمومی ویترین همیشه دوزبانه‌اند: ابتدا انگلیسی، سپس فارسی.
- اعداد در همه‌ی متن‌ها انگلیسی (0-9) هستند.

متغیرهای محیطی / Environment
BOT_TOKEN, BASE_URL, MONGO_URI, SECRET_KEY, ADMIN_IDS, TASKS_CHANNEL, TASKS_CHANNEL_URL (BotFather /setcustomurls may be needed for direct member redirect)
START_POINTS, HOLD_HOURS, DAILY_TASKS, STRIKE_LIMIT, REF_JOIN_BONUS, REF_ACTIVE_BONUS,
REF_ACTIVE_TASKS, REF_DAILY_CAP, MAX_QTY, MAX_ACTIVE, REACTION_UPDATE_GRACE,
REACTION_BASELINE_MAX_AGE, ADMIN_MONITOR_INTERVAL,
ADMIN_PANEL_KEY (enables /panel), ONLINE_WINDOW_SEC

Growth engine (v52) — optional env / متغیرهای اختیاری رشد:
DAILY_REWARDS="1,1,2,2,3,3,5"  WEEKLY_PRIZES="30,20,10"  REF_WELCOME_BONUS=5  REF_HOURLY_MAX=12
GOLDEN_HOUR="17-19" (UTC, خالی = غیرفعال)  GOLDEN_MULT=2  REMINDERS=1  REMIND_HOURS="5-18" (UTC)  DAILY_REPORT_HOUR=17

نقطه‌ی ورود (gunicorn taskbot:app) — کد ربات در فایل‌های شماره‌دار NN-دسته-نام.py همین پوشه است؛ راهنما: PROJECT_GUIDE.md
Entry point. The bot code lives in the numbered files NN-category-name.py next to this file.

هر فایل شماره‌دار با exec داخل همین ماژول اجرا می‌شود؛ پس همه‌ی فایل‌ها یک namespace مشترک دارند (دقیقاً مثل زمان تک‌فایل بودن)
و import بین‌فایلی لازم نیست. ترتیب PARTS فقط برای کدی مهم است که هنگام بالا آمدن اجرا می‌شود (ثابت‌ها، S.update، create_index).
فایل جدید؟ بساز (مثلاً 04-tasks-نام.py) و یک خط به PARTS اضافه کن.
"""
import os

_HERE = os.path.dirname(os.path.abspath(__file__))

PARTS = (
    "01-core-config.py",
    "01-core-telegram.py",
    "01-core-db.py",
    "02-text-engine.py",
    "02-text-buttons.py",
    "02-text-menu.py",
    "02-text-tasks.py",
    "02-text-campaigns.py",
    "02-text-listing.py",
    "02-text-growth.py",
    "02-text-admin.py",
    "03-ui-menus.py",
    "04-tasks-claim.py",
    "04-tasks-reaction-count.py",
    "04-tasks-reaction-live.py",
    "04-tasks-payout.py",
    "05-campaigns-showcase.py",
    "05-campaigns-admin-watch.py",
    "05-campaigns-create.py",
    "05-campaigns-mine.py",
    "06-growth-config.py",
    "06-growth-helpers.py",
    "06-growth-gift.py",
    "06-growth-wheel.py",
    "06-growth-leaderboard.py",
    "06-growth-achievements.py",
    "06-growth-channel-posts.py",
    "06-growth-reminders.py",
    "06-growth-referrals.py",
    "06-growth-invite.py",
    "07-admin-helper-account.py",
    "07-admin-screens.py",
    "07-admin-commands.py",
    "07-admin-broadcast.py",
    "07-admin-repost.py",
    "08-jobs-background.py",
    "08-router-growth.py",
    "08-router-message.py",
    "08-router-callback.py",
    "08-router-webhook.py",
    "09-miniapp-auth.py",
    "09-miniapp-tasks.py",
    "09-miniapp-campaigns.py",
    "09-miniapp-profile.py",
    "09-miniapp-growth.py",
    "10-panel-admin.py",
    "11-boot-start.py",
)

for _name in PARTS:
    _path = os.path.join(_HERE, _name)
    with open(_path, encoding="utf-8") as _f:
        exec(compile(_f.read(), _path, "exec"), globals())
