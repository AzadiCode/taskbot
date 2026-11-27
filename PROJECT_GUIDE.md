# PROJECT_GUIDE — Memberland (ممبرلند) · v67

این فایل «مغز پروژه» است. قبل از هر تغییری اول همین‌جا را بخوان تا بدون باز کردن کل کدها، مستقیم بروی سراغ فایل درست.
الگوی ساختار: پوشه‌ی تخت، نام فایل‌ها `شماره-دسته-نام.py`، نقطه‌ی ورود `app.py` با جدول `PARTS`.

---

## ۱) قوانین کار برای ایجنت بعدی

1. اول این فایل را کامل بخوان؛ بعد فقط فایل‌های مربوط به کار خودت را باز کن.
2. برای پیدا کردن کد، `grep` بزن (مثلاً `grep -n "def on_claim" *.py`) — کل فایل‌ها را نخوان.
3. اسم فایل‌ها با عدد شروع می‌شود؛ `import` معمولی کار نمی‌کند. همه‌چیز از جدول `PARTS` در `app.py` با نام مستعار `bot_*` لود می‌شود.
4. **ترتیب مهم است:** هر فایل فقط از فایل‌های بالاتر (عدد کوچک‌تر) import می‌کند. اگر تابعی از فایل پایین‌تر لازم شد، import را داخل خود تابع بگذار (الگوی موجود: `from bot_x import y    # late binding`). این الگو فقط برای وابستگی‌های واقعاً چرخه‌ای است؛ الگوی سالم همان import بالای فایل است.
5. بعد از هر تغییر، بخش ۷ (تست‌ها) را اجرا کن و اگر جدول‌های این فایل تغییر کرد، همین فایل را به‌روز کن.
6. بعد از هر تغییر، یک خط در `CHANGES_FA.txt` بنویس.

### خطوط قرمز (نقشان یعنی خرابی دیپلوی/دیتا)
- `callback_data`ها (رشته‌ی دوم `B(...)`) هرگز تغییر نکنند — دکمه‌های پیام‌های قدیمی چت‌ها به آن‌ها وابسته‌اند.
- کلیدهای دیکشنری `S` حذف/تغییر نام نشوند؛ فقط مقدارشان عوض می‌شود یا کلید جدید اضافه می‌شود.
- نام کالکشن‌ها و فیلدهای Mongo، مسیرهای Flask و پاسخ JSON مینی‌اپ، نام/پیش‌فرض envها ثابت‌اند.
- دکمه‌ها شیشه‌ای (inline) می‌مانند؛ به reply keyboard تبدیل نشوند.
- اعداد در متن‌ها انگلیسی (0-9)؛ پست‌های عمومی دوزبانه (اول فارسی، بعد انگلیسی در نقل‌قول جمع‌شونده)؛ پیش‌فرض زبان انگلیسی.
- دستور دیپلوی `gunicorn taskbot:app` باید همیشه کار کند (`taskbot.py` فقط شیم است).

---

## ۲) نقشه‌ی فایل‌ها (PARTS به ترتیب لود)

