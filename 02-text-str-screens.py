# -*- coding: utf-8 -*-
"""متن صفحه‌های اصلی: منو، حساب، راهنما، کسب استارز، دعوت + برچسب‌های نوع/وضعیت + share_text و دلایل بازگشت (r_*).
ادغام‌شده در S واحد؛ برای تغییر لحن منو/حساب/راهنما این‌جا.
Core screen texts: menu, account, help, earn, referral + type/status labels + share text + reversal reasons.

سبک / Style: کوتاه و جمع‌وجور — هر صفحه فقط پیام اصلی + یک خط راهنما؛ بلوک‌های key:value با ایموجی ثابت.
چیپ وضعیت / status chips: ✅ فعال · ⏳ در انتظار · 🎉 تکمیل · ⭕️ لغو · ⚠️ توقف · 🗄 بازنشسته"""

from bot_text_i18n import register_strings

register_strings({   # ─── برچسب‌ها + صفحه‌های منو/حساب/راهنما/کسب/دعوت ───
    "tn_join": ("👥 Join",
              "👥 عضویت"),
    "tn_react": ("❤️‍🔥 Reaction",
              "❤️‍🔥 واکنش"),
    "tn_view": ("👁️ View",
              "👁️ بازدید"),
    "st_active": ("✅ Active",
              "✅ فعال"),
    "st_done": ("🎉 Completed",
              "🎉 تکمیل‌شده"),
    "st_cancelled": ("⭕️ Cancelled",
              "⭕️ لغو شده"),
    "st_waiting": ("⏳ Awaiting update",
              "⏳ در انتظار به‌روزرسانی"),
    "st_full": ("🎉 Task completed ✅",
              "🎉 تسک تکمیل شد ✅"),
    "st_legacy": ("🗄 Inactive (retired verification)",
              "🗄 غیرفعال (روش تأیید قدیمی)"),
    "st_admin_paused": ("⚠️ Paused (bot access)",
              "⚠️ توقف موقت (دسترسی ربات)"),
    "friend": ("friend",
              "دوست"),
    "unknown": ("unknown",
              "نامشخص"),
    "lbl_custom": ("Custom emoji",
              "ایموجی اختصاصی"),
    "lbl_paid": ("Paid reaction",
              "واکنش پولی"),
    "user_fallback": ("A user",
              "یک کاربر"),
    "campaign_fallback": ("Order",
              "سفارش"),
    "share_text": ("🎁 Grow your Telegram channel for free: do quick tasks, earn Stars and get real members, reactions and views.",
              "🎁 کانال تلگرام‌تان را رایگان رشد دهید: تسک بزنید، استارز بگیرید و عضو، ریکشن و ویو واقعی بگیرید."),
    "r_stopped": ("The order was stopped before verification, so the spot was returned.",
              "سفارش قبل از تأیید متوقف شد و ظرفیتش برگشت."),
    "r_paused": ("The order is paused.",
              "سفارش متوقف شده است."),
    "r_no_increase": ("No verifiable increase in the count arrived within the time limit.",
              "تا پایان مهلت، افزایش قابل‌تأییدی در شمارش ثبت نشد."),
    "r_left": ("You left the channel or removed your reaction, so the Stars for this task were reversed.",
              "از کانال خارج شدید یا واکنش را برداشتید؛ استارز این تسک برگشت داده شد."),
    "menu": ("<b>✨ {brand}</b>\n⭐ Balance: <code>{points}</code> Stars{hold}\n\n"
        "✅ Welcome, {name}!\nPick what you need from the menu below 👇",
        "<b>✨ {brand}</b>\n⭐ موجودی: <code>{points}</code> استارز{hold}\n\n"
        "✅ خوش آمدید {name}!\nاز منوی زیر انتخاب کنید 👇"),
    "app_open": ("<b>🚀 {brand} App</b>\nTasks, daily gift, lucky wheel and your orders — all in one place.\nTap below to open 👇",
        "<b>🚀 اپ {brand}</b>\nتسک‌ها، هدیه‌ی روزانه، گردونه‌ی شانس و سفارش‌های شما همه یک‌جا.\nبرای ورود دکمه‌ی زیر را بزنید 👇"),
    "hold_line": ("\n⏳ Pending review: <code>{hold}</code> ⭐",
        "\n⏳ در انتظار تأیید: <code>{hold}</code> ⭐"),
    "help": ("<b>📘 {brand} Guide</b>\n\n"
        "⭐ <b>Earn</b> — open a task in the showcase channel, do it, then tap <b>Claim reward</b> under the post.\n"
        "<blockquote>Join <code>{r_join}</code> ⭐ · Reaction <code>{r_react}</code> ⭐ · View <code>{r_view}</code> ⭐</blockquote>\n"
        "🛒 <b>Order</b> — pick a type, send the link, pick the quantity, confirm the cost.\n"
        "<blockquote>For join and group-reaction orders keep the bot as admin until the order ends.</blockquote>\n"
        "👥 <b>Invite</b> — <code>{ref_join}</code> ⭐ per friend + <code>{ref_active}</code> ⭐ more once they turn active ({ref_tasks} tasks).\n\n"
        "🎁 <b>Daily</b> — collect the gift every day; one task unlocks a free 🎰 spin. 🏆 Weekly top users split prizes.\n\n"
        "⚠️ Leaving during the {hold_h}-hour review reverses the reward + 1 warning; {strike_limit} warnings disable tasks.",
        "<b>📘 راهنمای {brand}</b>\n\n"
        "⭐ <b>کسب استارز</b> — از کانال ویترین یک تسک باز کنید، انجام دهید و زیر همان پست «دریافت پاداش» را بزنید.\n"
        "<blockquote>عضویت <code>{r_join}</code> ⭐ · واکنش <code>{r_react}</code> ⭐ · بازدید <code>{r_view}</code> ⭐</blockquote>\n"
        "🛒 <b>ثبت سفارش</b> — نوع را انتخاب کنید، لینک و تعداد را بفرستید و هزینه را تأیید کنید.\n"
        "<blockquote>برای سفارش عضویت و واکنش گروه، ربات را تا پایان سفارش ادمین نگه دارید.</blockquote>\n"
        "👥 <b>دعوت</b> — با هر دوست <code>{ref_join}</code> ⭐ بگیرید و وقتی فعال شد ({ref_tasks} تسک) <code>{ref_active}</code> ⭐ دیگر.\n\n"
        "🎁 <b>روزانه</b> — هر روز هدیه بگیرید؛ با یک تسک، چرخش رایگان 🎰 باز می‌شود. 🏆 برترین‌های هفته جایزه می‌گیرند.\n\n"
        "⚠️ خروج در {hold_h} ساعتِ بررسی = برگشت پاداش + 1 اخطار؛ {strike_limit} اخطار = مسدودی تسک."),
    "account": ("<b>👤 Account</b>\n\n"
        "💰 Balance: <code>{points}</code> ⭐{hold}\n"
        "📈 Total earned: <code>{earned}</code> ⭐\n"
        "👥 Invited: <code>{refs}</code> ({ref_active} active)\n"
        "🛒 Active orders: <code>{active}</code> / {max_active}\n"
        "⚠️ Warnings: <code>{strikes}</code> / {strike_limit}",
        "<b>👤 حساب کاربری</b>\n\n"
        "💰 موجودی: <code>{points}</code> ⭐{hold}\n"
        "📈 مجموع درآمد: <code>{earned}</code> ⭐\n"
        "👥 دعوت‌شده: <code>{refs}</code> نفر ({ref_active} فعال)\n"
        "🛒 سفارش فعال: <code>{active}</code> از {max_active}\n"
        "⚠️ اخطار: <code>{strikes}</code> از {strike_limit}"),
    "earn": ("<b>⭐ Earn Stars</b>\n\n"
        "1️⃣ Open a task in the showcase channel and do it.\n"
        "2️⃣ Tap <b>Claim reward</b> under the same post.\n"
        "3️⃣ Confirm here — the reward is paid automatically.",
        "<b>⭐ کسب استارز</b>\n\n"
        "1️⃣ از کانال ویترین یک تسک باز کنید و انجام دهید.\n"
        "2️⃣ زیر همان پست «دریافت پاداش» را بزنید.\n"
        "3️⃣ همین‌جا تأیید کنید — پاداش خودکار واریز می‌شود."),
    "earn_unset": ("<b>⭐ Showcase isn't ready yet</b>\n\nPlease check back a little later.",
        "<b>⭐ ویترین هنوز آماده نیست</b>\n\nچند دقیقه‌ی دیگر دوباره سر بزنید."),
    "ref": ("<b>👥 Invite friends</b>\n\n"
        "🔗 <b>Your link:</b>\n{link}\n\n"
        "👥 Invited: <code>{count}</code> · ✅ Active: <code>{active_count}</code>\n"
        "💰 Referral earnings: <code>{earned}</code> ⭐\n\n"
        "🎁 Each friend: <code>{join}</code> ⭐ on join + <code>{active}</code> ⭐ when active ({tasks} tasks) = <code>{total}</code> ⭐{friends}{capnote}",
        "<b>👥 دعوت دوستان</b>\n\n"
        "🔗 <b>لینک دعوت شما:</b>\n{link}\n\n"
        "👥 دعوت‌شده: <code>{count}</code> · ✅ فعال: <code>{active_count}</code>\n"
        "💰 درآمد دعوت: <code>{earned}</code> ⭐\n\n"
        "🎁 هر دوست: <code>{join}</code> ⭐ ورود + <code>{active}</code> ⭐ فعال‌سازی ({tasks} تسک) = <code>{total}</code> ⭐{friends}{capnote}"),
    "ref_friends": ("\n\n<b>🆕 Latest invites</b>\n{rows}",
        "\n\n<b>🆕 آخرین دعوت‌ها</b>\n{rows}"),
    "ref_row": ("• {name} — {state}",
        "• {name} — {state}"),
    "ref_state_active": ("✅ Active",
        "✅ فعال"),
    "ref_state_progress": ("⏳ {n}/{total} tasks",
        "⏳ {n} از {total} تسک"),
    "ref_cap": ("\n\n<i>⚠️ Today's join-reward cap is used up. It resets tomorrow (UTC).</i>",
        "\n\n<i>⚠️ سقف پاداش ورود امروز پر شده است؛ فردا (به وقت UTC) دوباره فعال می‌شود.</i>"),
    "ref_link_missing": ("<i>🔗 Your link is temporarily unavailable — please try again in a moment.</i>",
        "<i>🔗 لینک دعوت موقتاً در دسترس نیست؛ چند لحظه‌ی دیگر دوباره امتحان کنید.</i>"),
    "n_ref_join": ("<b>👥 New referral!</b>\n{name} joined with your link.\n💰 +{bonus} ⭐ — {active_bonus} ⭐ more after {tasks} tasks.",
        "<b>👥 دعوت جدید!</b>\n{name} با لینک شما وارد ربات شد.\n💰 +{bonus} ⭐ — بعد از {tasks} تسک، {active_bonus} ⭐ دیگر می‌گیرید."),
    "n_ref_active": ("<b>✅ Referral activated!</b>\n{name} finished {tasks} tasks.\n💰 +{bonus} ⭐ added.",
        "<b>✅ دعوت شما فعال شد!</b>\n{name} {tasks} تسک انجام داد.\n💰 +{bonus} ⭐ اضافه شد."),
})
