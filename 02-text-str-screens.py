# -*- coding: utf-8 -*-
"""متن صفحه‌های اصلی: منو، حساب، راهنما، کسب استارز، دعوت + برچسب‌های نوع/وضعیت + share_text و دلایل بازگشت (r_*).
ادغام‌شده در S واحد؛ برای تغییر لحن منو/حساب/راهنما این‌جا.
Core screen texts: menu, account, help, earn, referral + type/status labels + share text + reversal reasons.

سبک / Style (v67، مطابق JFJ): پیام‌های کوتاه؛ هر خط حداکثر یک ایموجی؛ کارت حساب = خط‌های key:value؛
بدون <b> و بلوک‌های تزئینی. چیپ وضعیت: ✅ فعال · ⏳ در انتظار · 🎉 تکمیل شد · ⭕️ لغو شده · ⚠️ توقف · 🗄 قدیمی"""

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
              "🎉 تکمیل شد"),
    "st_cancelled": ("⭕️ Cancelled",
              "⭕️ لغو شده"),
    "st_waiting": ("⏳ Awaiting update",
              "⏳ در انتظار"),
    "st_full": ("🎉 Completed",
              "🎉 تکمیل شد"),
    "st_legacy": ("🗄 Inactive (old verification)",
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
    "share_text": ("🎁 Grow your Telegram channel for free: do tasks, earn Stars and get real members, reactions and views.",
              "🎁 کانال تلگرام‌تان را رایگان رشد دهید: تسک بزنید، استارز بگیرید و عضو، واکنش و بازدید واقعی بگیرید."),
    "r_stopped": ("The order was stopped before verification, so the spot was returned.",
              "سفارش قبل از تأیید متوقف شد و ظرفیتش برگشت."),
    "r_paused": ("The order is paused.",
              "سفارش متوقف شده است."),
    "r_no_increase": ("No verifiable increase in the count arrived within the time limit.",
              "تا پایان مهلت، افزایش قابل‌تأییدی در شمارش ثبت نشد."),
    "r_left": ("You left the channel or removed your reaction, so the Stars for this task were reversed.",
              "از کانال خارج شدید یا واکنش را برداشتید؛ استارز این تسک برگشت داده شد."),
    "menu": ("✅ Welcome, {name}.\n💰 Balance: <code>{points}</code> ⭐{hold}\n\nPick from the menu below:",
        "✅ خوش آمدید {name}.\n💰 موجودی: <code>{points}</code> ⭐{hold}\n\nاز منوی زیر انتخاب کنید:"),
    "app_open": ("🚀 {brand} App\nTasks, daily gift, lucky wheel and your orders — all in one place.\nTap below to open:",
        "🚀 اپ {brand}\nتسک‌ها، هدیه‌ی روزانه، گردونه و سفارش‌های شما همه یک‌جا.\nبرای ورود دکمه‌ی زیر را بزنید."),
    "hold_line": ("\n⏳ Pending: <code>{hold}</code> ⭐",
        "\n⏳ در انتظار تأیید: <code>{hold}</code> ⭐"),
    "help": ("📘 Help\n\n"
        "⭐ Earn — do a task from the showcase channel, then tap 🎁 under the same post.\n"
        "Join {r_join} ⭐ · Reaction {r_react} ⭐ · View {r_view} ⭐\n\n"
        "🛒 Order — pick a type, send the link and quantity, confirm the cost.\n"
        "For join and group-reaction orders, keep the bot as admin until the order ends.\n\n"
        "👥 Invite — {ref_join} ⭐ per friend + {ref_active} ⭐ more after {ref_tasks} tasks.\n\n"
        "🎁 Daily gift every day; one task unlocks a free 🎰 spin.\n\n"
        "⚠️ Leaving during the {hold_h}-hour review reverses the reward + 1 warning; {strike_limit} warnings disable tasks.",
        "📘 راهنما\n\n"
        "⭐ کسب استارز — از کانال ویترین تسک را انجام دهید، بعد زیر همان پست روی 🎁 بزنید.\n"
        "عضویت {r_join} ⭐ · واکنش {r_react} ⭐ · بازدید {r_view} ⭐\n\n"
        "🛒 سفارش — نوع را انتخاب کنید، لینک و تعداد را بفرستید و هزینه را تأیید کنید.\n"
        "برای سفارش عضویت و واکنش گروه، ربات را تا پایان سفارش ادمین نگه دارید.\n\n"
        "👥 دعوت — با هر دوست {ref_join} ⭐ + بعد از {ref_tasks} تسک، {ref_active} ⭐ دیگر.\n\n"
        "🎁 هر روز هدیه بگیرید؛ با یک تسک، چرخش رایگان 🎰 باز می‌شود.\n\n"
        "⚠️ خروج در {hold_h} ساعتِ بررسی = برگشت پاداش و 1 اخطار؛ {strike_limit} اخطار = مسدودی تسک."),
    "account": ("👤 Account\n\n"
        "💰 Balance: <code>{points}</code> ⭐{hold}\n"
        "📈 Total earned: <code>{earned}</code> ⭐\n"
        "👥 Invited: <code>{refs}</code> ({ref_active} active)\n"
        "🛒 Active orders: <code>{active}</code> / {max_active}\n"
        "⚠️ Warnings: <code>{strikes}</code> / {strike_limit}",
        "👤 حساب کاربری\n\n"
        "💰 موجودی: <code>{points}</code> ⭐{hold}\n"
        "📈 مجموع درآمد: <code>{earned}</code> ⭐\n"
        "👥 دعوت‌شده: <code>{refs}</code> نفر ({ref_active} فعال)\n"
        "🛒 سفارش فعال: <code>{active}</code> از {max_active}\n"
        "⚠️ اخطار: <code>{strikes}</code> از {strike_limit}"),
    "earn": ("⭐ Earn Stars\n\n"
        "Open a task in the showcase channel and do it.\n"
        "Then tap 🎁 under the same post.\n"
        "The reward is paid automatically.",
        "⭐ کسب استارز\n\n"
        "از کانال ویترین یک تسک را انجام دهید.\n"
        "بعد زیر همان پست روی 🎁 بزنید.\n"
        "پاداش خودکار واریز می‌شود."),
    "earn_unset": ("⭐ The showcase isn't ready yet.\nPlease check back a little later.",
        "⭐ ویترین هنوز آماده نیست.\nچند دقیقه‌ی دیگر دوباره سر بزنید."),
    "ref": ("👥 Invite friends\n\n"
        "🔗 Your link:\n{link}\n\n"
        "👥 Invited: {count} · ✅ Active: {active_count}\n"
        "💰 Referral earnings: {earned} ⭐\n\n"
        "Each friend = {join} ⭐ + {active} ⭐ after {tasks} tasks{friends}{capnote}",
        "👥 دعوت دوستان\n\n"
        "🔗 لینک دعوت شما:\n{link}\n\n"
        "👥 دعوت‌شده: {count} · ✅ فعال: {active_count}\n"
        "💰 درآمد دعوت: {earned} ⭐\n\n"
        "هر دوست = {join} ⭐ + {active} ⭐ بعد از {tasks} تسک{friends}{capnote}"),
    "ref_friends": ("\n\n🆕 Latest invites\n{rows}",
        "\n\n🆕 آخرین دعوت‌ها\n{rows}"),
    "ref_row": ("• {name} — {state}",
        "• {name} — {state}"),
    "ref_state_active": ("✅ Active",
        "✅ فعال"),
    "ref_state_progress": ("⏳ {n}/{total} tasks",
        "⏳ {n} از {total} تسک"),
    "ref_cap": ("\n\n⚠️ Today's join-reward cap is used up; it resets tomorrow (UTC).",
        "\n\n⚠️ سقف پاداش ورود امروز پر شده؛ فردا (به وقت UTC) دوباره فعال می‌شود."),
    "ref_link_missing": ("🔗 Your link is temporarily unavailable — please try again in a moment.",
        "🔗 لینک دعوت موقتاً در دسترس نیست؛ چند لحظه‌ی دیگر دوباره امتحان کنید."),
    "n_ref_join": ("👥 New referral!\n{name} joined with your link.\n💰 +{bonus} ⭐ — {active_bonus} ⭐ more after {tasks} tasks.",
        "👥 دعوت جدید!\n{name} با لینک شما وارد ربات شد.\n💰 +{bonus} ⭐ — بعد از {tasks} تسک، {active_bonus} ⭐ دیگر می‌گیرید."),
    "n_ref_active": ("✅ Referral activated!\n{name} finished {tasks} tasks.\n💰 +{bonus} ⭐ added.",
        "✅ دعوت شما فعال شد!\n{name} {tasks} تسک انجام داد.\n💰 +{bonus} ⭐ اضافه شد."),
})