| فایل | مستعار | مسئولیت | چیزهای کلیدی |
|---|---|---|---|
| `01-core-config.py` | bot_core_config | envها، ثابت‌های اقتصادی، `TYPES`، فرمت زمان/عدد، `VERSION` | `BOT_TOKEN`, `START_POINTS`, `HOLD_HOURS`, `TYPES`, `fmt_secs`, `fmt_win`, `VERSION` |
| `01-core-app.py` | bot_core_app | ساخت Flask app و logger | `app`, `log` |
| `01-core-db.py` | bot_core_db | اتصال Mongo/mongomock، ایندکس‌ها، کمک‌تابع‌های دیتابیس، شمارنده‌های اتمیک، قفل بین‌worker | `db`, `ledger`, `track_user_event`, `counter_take/get`, `take_lock/release_lock`, `day` |
| `01-core-telegram.py` | bot_core_tg | لایه‌ی تلگرام: API، دکمه‌سازها، عضویت/ادمین، دیپ‌لینک‌ها، کش `_me` | `tg`, `B/U/W`, `send/view/ans`, `member_ok`, `bot_admin_status`, `resolve_chat`, `bot_deep_link`, `ref_link`, `post_key`, `_me` |
| `02-text-i18n.py` | bot_text_i18n | موتور ترجمه + رجیستری واحد `S` + `LANG_PICK` + `admin_text` | `t`, `tb`, `tn`, `H`, `K`, `_rtl`, `notify`, `S`, `register_strings` |
| `02-text-str-buttons.py` | bot_text_buttons | برچسب دکمه‌ها (`b_*`, `type_btn`) | — |
| `02-text-str-screens.py` | bot_text_screens | منو/حساب/راهنما/کسب/دعوت + برچسب‌های نوع/وضعیت + `share_text`, `r_*` | — |
| `02-text-str-tasks.py` | bot_text_tasks | جریان ادعای تسک، نوار پیشرفت ریکشن زنده | — |
| `02-text-str-errors.py` | bot_text_errors | خطاها و هشدارها (`e_*`, `a_*`) | — |
| `02-text-str-order.py` | bot_text_order | ویزارد ثبت سفارش + سفارش‌های من + لغو | — |
| `02-text-str-showcase.py` | bot_text_showcase | پست ویترین، دستورالعمل‌ها، پایش واکنش، اعلان مالک | — |
| `02-text-str-growth.py` | bot_text_growth | هدیه/گردونه/لیدربرد/لول/دستاورد/یادآور/بازنشر (`g_*`, `rp_notice`) | — |
| `02-text-str-admin.py` | bot_text_admin | متن‌های ادمین (`ad_*`) | — |
| `03-ui-keyboards.py` | bot_ui_keyboards | کیبوردهای شیشه‌ای | `main_kb`, `account_kb`, `campaigns_kb`, `cancel_kb`, `lang_kb`, `window_kb`, `gift_kb`, `order_button_row`, `next_kb` |
| `03-ui-screens.py` | bot_ui_screens | متن‌ساز صفحه‌ها + نوار پیشرفت + پاک‌سازی توضیح | `bar`, `clean_desc`, `desc_html`, `menu_text`, `help_text`, `acc_text`, `ref_text`, `ctitle` |
| `04-users-accounts.py` | bot_users_accounts | حساب کاربر: ساخت/موجودی/وضعیت ویزارد | `ensure_user`, `add_points`, `spend`, `user_is_banned`, `set_state` |
| `04-users-referral.py` | bot_users_referral | دعوت دومرحله‌ای + بنر دعوت + `ref_kb` | `ref_register`, `ref_on_task_paid`, `invite_cfg/set`, `invite_send_banner`, `invite_admin_cmd` |
| `05-campaigns-listing.py` | bot_campaigns_listing | ویترین عمومی: متن/کیبورد پست، انتشار/به‌روزرسانی، پایش ادمین | `campaign_listing_text/keyboard`, `publish_campaign`, `refresh_campaign_listing`, `monitor_campaign_admins` |
| `06-tasks-claims.py` | bot_tasks_claims | سمت کاربر: بازکردن تسک، ادعا، grant، ادعای فوری و شمارشی | `on_claim`, `grant`, `channel_count_claim`, `channel_instant_claim`, `open_linked_task`, `latest_post_url` |
| `06-tasks-reactions.py` | bot_tasks_reactions | تأیید واکنش شمارشی، رویدادهای ریکشن، پایش زنده، nudge و درفت‌ها | `on_reaction_count`, `on_reaction`, `consume_credit_for_claim`, `nudge_*`, `live_reaction_posts`, `reaction_watch_text` |
| `06-tasks-settle.py` | bot_tasks_settle | قلب اقتصاد: برگشت/پرداخت/تسویه/tick | `undo`, `pay`, `settle`, `tick` |
| `07-order-flow.py` | bot_order_flow | ویزارد ثبت سفارش (state machine)، سفارش‌های من، لغو، reactcheck | `start_new … confirm_new`, `on_state_text`, `render_my`, `cancel_campaign`, `reactcheck` |
| `08-growth-core.py` | bot_growth_core | پیکربندی رشد از env، `LEVELS/ACH/WHEEL`، هفته، سقف روزانه | `daily_cap`, `level_index`, `wk_add`, `week_id`, `golden_active`, `take_lock` کاربرانش |
| `08-growth-levels.py` | bot_growth_levels | لول/دستاورد/پله‌ها/خط پیشرفت | `check_achievements`, `ach_screen`, `ladder_text`, `progress_line`, `level_view` |
| `08-growth-gift-wheel.py` | bot_growth_fun | هدیه‌ی روزانه + گردونه | `gift_claim`, `gift_reward`, `wheel_spin`, `wheel_screen` |
| `08-growth-channel.py` | bot_growth_channel | پست‌های کانال، گزارش روزانه، ساعت طلایی، یادآورها | `post_to_channel`, `daily_report`, `golden_announce`, `send_reminders` |
| `08-growth-leaderboard.py` | bot_growth_leaderboard | جدول هفتگی و جوایز دوشنبه | `lb_screen`, `weekly_close`, `prize_text` |
| `08-growth-hooks.py` | bot_growth_hooks | قلاب‌های رشد روی پرداخت/منو/حساب | `gamify_on_paid`, `growth_menu_extra`, `growth_acc_extra` |
| `08-growth-broadcast.py` | bot_growth_broadcast | برادکست ادمین + آمار رشد | `admin_bc_*`, `pump_broadcasts`, `growth_stats_text` |
| `08-growth-repost.py` | bot_growth_repost | بازنشر خودکار + اعلان + تنظیمات ادمین | `run_repost`, `repost_tick`, `admin_repost_screen/callback` |
| `08-growth-jobs.py` | bot_growth_jobs | شغل‌های پس‌زمینه و روتر کال‌بک رشد | `growth_tick`, `worker`, `growth_callback` |
| `09-admin-screens.py` | bot_admin_screens | پنل ادمین درون‌رباتی + حساب کمکی (ub_*) + `/admin` | `admin_home/stats/users/…`, `ub_*`, `admin_cmd` |
| `10-handlers-message.py` | bot_handlers_message | روتر پیام (فقط مسیریابی) | `on_message` |
| `10-handlers-callback.py` | bot_handlers_callback | روتر کال‌بک (فقط مسیریابی) | `on_callback` |
| `11-miniapp-api.py` | bot_miniapp_api | اعتبارسنجی initData، payloadها، routeهای پایه | `validate_webapp_init_data`, `miniapp_identity`, `/miniapp` |
| `11-miniapp-tasks.py` | bot_miniapp_tasks | routeهای تسک/سفارش مینی‌اپ + `make_campaign` | `make_campaign`, `miniapp_start_task/claim_task/…` |
| `11-miniapp-growth.py` | bot_miniapp_growth | routeهای رشد مینی‌اپ + بنر دعوت | `miniapp_growth_data`, `miniapp_gift_claim`, `invite_banner_image` |
| `11-web-miniapp.html` | — | مینی‌اپ (فایل ثابت، با route `/miniapp` سرو می‌شود) | — |
| `12-panel-web.py` | bot_panel_web | پنل وب `/panel` + APIهایش | `panel_authorized`, `PANEL_HTML` |
| `13-init-webhook.py` | bot_init_webhook | `/hook`، `/`، `setup()`، `_req`، `HOOK_SECRET` | `hook`, `setup`, `_req` |
| `14-userbot-reader.py` | bot_userbot_reader | پل userbot: `import userbot` + ساخت `UB` + فراخوانی `setup()` | `UB` |
| `userbot.py` | — | حساب کمکی ریکشن (دست‌نخورده؛ فقط خواندن شمارنده‌ها) | `Manager` |
| `app.py` | — | نقطه‌ی ورود: جدول `PARTS` + لودر | `PARTS` |
| `taskbot.py` | — | شیم سازگاری برای `gunicorn taskbot:app` | `from app import app` |

