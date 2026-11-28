# -*- coding: utf-8 -*-
# 02-text-menu.py — متن منوی اصلی، راهنما، حساب، دعوت، انتخاب زبان
# ویرایش این فایل وقتی: متن /start، راهنما، حساب کاربری، دعوت
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

S.update({
    # ───────── Core screens ─────────
    "menu": (
        "<b>✦ Memberland</b>\n"
        "\n"
        "Hi {name}, what are we doing today?\n"
        "<blockquote>✧ Do tasks and earn Stars\n"
        "✧ Spend Stars to grow your channel or group</blockquote>",
        "<b>✦ ممبرلند</b>\n"
        "\n"
        "{name} جان سلام، امروز چه کار کنیم؟\n"
        "<blockquote>✧ تسک انجام بده و استارز جمع کن\n"
        "✧ با استارز، کانال یا گروهت رو رشد بده</blockquote>"),
    "app_open": (
        "<b>✦ Mini App</b>\n"
        "Tasks, gifts, wheel and orders in one screen.",
        "<b>✦ مینی‌اپ ممبرلند</b>\n"
        "تسک‌ها، هدیه، گردونه و سفارش‌ها، همه توی یک صفحه."),
    "hold_line": (
        "\n"
        "⏳ Pending: <code>{hold}</code>",
        "\n"
        "⏳ در انتظار: <code>{hold}</code>"),

    "help": (
        "<b>✦ Help</b>\n"
        "\n"
        "<b>Earn Stars</b>\n"
        "Do a task in the showcase channel, then tap <b>Claim</b> under the same post.\n"
        "<blockquote>Member — {r_join} Stars\n"
        "Reaction — {r_react} Stars\n"
        "View — {r_view} Stars</blockquote>\n"
        "<b>Grow your channel or group</b>\n"
        "Place an order → add the bot as admin → send the link and quantity → confirm. You see the cost before confirming.\n"
        "\n"
        "<b>Invite friends</b>\n"
        "Friend joins: {ref_join} Stars. Friend completes {ref_tasks} tasks: {ref_active} more.\n"
        "\n"
        "<b>Daily rewards</b>\n"
        "Daily gift, lucky wheel and the weekly leaderboard. A higher level means bigger rewards.\n"
        "\n"
        "<b>Rules</b>\n"
        "<blockquote>Each order counts once per person. If you leave a channel or remove a reaction within {hold_h} hours, the reward is reversed and you get a warning. After {strike_limit} warnings, tasks are disabled.</blockquote>\n"
        "<blockquote expandable><b>About channel reactions</b>\n"
        "Channel reactions are verified by the increase in the post's total reaction count — it measures how many were added, not who added them. Telegram may deliver count updates a few minutes late.</blockquote>",
        "<b>✦ راهنما</b>\n"
        "\n"
        "<b>کسب استارز</b>\n"
        "توی کانال ویترین یک تسک انجام بده، بعد زیر همون پست روی «پاداش» بزن.\n"
        "<blockquote>عضویت — {r_join} استارز\n"
        "ریکشن — {r_react} استارز\n"
        "بازدید — {r_view} استارز</blockquote>\n"
        "<b>رشد کانال و گروه</b>\n"
        "سفارش جدید ثبت کن ← ربات رو ادمین کن ← لینک و تعداد رو بفرست ← تأیید کن. هزینه قبل از تأیید بهت نشون داده می‌شه.\n"
        "\n"
        "<b>دعوت دوستان</b>\n"
        "وقتی دوستت وارد بشه {ref_join} استارز و وقتی {ref_tasks} تسک انجام بده {ref_active} استارز دیگه می‌گیری.\n"
        "\n"
        "<b>پاداش‌های روزانه</b>\n"
        "هدیه‌ی روزانه، گردونه‌ی شانس و جدول برترین‌های هفته؛ هرچی لولت بالاتر باشه پاداش بیشتری می‌گیری.\n"
        "\n"
        "<b>قوانین</b>\n"
        "<blockquote>هر سفارش برای هر نفر فقط یک بار حساب می‌شه. اگه تا {hold_h} ساعت بعد از انجام تسک از کانال خارج بشی یا ریکشنت رو برداری، پاداش برمی‌گرده و یک اخطار می‌گیری. بعد از {strike_limit} اخطار، انجام تسک برات بسته می‌شه.</blockquote>\n"
        "<blockquote expandable><b>درباره‌ی ریکشن در کانال</b>\n"
        "ریکشن کانال از روی افزایش تعداد کل ریکشن‌های پست تأیید می‌شه؛ یعنی فقط تعداد ریکشن‌های جدید بررسی می‌شه، نه اینکه چه کسی زده. ممکنه تلگرام این تعداد رو چند دقیقه دیر بفرسته.</blockquote>"),

    "account": (
        "<b>✦ Account</b>\n"
        "<blockquote>Balance: <code>{points}</code> Stars{hold}\n"
        "Total earned: <code>{earned}</code>\n"
        "Friends invited: <code>{refs}</code> ({ref_active} active)\n"
        "Active orders: <code>{active}</code> of {max_active}\n"
        "Warnings: <code>{strikes}</code> of {strike_limit}</blockquote>",
        "<b>✦ حساب کاربری</b>\n"
        "<blockquote>موجودی: <code>{points}</code> استارز{hold}\n"
        "کل درآمد: <code>{earned}</code>\n"
        "دوستان دعوت‌شده: <code>{refs}</code> ({ref_active} فعال)\n"
        "سفارش‌های فعال: <code>{active}</code> از {max_active}\n"
        "اخطار: <code>{strikes}</code> از {strike_limit}</blockquote>"),

    "earn": (
        "<b>✦ Earn Stars</b>\n"
        "<blockquote>1. Pick a task in the channel\n"
        "2. Do it, then tap <b>Claim</b> under the same post\n"
        "3. The result shows up right here</blockquote>",
        "<b>✦ کسب استارز</b>\n"
        "<blockquote>۱. یک تسک از کانال انتخاب کن\n"
        "۲. انجامش بده و زیر همون پست روی «پاداش» بزن\n"
        "۳. نتیجه همین‌جا بهت اعلام می‌شه</blockquote>"),
    "earn_unset": (
        "<b>✦ Showcase not ready yet</b>\n"
        "Please check back soon.",
        "<b>✦ ویترین هنوز آماده نیست</b>\n"
        "کمی بعد دوباره سر بزن."),

    # ───────── Referral ─────────
    "ref": (
        "<b>✦ Invite friends</b>\n"
        "<blockquote>Your link\n"
        "{link}</blockquote>\n"
        "<blockquote>Every active friend = <code>{total}</code> Stars\n"
        "• Friend joins: <code>{join}</code>\n"
        "• Friend completes {tasks} tasks: <code>{active}</code></blockquote>\n"
        "<blockquote>Invited: <code>{count}</code> · Active: <code>{active_count}</code>\n"
        "Referral earnings: <code>{earned}</code> Stars</blockquote>{friends}{capnote}",
        "<b>✦ دعوت دوستان</b>\n"
        "<blockquote>لینک اختصاصی تو\n"
        "{link}</blockquote>\n"
        "<blockquote>به ازای هر دوست فعال <code>{total}</code> استارز می‌گیری\n"
        "• ورود دوستت: <code>{join}</code>\n"
        "• انجام {tasks} تسک توسط دوستت: <code>{active}</code></blockquote>\n"
        "<blockquote>دعوت‌شده: <code>{count}</code> · فعال: <code>{active_count}</code>\n"
        "درآمد دعوت: <code>{earned}</code> استارز</blockquote>{friends}{capnote}"),
    "ref_friends": ("\n\n<b>Latest referrals</b>\n<blockquote>{rows}</blockquote>",
                    "\n\n<b>آخرین دعوت‌ها</b>\n<blockquote>{rows}</blockquote>"),
    "ref_row": ("• {name} — {state}", "• {name} — {state}"),
    "ref_state_active": ("Active", "فعال"),
    "ref_state_progress": ("{n}/{total} tasks", "{n} از {total} تسک"),
    "ref_cap": ("\n\n<i>Today's join-reward cap has been reached. It resets tomorrow (UTC).</i>",
                "\n\n<i>سقف پاداش ورود برای امروز تکمیل شده است و فردا (به وقت UTC) دوباره فعال می‌شود.</i>"),
    "ref_link_missing": ("<i>The referral link is temporarily unavailable. Please try again shortly.</i>",
                         "<i>لینک دعوت الان در دسترس نیست. کمی بعد دوباره امتحان کن.</i>"),
    "n_ref_join": (
        "<b>✦ New referral</b>\n<blockquote>{name} joined with your link.\n<b>Reward:</b> <code>+{bonus}</code> Stars</blockquote>\n"
        "You will receive {active_bonus} more Stars once they complete {tasks} tasks.",
        "<b>✦ دعوت جدید</b>\n<blockquote>{name} با لینک تو وارد ربات شد.\n<b>پاداش:</b> <code>+{bonus}</code> استارز</blockquote>\n"
        "وقتی {tasks} تسک انجام بده، {active_bonus} استارز دیگه هم می‌گیری."),
    "n_ref_active": (
        "<b>✦ Referral activated</b>\n<blockquote>{name} completed {tasks} tasks.\n<b>Reward:</b> <code>+{bonus}</code> Stars</blockquote>",
        "<b>✦ دعوت فعال شد</b>\n<blockquote>{name} {tasks} تسک انجام داد.\n<b>پاداش:</b> <code>+{bonus}</code> استارز</blockquote>"),
})


# Shown to every new user, before a language is chosen: English first, then Persian.
LANG_PICK = ("<b>Choose your language⚙️</b>\n<i>Select the language the bot will use.</i>\n\n"
             + RLM + "<b>زبان خود را انتخاب کنید</b>\n" + RLM + "<i>زبان مورد استفاده‌ی ربات را انتخاب نمایید.</i>")
