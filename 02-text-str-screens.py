# -*- coding: utf-8 -*-
"""متن صفحه‌های اصلی: منو، حساب، راهنما، کسب استارز، دعوت + برچسب‌های نوع/وضعیت + share_text و دلایل بازگشت (r_*).
ادغام‌شده در S واحد؛ برای تغییر لحن منو/حساب/راهنما این‌جا.
Core screen texts: menu, account, help, earn, referral + type/status labels + share text + reversal reasons.

الگوی صفحه / Screen pattern: عنوان ایموجی‌دار + زیرعنوان کوتاه + بدنه در <blockquote> + یک اقدام بعدی روشن.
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
    "share_text": ("🎁 Free growth for your Telegram channel: do quick tasks, earn Stars, and spend them on real members, reactions and views. No payment, no catch.",
              "🎁 رشد رایگان کانال تلگرام: تسک‌های ساده انجام بده، استارز بگیر و با آن عضو، ریکشن و ویو واقعی بگیر. بدون پرداخت، بدون شرط."),
    "r_stopped": ("The order was stopped before verification, so the spot was returned.",
              "سفارش قبل از تأیید متوقف شد و ظرفیتش برگشت."),
    "r_paused": ("The order is paused.",
              "سفارش متوقف شده است."),
    "r_no_increase": ("No verifiable increase in the count arrived within the time limit.",
              "تا پایان مهلت، افزایش قابل‌تأییدی در شمارش ثبت نشد."),
    "r_left": ("You left the channel or removed your reaction, so the Stars for this task were reversed.",
              "از کانال خارج شدی یا واکنشت را برداشتی؛ استارز این تسک برگشت داده شد."),
    "menu": ("<b>✨ {brand}</b>\n<i>Grow your channel for free 🚀</i>\n"
        "<blockquote>💰 <b>Balance:</b> <code>{points}</code> ⭐{hold}</blockquote>\n"
        "Hey {name}! 👋 Ready to grow?\n\n"
        "1️⃣ Do quick tasks → earn Stars ⭐\n"
        "2️⃣ Spend Stars → members, reactions & views 📈\n"
        "3️⃣ Grab the free daily gift 🎁\n\n"
        "✅ Free · ✅ Real users · ✅ Fair prices",
        "<b>✨ {brand}</b>\n<i>کانالت را رایگان رشد بده 🚀</i>\n"
        "<blockquote>💰 <b>موجودی:</b> <code>{points}</code> ⭐{hold}</blockquote>\n"
        "سلام {name}! 👋 آماده‌ی رشدی؟\n\n"
        "1️⃣ تسک‌های سریع بزن ← استارز بگیر ⭐\n"
        "2️⃣ استارز خرج کن ← عضو، ریکشن و ویو بگیر 📈\n"
        "3️⃣ هدیه‌ی روزانه‌ی رایگان را بگیر 🎁\n\n"
        "✅ رایگان · ✅ کاربر واقعی · ✅ قیمت منصفانه"),
    "app_open": ("<b>🚀 {brand} App</b>\nTasks, daily gift, lucky wheel, levels and your orders — all in one place. Tap below to open it.",
        "<b>🚀 اپ {brand}</b>\nتسک‌ها، هدیه‌ی روزانه، گردونه‌ی شانس، لول‌ها و سفارش‌هایت همه در یک صفحه. برای ورود دکمه‌ی زیر را بزن."),
    "hold_line": ("\n<b>⏳ Pending review:</b> <code>{hold}</code> ⭐",
        "\n<b>⏳ در انتظار تأیید:</b> <code>{hold}</code> ⭐"),
    "help": ("<b>📘 Help</b>\n<i>How {brand} works</i>\n\n"
        "<b>⭐ Earn Stars</b>\n"
        "<blockquote>Pick a task in the showcase channel, do it, then tap <b>Claim reward</b> under the post and confirm here.\n\n"
        "<b>Join</b> — {r_join} ⭐. Membership is checked automatically; the reward lands instantly.\n"
        "<b>Reaction</b> — {r_react} ⭐. Checked per user in groups, and by the count increase in channels.\n"
        "<b>View</b> — {r_view} ⭐. Paid after the required waiting time.</blockquote>\n"
        "<b>🛒 Place an order</b>\n"
        "<blockquote>Pick a type, send the destination link and the quantity. You always see the cost before paying. "
        "For join and group-reaction tasks, keep the bot as an admin of the destination until the order ends.</blockquote>\n"
        "<b>👥 Invite friends</b>\n"
        "<blockquote>{ref_join} ⭐ when a friend joins, plus {ref_active} ⭐ more once they become active "
        "({ref_tasks} verified join or reaction tasks).</blockquote>\n"
        "<b>🎁 Daily rewards</b>\n"
        "<blockquote>Collect the daily gift every day — longer streaks pay more. Finish one task to unlock a free 🎰 spin. "
        "🏆 The weekly top earners and top inviters split the prizes, and higher levels unlock bigger gifts and higher daily limits.</blockquote>\n"
        "<b>⚖️ Fair-play rules</b>\n"
        "<blockquote>Each order counts once per person. Leaving a channel or removing a reaction during the "
        "{hold_h}-hour review reverses the reward and adds one warning. After {strike_limit} warnings, task completion is disabled.</blockquote>\n"
        "<blockquote expandable><b>❤️‍🔥 About channel reactions</b>\n"
        "Channel reactions are verified by the increase in the post's total count — this measures how many reactions were added, "
        "not who added them. Telegram may deliver count updates a few minutes late.</blockquote>",
        "<b>📘 راهنما</b>\n<i>ممبرلند چطور کار می‌کند؟</i>\n\n"
        "<b>⭐ کسب استارز</b>\n"
        "<blockquote>از کانال ویترین یک تسک انتخاب کن، انجامش بده، بعد زیر همان پست <b>دریافت پاداش</b> را بزن و اینجا تأیید کن.\n\n"
        "<b>عضویت</b> — {r_join} ⭐. عضویت خودکار چک می‌شود و پاداش فوری می‌نشیند.\n"
        "<b>واکنش</b> — {r_react} ⭐. در گروه تکی بررسی می‌شود و در کانال با افزایش شمارش.\n"
        "<b>بازدید</b> — {r_view} ⭐. بعد از گذراندن زمان انتظار پرداخت می‌شود.</blockquote>\n"
        "<b>🛒 ثبت سفارش</b>\n"
        "<blockquote>نوع را انتخاب کن، لینک مقصد و تعداد را بفرست. هزینه را همیشه قبل از پرداخت می‌بینی. "
        "برای عضویت و واکنشِ گروه، ربات را تا پایان سفارش ادمین مقصد نگه دار.</blockquote>\n"
        "<b>👥 دعوت دوستان</b>\n"
        "<blockquote>با ورود هر دوست {ref_join} ⭐ بگیر و وقتی فعال شد ({ref_tasks} تسک تأییدشده‌ی عضویت یا واکنش) "
        "{ref_active} ⭐ دیگر بگیر.</blockquote>\n"
        "<b>🎁 پاداش‌های روزانه</b>\n"
        "<blockquote>هر روز هدیه‌ی روزانه را بگیر؛ استریک طولانی‌تر، پاداش بیشتر. با یک تسک در روز، یک چرخش رایگان 🎰 باز می‌شود. "
        "🏆 برترین‌های هفته در درآمد و دعوت جایزه می‌گیرند و لول بالاتر یعنی هدیه‌ی بزرگ‌تر و سقف روزانه‌ی بیشتر.</blockquote>\n"
        "<b>⚖️ قوانین بازی جوانمردانه</b>\n"
        "<blockquote>هر سفارش برای هر نفر یک بار حساب می‌شود. اگر در {hold_h} ساعتِ بررسی از کانال خارج شوی یا واکنش را برداری، "
        "پاداش برمی‌گردد و یک اخطار ثبت می‌شود. بعد از {strike_limit} اخطار، انجام تسک غیرفعال می‌شود.</blockquote>\n"
        "<blockquote expandable><b>❤️‍🔥 درباره‌ی واکنش در کانال</b>\n"
        "واکنش‌های کانال با افزایش شمارش کل پست تأیید می‌شوند؛ یعنی تعداد واکنش‌های اضافه‌شده ملاک است، نه هویت فرد. "
        "ممکن است تلگرام به‌روزرسانی شمارش را چند دقیقه دیر برساند.</blockquote>"),
    "account": ("<b>👤 Account</b>\n<i>Your balance and activity</i>\n"
        "<blockquote>💰 <b>Balance:</b> <code>{points}</code> ⭐{hold}\n"
        "📈 <b>Total earned:</b> <code>{earned}</code> ⭐</blockquote>\n"
        "<blockquote>👥 <b>Invited:</b> <code>{refs}</code> ({ref_active} active)\n"
        "🛒 <b>Active orders:</b> <code>{active}</code> / {max_active}\n"
        "⚠️ <b>Warnings:</b> <code>{strikes}</code> / {strike_limit}</blockquote>",
        "<b>👤 حساب کاربری</b>\n<i>موجودی و فعالیت تو</i>\n"
        "<blockquote>💰 <b>موجودی:</b> <code>{points}</code> ⭐{hold}\n"
        "📈 <b>مجموع درآمد:</b> <code>{earned}</code> ⭐</blockquote>\n"
        "<blockquote>👥 <b>دعوت‌شده:</b> <code>{refs}</code> نفر ({ref_active} فعال)\n"
        "🛒 <b>سفارش فعال:</b> <code>{active}</code> از {max_active}\n"
        "⚠️ <b>اخطار:</b> <code>{strikes}</code> از {strike_limit}</blockquote>"),
    "earn": ("<b>⭐ Earn Stars</b>\n<i>Tasks live in the showcase channel</i>\n"
        "<blockquote><b>1.</b> Pick a task and do it.\n"
        "<b>2.</b> Tap <b>Claim reward</b> under the same post.\n"
        "<b>3.</b> Confirm here — done!</blockquote>\n"
        "The reward is paid automatically after the check.",
        "<b>⭐ کسب استارز</b>\n<i>تسک‌ها در کانال ویترین منتشر می‌شوند</i>\n"
        "<blockquote><b>1.</b> یک تسک را انتخاب و انجام بده.\n"
        "<b>2.</b> زیر همان پست «دریافت پاداش» را بزن.\n"
        "<b>3.</b> همین‌جا تأیید کن — تمام!</blockquote>\n"
        "پاداش بعد از بررسی خودکار، مستقیم به موجودی‌ات اضافه می‌شود."),
    "earn_unset": ("<b>⭐ Showcase is warming up</b>\n\nThe task channel isn't ready yet. Please check back a little later.",
        "<b>⭐ ویترین هنوز آماده نیست</b>\n\nکانال تسک‌ها هنوز تنظیم نشده است. چند دقیقه‌ی دیگر دوباره سر بزن."),
    "ref": ("<b>👥 Invite friends</b>\n<i>Get paid twice for every friend</i>\n"
        "<blockquote><b>1.</b> They join with your link — <code>{join}</code> ⭐\n"
        "<b>2.</b> They turn active ({tasks} join or reaction tasks) — <code>{active}</code> ⭐</blockquote>\n"
        "Each active friend is worth <code>{total}</code> ⭐ in total.\n"
        "<blockquote>👥 <b>Invited:</b> <code>{count}</code>\n"
        "✅ <b>Active:</b> <code>{active_count}</code>\n"
        "💰 <b>Referral earnings:</b> <code>{earned}</code> ⭐</blockquote>{friends}{capnote}\n\n"
        "<b>🔗 Your personal link</b>\n{link}",
        "<b>👥 دعوت دوستان</b>\n<i>به‌ازای هر دوست، دو بار پاداش بگیر</i>\n"
        "<blockquote><b>1.</b> با لینک تو وارد می‌شود — <code>{join}</code> ⭐\n"
        "<b>2.</b> فعال می‌شود ({tasks} تسک عضویت یا واکنش) — <code>{active}</code> ⭐</blockquote>\n"
        "هر دوستِ فعال در مجموع <code>{total}</code> ⭐ برایت می‌ارزد.\n"
        "<blockquote>👥 <b>دعوت‌شده:</b> <code>{count}</code> نفر\n"
        "✅ <b>فعال:</b> <code>{active_count}</code> نفر\n"
        "💰 <b>درآمد دعوت:</b> <code>{earned}</code> ⭐</blockquote>{friends}{capnote}\n\n"
        "<b>🔗 لینک اختصاصی تو</b>\n{link}"),
    "ref_friends": ("\n\n<b>🆕 Latest invites</b>\n<blockquote>{rows}</blockquote>",
        "\n\n<b>🆕 آخرین دعوت‌ها</b>\n<blockquote>{rows}</blockquote>"),
    "ref_row": ("• {name} — {state}",
        "• {name} — {state}"),
    "ref_state_active": ("✅ Active",
        "✅ فعال"),
    "ref_state_progress": ("⏳ {n}/{total} tasks",
        "⏳ {n} از {total} تسک"),
    "ref_cap": ("\n\n<i>⚠️ Today's join-reward cap is used up. It resets tomorrow (UTC).</i>",
        "\n\n<i>⚠️ سقف پاداشِ ورودِ امروز پر شده است؛ فردا (به وقت UTC) دوباره فعال می‌شود.</i>"),
    "ref_link_missing": ("<i>🔗 Your link is temporarily unavailable — please try again in a moment.</i>",
        "<i>🔗 لینک دعوت موقتاً در دسترس نیست؛ چند لحظه‌ی دیگر دوباره امتحان کن.</i>"),
    "n_ref_join": ("<b>👥 New referral!</b>\n<blockquote>{name} just joined with your link.\n"
        "💰 <b>Reward:</b> <code>+{bonus}</code> ⭐</blockquote>\n"
        "Once they finish {tasks} tasks, you get {active_bonus} ⭐ more.",
        "<b>👥 دعوت جدید!</b>\n<blockquote>{name} با لینک تو وارد ربات شد.\n"
        "💰 <b>پاداش:</b> <code>+{bonus}</code> ⭐</blockquote>\n"
        "وقتی {tasks} تسک انجام دهد، {active_bonus} ⭐ دیگر هم می‌گیری."),
    "n_ref_active": ("<b>✅ Referral activated!</b>\n<blockquote>{name} finished {tasks} tasks.\n"
        "💰 <b>Reward:</b> <code>+{bonus}</code> ⭐</blockquote>",
        "<b>✅ دعوتت فعال شد!</b>\n<blockquote>{name} {tasks} تسک انجام داد.\n"
        "💰 <b>پاداش:</b> <code>+{bonus}</code> ⭐</blockquote>"),
})