**قانون import:** عدد = ترتیب لود. فقط از بالاتر import کن؛ مورد چرخه‌ای → import داخل تابع (جست‌وجو: `late binding`).
**state مشترک:** `_me` در 01-core-telegram، `db` در 01-core-db، `S` در 02-text-i18n، `_last_admin_check` در 05، `_last` در 06-tasks-settle، `_req` در 13 — هرکدام فقط یک جا تعریف شده‌اند و بقیه import می‌کنند (شیء درجا تغییر می‌کند، rebind ممنوع جز در فایل مالک).

---

## ۳) سناریوها — «اگر X خراب بود / خواستم Y عوض کنم ← کدام فایل»

| سناریو | فایل |
|---|---|
| متن یک دکمه را عوض کنم | `02-text-str-buttons.py` |
| متن منو/حساب/راهنما/دعوت را عوض کنم | `02-text-str-screens.py` (+ در صورت نیاز kwarg در `03-ui-screens.py`) |
| متن/جایگاه خطای یک جریان را عوض کنم | `02-text-str-errors.py` |
| مراحل ثبت سفارش (متن/نشانگر مرحله/پیش‌نمایش هزینه) | `02-text-str-order.py` + منطق در `07-order-flow.py` |
| نمایش پست ویترین کانال (کارت تسک، دکمه‌ها، ترتیب EN/FA) | متن: `02-text-str-showcase.py` · ساخت: `05-campaigns-listing.py` |
| هزینه‌ی ثبت سفارش / پاداش هر نوع | `01-core-config.py` (یا env) |
| پاداش دعوت / سقف‌های رفرال | env در `01-core-config.py` (`REF_*`) · منطق `04-users-referral.py` |
| تأیید ریکشن (شمارشی/فردی) و nudge | `06-tasks-reactions.py` |
| بازبینی hold، برگشت، اخطار، پرداخت | `06-tasks-settle.py` |
| ادعا، نوار پیشرفت، سقف روزانه‌ی تسک | `06-tasks-claims.py` (سقف: `08-growth-core.py` → `daily_cap`) |
| هدیه‌ی روزانه / استریک | `08-growth-gift-wheel.py` (env: `DAILY_REWARDS`, `STREAK_MILESTONES`) |
| گردونه‌ی شانس | `08-growth-gift-wheel.py` (`WHEEL`) |
| جدول هفتگی و جوایز | `08-growth-leaderboard.py` + `08-growth-core.py` (`WEEKLY_PRIZES`) |
| لول و دستاورد | `08-growth-core.py` (جدول‌ها) + `08-growth-levels.py` |
| یادآورها، گزارش روزانه، ساعت طلایی | `08-growth-channel.py` |
| برادکست ادمین | `08-growth-broadcast.py` |
| بازنشر خودکار | `08-growth-repost.py` |
| worker/tick نمی‌دود | `08-growth-jobs.py` + `take_lock` در `01-core-db.py` |
| پنل ادمین داخل ربات / حساب کمکی | `09-admin-screens.py` |
| حساب کمکی (userbot) خراب است | `userbot.py` + پل `14-userbot-reader.py` + صفحات `ub_*` در `09` |
| یک API مینی‌اپ اضافه کنم | `11-miniapp-api.py` یا `11-miniapp-tasks.py`؛ مسیرها + `miniapp.html` (اسم جدید: `11-web-miniapp.html`) |
| پنل وب `/panel` | `12-panel-web.py` (کلید: `ADMIN_PANEL_KEY`) |
| webhook/setup نمی‌دود | `13-init-webhook.py` (+ `14-userbot-reader.py` که `setup()` را صدا می‌زند) |
| برند را عوض کنم | env: `BRAND_NAME/BRAND_NAME_FA/BRAND_ID` — متن‌ها `{brand}` یا متغیر `BRAND*` می‌گیرند؛ هیچ برند ثابتی در متن نیست |
| یک env جدید اضافه کنم | `01-core-config.py`؛ اگر مال رشد است → `08-growth-core.py` |

