# -*- coding: utf-8 -*-
# 02-text-menu.py — متن منوی اصلی، راهنما، حساب، دعوت، انتخاب زبان
# ویرایش این فایل وقتی: متن /start، راهنما، حساب کاربری، دعوت
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

S.update({
    # ───────── Core screens ─────────
    "menu": (
        "<b>✦ Memberland</b>\n"
        "<blockquote>💰 <code>{points}</code> Stars{hold}</blockquote>\n"
        "Hi {name}! What's next?\n"
        "⭐ Do tasks → earn Stars\n"
        "📈 Spend Stars → grow your channel",
        "<b>✦ ممبرلند</b>\n"
        "<blockquote>💰 <code>{points}</code> استارز{hold}</blockquote>\n"
        "{name} جان، سلام! امروز چه کنیم؟\n"
        "⭐ تسک بزنید ← استارز بگیرید\n"
        "📈 استارز خرج کنید ← کانال رشد کند"),
    "app_open": (
        "<b>🚀 Mini App</b>\n"
        "Tasks, gifts, wheel and orders in one screen.",
        "<b>🚀 مینی‌اپ ممبرلند</b>\n"
        "تسک، هدیه، گردونه و سفارش‌ها؛ همه در یک صفحه."),
    "hold_line": (
        "\n"
        "⏳ Pending: <code>{hold}</code>",
        "\n"
        "⏳ در انتظار: <code>{hold}</code>"),

    "help": (
        "<b>📘 Help</b>\n"
        "\n"
        "<b>⭐ Earn Stars</b>\n"
        "Do a task in the showcase channel, then tap <b>Claim reward</b> under the same post.\n"
        "<blockquote>👥 Member — {r_join} Stars\n"
        "❤️‍🔥 Reaction — {r_react} Stars\n"
        "👁️ View — {r_view} Stars</blockquote>\n"
        "<b>📈 Grow your channel</b>\n"
        "New order → add the bot as admin → send the link and quantity → confirm. The cost is shown before you confirm.\n"
        "\n"
        "<b>👥 Invite friends</b>\n"
        "Friend joins: {ref_join} Stars · friend completes {ref_tasks} tasks: {ref_active} more.\n"
        "\n"
        "<b>🎁 Daily rewards</b>\n"
        "Daily gift, lucky wheel and weekly leaderboard; higher level = bigger rewards.\n"
        "\n"
        "<b>⚠️ Rules</b>\n"
        "<blockquote>Each order counts once per person. Leaving a channel or removing a reaction within {hold_h} hours reverses the reward and adds a warning. After {strike_limit} warnings, tasks are disabled.</blockquote>\n"
        "<blockquote expandable><b>About channel reactions</b>\n"
        "Channel reactions are verified by the increase in the post's total reaction count — it measures how many were added, not who added them. Telegram may deliver count updates a few minutes late.</blockquote>",
        "<b>📘 راهنما</b>\n"
        "\n"
        "<b>⭐ کسب استارز</b>\n"
        "تسک را در کانال ویترین انجام دهید، سپس زیر همان پست «دریافت پاداش» را بزنید.\n"
        "<blockquote>👥 عضو — {r_join} استارز\n"
        "❤️‍🔥 ریکشن — {r_react} استارز\n"
        "👁️ ویو — {r_view} استارز</blockquote>\n"
        "<b>📈 رشد کانال</b>\n"
        "سفارش جدید ← ربات را ادمین کنید ← لینک و تعداد را بفرستید ← تأیید. هزینه پیش از تأیید نمایش داده می‌شود.\n"
        "\n"
        "<b>👥 دعوت دوستان</b>\n"
        "ورود دوست: {ref_join} استارز · انجام {ref_tasks} تسک توسط او: {ref_active} استارز دیگر.\n"
        "\n"
        "<b>🎁 پاداش‌های روزانه</b>\n"
        "هدیه‌ی روزانه، گردونه‌ی شانس و جدول برترین‌های هفته؛ سطح بالاتر = پاداش بزرگ‌تر.\n"
        "\n"
        "<b>⚠️ قوانین</b>\n"
        "<blockquote>هر سفارش برای هر نفر یک بار حساب می‌شود. خروج از کانال یا حذف ریکشن تا {hold_h} ساعت = برگشت پاداش و یک اخطار؛ بعد از {strike_limit} اخطار، انجام تسک بسته می‌شود.</blockquote>\n"
        "<blockquote expandable><b>درباره‌ی ریکشن در کانال</b>\n"
        "ریکشن کانال با افزایش شمارش کل ریکشن‌های پست تأیید می‌شود؛ یعنی تعداد ریکشن‌های اضافه‌شده سنجیده می‌شود، نه هویت واکنش‌دهنده. ممکن است تلگرام شمارش را چند دقیقه دیر بفرستد.</blockquote>"),

    "account": (
        "<b>👤 Account</b>\n"
        "<blockquote>💰 Balance: <code>{points}</code> Stars{hold}\n"
        "📈 Total earned: <code>{earned}</code>\n"
        "👥 Invited: <code>{refs}</code> ({ref_active} active)\n"
        "📋 Active orders: <code>{active}</code>/{max_active}\n"
        "⚠️ Warnings: <code>{strikes}</code>/{strike_limit}</blockquote>",
        "<b>👤 حساب کاربری</b>\n"
        "<blockquote>💰 موجودی: <code>{points}</code> استارز{hold}\n"
        "📈 مجموع درآمد: <code>{earned}</code>\n"
        "👥 دعوت‌شده: <code>{refs}</code> ({ref_active} فعال)\n"
        "📋 سفارش فعال: <code>{active}</code> از {max_active}\n"
        "⚠️ اخطار: <code>{strikes}</code> از {strike_limit}</blockquote>"),

    "earn": (
        "<b>⭐ Earn Stars</b>\n"
        "<blockquote>1️⃣ Pick a task in the channel\n"
        "2️⃣ Tap <b>Claim reward</b> under the same post\n"
        "3️⃣ The result appears here</blockquote>",
        "<b>⭐ کسب استارز</b>\n"
        "<blockquote>1️⃣ تسکی را در کانال انتخاب کنید\n"
        "2️⃣ زیر همان پست «دریافت پاداش» را بزنید\n"
        "3️⃣ نتیجه همین‌جا اعلام می‌شود</blockquote>"),
    "earn_unset": (
        "<b>⏳ Showcase not ready yet</b>\n"
        "Please check back soon.",
        "<b>⏳ ویترین هنوز آماده نیست</b>\n"
        "کمی بعد دوباره سر بزنید."),

    # ───────── Referral ─────────
    "ref": (
        "<b>👥 Invite friends</b>\n"
        "<blockquote>🔗 Your link\n"
        "{link}</blockquote>\n"
        "<blockquote>💰 Every active friend = <code>{total}</code> Stars\n"
        "▫️ Friend joins: <code>{join}</code>\n"
        "▫️ Friend completes {tasks} tasks: <code>{active}</code></blockquote>\n"
        "<blockquote>👥 Invited: <code>{count}</code> · ✅ Active: <code>{active_count}</code>\n"
        "💎 Referral earnings: <code>{earned}</code> Stars</blockquote>{friends}{capnote}",
        "<b>👥 دعوت دوستان</b>\n"
        "<blockquote>🔗 لینک اختصاصی شما\n"
        "{link}</blockquote>\n"
        "<blockquote>💰 هر دوست فعال = <code>{total}</code> استارز\n"
        "▫️ ورود دوست: <code>{join}</code>\n"
        "▫️ انجام {tasks} تسک توسط او: <code>{active}</code></blockquote>\n"
        "<blockquote>👥 دعوت‌شده: <code>{count}</code> · ✅ فعال: <code>{active_count}</code>\n"
        "💎 درآمد دعوت: <code>{earned}</code> استارز</blockquote>{friends}{capnote}"),
    "ref_friends": ("\n\n<b>Latest referrals</b>\n<blockquote>{rows}</blockquote>",
                    "\n\n<b>آخرین دعوت‌ها</b>\n<blockquote>{rows}</blockquote>"),
    "ref_row": ("• {name} — {state}", "• {name} — {state}"),
    "ref_state_active": ("Active", "فعال"),
    "ref_state_progress": ("{n}/{total} tasks", "{n} از {total} تسک"),
    "ref_cap": ("\n\n<i>Today's join-reward cap has been reached. It resets tomorrow (UTC).</i>",
                "\n\n<i>سقف پاداش ورود برای امروز تکمیل شده است و فردا (به وقت UTC) دوباره فعال می‌شود.</i>"),
    "ref_link_missing": ("<i>The referral link is temporarily unavailable. Please try again shortly.</i>",
                         "<i>لینک دعوت موقتاً در دسترس نیست. لطفاً کمی بعد دوباره تلاش کنید.</i>"),
    "n_ref_join": (
        "<b>New referral</b>\n<blockquote>{name} joined with your link.\n<b>Reward:</b> <code>+{bonus}</code> ⭐ Stars</blockquote>\n"
        "You will receive {active_bonus} more Stars once they complete {tasks} tasks.",
        "<b>دعوت جدید</b>\n<blockquote>{name} با لینک شما وارد ربات شد.\n<b>پاداش:</b> <code>+{bonus}</code> ⭐ استارز</blockquote>\n"
        "پس از انجام {tasks} تسک توسط او، {active_bonus} استارز دیگر دریافت خواهید کرد."),
    "n_ref_active": (
        "<b>Referral activated</b>\n<blockquote>{name} completed {tasks} tasks.\n<b>Reward:</b> <code>+{bonus}</code> ⭐ Stars</blockquote>",
        "<b>فعال‌سازی دعوت</b>\n<blockquote>{name} {tasks} تسک انجام داد.\n<b>پاداش:</b> <code>+{bonus}</code> ⭐ استارز</blockquote>"),
})


# Shown to every new user, before a language is chosen: English first, then Persian.
LANG_PICK = ("<b>Choose your language⚙️</b>\n<i>Select the language the bot will use.</i>\n\n"
             + RLM + "<b>زبان خود را انتخاب کنید</b>\n" + RLM + "<i>زبان مورد استفاده‌ی ربات را انتخاب نمایید.</i>")
