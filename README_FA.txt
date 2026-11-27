ممبرلند (Memberland) — ربات دوزبانه‌ی تبادل تسک تلگرام — راهنمای فارسی
══════════════════════════════════════════════════════════════════════

چطور کار می‌کند؟
- کاربر با انجام تسک «استارز» می‌گیرد (عضویت / واکنش / بازدید) و با استارز، سفارش رشد کانال خودش را ثبت می‌کند.
  هزینه‌ی هر واحد بیشتر از پاداش است؛ پس اقتصاد تورم ندارد.
- عضویت: getChatMember + بازبینی در پایان دوره‌ی معلق (خروج = برگشت استارز + اخطار).
- واکنش: گروه → تأیید فردی؛ کانال → تأیید تجمیعی با افزایش شمارش (هر واحد افزایش حداکثر یک ادعا را تأیید می‌کند).
- بازدید: تأیید زمانی. دعوت: پاداش دومرحله‌ای (ورود + فعال شدن دوست).
- زبان هر کاربر خودش انتخاب می‌کند (پیش‌فرض انگلیسی)؛ اعداد همه‌جا انگلیسی؛ پست‌های عمومی ویترین دوزبانه‌اند (اول فارسی، بعد انگلیسی).

ساختار v65 (بازسازی‌شده) + متن‌های v67 (سبک JFJ)
- قبلاً همه‌ی کد در یک فایل `taskbot.py` (~5500 خط) بود؛ حالا پروژه تخت و شماره‌دار است:
  01-core (پیکربندی/اپ/دیتابیس/تلگرام) → 02-text (ترجمه و متن‌ها) → 03-ui (کیبورد/صفحه) →
  04-users (حساب/دعوت) → 05-campaigns (ویترین) → 06-tasks (ادعا/ری‌اکشن/تسویه) →
  07-order-flow (ویزارد سفارش) → 08-growth (هدیه/گردونه/لیدربرد/لول/برادکست/بازنشر/شغل‌ها) →
  09-admin (پنل داخل ربات و حساب کمکی) → 10-handlers (روتر پیام/کال‌بک) →
  11-miniapp (API مینی‌اپ + فایل HTML) → 12-panel (پنل وب) → 13/14 (webhook و پل userbot).
- `app.py` هر فایل را با جدول `PARTS` و نام مستعار `bot_*` لود می‌کند (اسم فایل‌ها با عدد شروع می‌شود).
- `taskbot.py` فقط یک شیم نازک است تا دستور دیپلوی بدون تغییر بماند.
- مغز پروژه: `PROJECT_GUIDE.md` — نقشه‌ی فایل‌ها، جدول «اگر X خراب بود ← کدام فایل»، سیستم طراحی متن/دکمه و قانون ساخت فایل جدید.

اجرا
- `gunicorn taskbot:app` (بدون تغییر) یا `python app.py`
- متغیرهای اجباری: BOT_TOKEN، BASE_URL، MONGO_URI، ADMIN_IDS، TASKS_CHANNEL، TASKS_CHANNEL_URL
  (برای لینک مستقیم عضویت، BotFather /setcustomurls ممکن است لازم باشد.)
- بدون MONGO_URI، ربات با mongomock اجرا می‌شود و دیتای آن ماندگار نیست (فقط برای تست).

متغیرهای محیطی اختیاری
- اقتصادی: START_POINTS=13، HOLD_HOURS=24، DAILY_TASKS=60، STRIKE_LIMIT=3، MAX_QTY=500، MAX_ACTIVE=10
- دعوت: REF_JOIN_BONUS=2، REF_ACTIVE_BONUS=8، REF_ACTIVE_TASKS=3، REF_DAILY_CAP=20، REF_WELCOME_BONUS=5، REF_HOURLY_MAX=12
- رشد: DAILY_REWARDS="1,1,2,2,3,3,5"، WEEKLY_PRIZES="30,20,10"، GOLDEN_HOUR="" (مثلاً 17-19 UTC)، GOLDEN_MULT=2،
  REMINDERS=1، REMIND_HOURS="5-18"، DAILY_REPORT_HOUR=17، CLAIM_WAIT_SEC=15، CHANNEL_WAIT_SEC=12
- زیرساخت: ADMIN_PANEL_KEY (فعال‌سازی /panel)، ONLINE_WINDOW_SEC=300، REACTION_UPDATE_GRACE=25،
  REACTION_BASELINE_MAX_AGE=900، ADMIN_MONITOR_INTERVAL=60، WEBAPP_INITDATA_MAX_AGE=86400
- حساب کمکی ریکشن (اختیاری): TG_API_ID، TG_API_HASH + تنظیم از /admin › «🤖 حساب کمکی ریکشن» یا /panel
- برند: BRAND_NAME، BRAND_NAME_FA، BRAND_ID (پیش‌فرض: Memberland / ممبرلند / mmberland)
- منوی کنار چت: MENU_BUTTON=commands (پیش‌فرض) | webapp

دستورهای کاربر: /start /app /help /invite (ref) /gift /top /language (lang)
دستورهای ادمین: /admin /stats /users /user ID /events /give ID +/-N /ban ID /unban ID /stop ORDER_ID /reactwatch /broadcast

نکته‌های دیپلوی
- چند worker گانیکورن مشکلی ندارد؛ قفل بین‌پروسه‌ای (take_lock) از اجرای دوباره‌ی شغل‌ها جلوگیری می‌کند.
- پنل وب /panel فقط با ADMIN_PANEL_KEY روشن می‌شود؛ در غیر این صورت پاسخ 503 می‌دهد (رفتار قبلی).
- مینی‌اپ روی /miniapp سرو می‌شود (فایل 11-web-miniapp.html)؛ مسیرهای /api/miniapp/* ثابت‌اند.