---

## ۴) سیستم طراحی متن و دکمه (v67 — سبک JFJ)

**قاعده‌ی طلایی (از اسکرین‌شات‌های JFJ):** هر خط حداکثر یک ایموجی معنادار؛ خط‌های بدنه معمولاً بدون ایموجی؛
بدون نوار `▰▱` و بدون شمارنده‌ی مرحله؛ بدون `<b>`/`<i>` در بدنه؛ پیام‌ها ۱ تا ۵ خط کوتاه.
**صفحه:** عنوان = یک ایموجی هویتی + عنوان کوتاه؛ بعد چند خط key:value ساده؛ همیشه یک اقدام بعدی واضح.
**ویزارد:** هر مرحله = یک سؤال کوتاه + یک خط «مثال:» (مثل «🔗 آیدی کانال را بفرستید. / مثال: @mychannel»)
+ پیش‌نمایش هزینه‌ی زنده + کارت خلاصه با «تأیید و پرداخت {cost}».
**دستورهای ترتیبی:** «ابتدا …» و «سپس …» — بدون 1️⃣2️⃣3️⃣.
**ایموجی‌های ثابت (هر ایموجی = یک معنا):**

| ایموجی | معنا | ایموجی | معنا |
|---|---|---|---|
| 🏠 منو | 🚀 اپ/ورود | ⭐ استارز/کسب | 🛒 سفارش |
| 📋 سفارش‌های من | 👤 حساب | 📘 راهنما | 🌐 زبان |
| 🎁 هدیه/پاداش | 🏆 برترین‌ها | 🏅 دستاورد | 🎰 گردونه |
| 🔥 استریک | 👥 دعوت/اعضا | ❤️‍🔥 واکنش | 👁️ بازدید |
| ✅ موفق | ❌ خطا | ⚠️ هشدار/توقف | ⏳ انتظار |
| 💰 هزینه/موجودی | 🎯 ماموریت | ⏱ مهلت | 🔢 تعداد |
| 🧾 خلاصه/تأیید | ⭕️ لغو | ↩️ بازگشت | ⏭ بعدی/رد |
| 🔄 تازه‌سازی | 🔔/🔕 یادآور | 🛡 ادمین | ♻️ بازنشر |

**دکمه:** دکمه‌های منوی اصلی = «● عنوان» (مثل کیبورد JFJ: «● حساب کاربری»)؛ دکمه‌های عملی = `[یک ایموجی معنادار] [۱-۳ کلمه ≤ ~20 کاراکتر]`
(✅ تأیید و پرداخت، 🎁 دریافت پاداش، ▶️ رد کردن، ↩️ بازگشت)؛ اکشن اصلی عریض در ردیف اول؛ گروه‌ها دو ستون؛ «بازگشت/منوی اصلی» همیشه ردیف آخر.
همه‌ی دکمه‌ها inline هستند؛ callback_data تغییر نکند.
**پست کانال:** بدنه اول فارسی، بعد انگلیسی در یک نقل‌قول جمع‌شونده‌ی تخت؛ دکمه‌های پست فقط فارسی
(دکمه‌ی اصلی تسک کار را می‌گوید: «📢 عضویت در کانال» / «👁️ دیدن پست» / «❤️‍🔥 واکنش»)؛ پیشرفت متنی: «✅ فعال · 10/50 (20%)».
**وضعیت‌ها (چیپ):** ✅ فعال · ⏳ در انتظار · 🎉 تکمیل · ⭕️ لغو · ⚠️ توقف · 🗄 قدیمی (کلیدهای `st_*`).
**خطا:** «❌ [چه شد].» + خط بعد «[چکار کنید].» — حداکثر دو خط؛ فقط «خطا» هرگز ننویس.
**زبان:** EN کوتاه و طبیعی (نه ترجمه‌ی تحت‌اللفظی)؛ FA روان، جمع‌وجور و محترمانه (لحن شما-محور: کنید/بزنید/بفرستید، سبک JFJ)؛
کیفیت دو زبان برابر؛ اعداد انگلیسی.

**چطور یک متن جدید اضافه کنم؟**
1. کلید جدید (`b_…`/`e_…`/…) را در فایل رشته‌ی مرتبط (بخش ۲) به شکل `"key": ("EN", "FA")` اضافه کن.
2. در کد با `t(lang, "key", kw=…)` یا برای دکمه `tb(lang, "key")` صدا بزن.
3. placeholderها فقط از همان kwargهایی باشند که پاس می‌شوی؛ اگر kwarg تازه لازم داری، فقط در فایلِ صدا زننده اضافه‌اش کن.
4. اجرای تست‌های بخش ۷.

---

## ۵) چطور فایل جدید بسازم و در PARTS ثبت کنم؟

1. اسم: `NN-cat-name.py` (NN = جای درست در ترتیب وابستگی، cat از دسته‌بندی بخش ۲).
2. بالای فایل: docstring دوزبانه‌ی ۲–۳ خطی (این فایل چیست / چه چیزی داخلش نیست / اگر X خراب شد این‌جا را ببین).
3. importها را صریح بنویس (از مستعارهای `bot_*`).
4. یک خط به `PARTS` در `app.py` اضافه کن — **در جای عددی درست** (بعد از وابستگی‌ها، قبل از وابسته‌ها).
5. اگر فایل تابعی دارد که فایل‌های بالادستی صدا می‌زنند → به جدول بخش ۲ و ۳ همین راهنما اضافه کن.
6. `PROJECT_GUIDE.md` و `CHANGES_FA.txt` را به‌روز کن.

---

## ۶) تاریخچه (خلاصه)

- **v67:** تم‌کاری نهایی به سبک JFJ (بر اساس اسکرین‌شات‌ها): حذف همه‌ی نوارهای `▰▱` و شمارنده‌های «مرحله X/5» و ایموجی‌های شماره‌دار؛
  قاعده‌ی «هر خط حداکثر یک ایموجی»؛ دکمه‌های منوی اصلی «● عنوان»؛ دکمه‌های پست کانال فقط فارسی و کارمحور
  («📢 عضویت در کانال» / «👁️ دیدن پست» / «❤️‍🔥 واکنش» — به‌جای «ماموریت» و به‌جای برچسب دوزبانه‌ی «فارسی · انگلیسی»)؛
  پست کارت تسک تخت و کوتاه (بدون نقل‌قول تو‌در‌تو، پیشرفت متنی «10/50 (20%)»)؛ خطاها دو خطی «علت + چکار کنید»؛
  لحن فارسی یکدست محترمانه؛ سبک‌سازی متن‌های هاردکد (سفارش‌ها/عضویت اجباری/LANG_PICK). منطق، دیتابیس، callback_data،
  routeها، envها و 259 کلید S دست‌نخورده (تأیید مجدد AST/url_map/placeholder/smoke-test در `CHANGES_FA.txt`).
- **v65:** بازسازی ساختار از تک‌فایل `taskbot.py` (~5500 خط) به ۴۰ پارت شماره‌دار + `app.py` (الگوی tribe-world)؛ شیم `taskbot.py` برای سازگاری `gunicorn taskbot:app`؛ `miniapp.html` → `11-web-miniapp.html`؛ بازنویسی کامل متن‌ها/دکمه‌ها/مراحل ثبت کمپین به EN/FA با زبان بصری ثابت؛ نشانگر مرحله + پیش‌نمایش هزینه‌ی زنده + کارت تأیید؛ پست‌های عمومی EN→FA؛ برند کاملاً از env. منطق، دیتابیس، callback_data، routeها و envها دست‌نخورده (تأیید AST/url_map/کلیدها در `CHANGES_FA.txt`).
- **v64:** حساب کمکی ریکشن (userbot) + پنل وب + دکمه‌ی ثبت سفارش در کارت‌ها.
- **v63:** عیب‌یابی ریکشن کانال (`/reactcheck`).
- **v62:** توضیح کوتاه اختیاری تسک. **v61:** مرحله‌ی ادمین‌کردن در ثبت سفارش. **v59:** برند ممبرلند. **v52:** موتور رشد. (جزئیات: `CHANGES_FA.txt`)

---

## ۷) تست‌ها قبل از هر تحویل

```bash
# ۱) کامپایل همه‌ی پارت‌ها
python3 -m py_compile *.py
# ۲) لود کامل با تلگرام ساختگی + مقایسه با نسخه‌ی قبل (اسم‌ها، url_map، کلیدهای S، callback_dataها)
#    الگوی تست: requests.post را فیک کن، MONGO_URI را خالی بگذار (mongomock)، بعد app.py را import کن؛
#    مجموعه‌ی نام‌های top-level قبل/بعد باید برابر، url_map برابر، کلیدهای S برابر و callback_dataها برابر باشند.
# ۳) تست دودی از مسیر /hook: /start → lg:en → campaigns → new → nt:join → na:join → @mychannel → ds → عدد → ok + یک on_claim.
# ۴) دیپلوی:
BOT_TOKEN=… BASE_URL=… gunicorn --check-config taskbot:app
```

قاعده‌ی طلایی: **رفتار عوض نشود؛ فقط ساختار و متن.** اگر تغییری رفتار را دست می‌زند، اول در `CHANGES_FA.txt` بنویس و دلیل بیاور.
