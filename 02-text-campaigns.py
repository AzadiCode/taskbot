# -*- coding: utf-8 -*-
# 02-text-campaigns.py — متن مراحل ثبت سفارش (کمپین)، سفارش‌های من، پایش واکنش
# ویرایش این فایل وقتی: هر متن/مرحله‌ی ثبت سفارش
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

S.update({
    # ───────── Create-campaign flow ─────────
    "new": (
        "<b>📈 New order</b> · step 1/3\n"
        "What do you want to get?\n"
        "<i>Price per unit is on each button.</i>",
        "<b>📈 سفارش جدید</b> · مرحله 1 از 3\n"
        "چه چیزی می‌خواهید؟\n"
        "<i>قیمت هر واحد روی دکمه‌ها نوشته شده.</i>"),
    "admin_step": (
        "<b>Step 1 · Add the bot as admin</b>\n\n"
        "1️⃣ Tap the button below and choose your channel or group.\n"
        "2️⃣ Confirm the admin permissions.\n"
        "3️⃣ Come back here and tap <b>Done</b>.\n"
        "<blockquote>⚠️ Keep the bot as admin until your order is fully completed. If you remove it earlier, the order pauses.</blockquote>",
        "<b>مرحله ۱ · ادمین کردن ربات</b>\n\n"
        "1️⃣ دکمه‌ی زیر را بزنید و کانال یا گروه خود را انتخاب کنید.\n"
        "2️⃣ دسترسی‌های ادمین را تأیید کنید.\n"
        "3️⃣ به همین‌جا برگردید و روی <b>انجام شد</b> بزنید.\n"
        "<blockquote>⚠️ تا پایان کامل سفارش، ربات را ادمین نگه دارید. اگر زودتر حذفش کنید، سفارش متوقف می‌شود.</blockquote>"),
    "ask_desc_skipped": ("Description skipped ✓", "توضیحی ثبت نشد ✓"),
    "ask_desc": (
        "<b>Short description</b> <i>(optional)</i>\n\nWrite up to 2 short lines about your channel or task. It is shown together with your task.\n"
        "<i>Max 100 characters, no links.</i>",
        "<b>توضیح کوتاه</b> <i>(اختیاری)</i>\n\nحداکثر دو خط کوتاه درباره‌ی کانال یا تسکتان بنویسید؛ همراه تسک نمایش داده می‌شود.\n"
        "<i>حداکثر ۱۰۰ کاراکتر، بدون لینک.</i>"),
    "prompt_join": (
        "<b>📈 Get members</b> · step 2/3\n"
        "\n"
        "1️⃣ Add the bot as admin (buttons below)\n"
        "2️⃣ Send your channel or group, e.g. <code>@mychannel</code>\n"
        "\n"
        "<i>Public only · Stars are charged after you confirm.</i>\n"
        "<blockquote>⚠️ Keep the bot as admin until the order ends.</blockquote>",
        "<b>📈 دریافت عضو</b> · مرحله 2 از 3\n"
        "\n"
        "1️⃣ ربات را ادمین کنید (دکمه‌های زیر)\n"
        "2️⃣ آیدی یا لینک را بفرستید؛ مثل <code>@mychannel</code>\n"
        "\n"
        "<i>فقط عمومی · استارز بعد از تأیید نهایی کم می‌شود.</i>\n"
        "<blockquote>⚠️ تا پایان سفارش، ربات را ادمین نگه دارید.</blockquote>"),
    "prompt_react": (
        "<b>📈 Get reactions</b> · step 2/3\n"
        "\n"
        "1️⃣ Add the bot as admin (buttons below)\n"
        "2️⃣ Send the post link, e.g. <code>https://t.me/channel/123</code> (or forward the post)\n"
        "\n"
        "<i>For groups send the message link · Stars are charged after you confirm.</i>\n"
        "<blockquote>⚠️ Keep the bot as admin until the order ends.</blockquote>",
        "<b>📈 دریافت ریکشن</b> · مرحله 2 از 3\n"
        "\n"
        "1️⃣ ربات را ادمین کنید (دکمه‌های زیر)\n"
        "2️⃣ لینک پست را بفرستید؛ مثل <code>https://t.me/channel/123</code> (یا پست را فوروارد کنید)\n"
        "\n"
        "<i>برای گروه، لینک پیام را بفرستید · استارز بعد از تأیید نهایی کم می‌شود.</i>\n"
        "<blockquote>⚠️ تا پایان سفارش، ربات را ادمین نگه دارید.</blockquote>"),
    "prompt_post": (
        "<b>📈 Get views</b> · step 2/3\n"
        "\n"
        "Send the post link, e.g. <code>https://t.me/channel/123</code>\n"
        "<i>Stars are charged after you confirm.</i>",
        "<b>📈 دریافت ویو</b> · مرحله 2 از 3\n"
        "\n"
        "لینک پست را بفرستید؛ مثل <code>https://t.me/channel/123</code>\n"
        "<i>استارز بعد از تأیید نهایی کم می‌شود.</i>"),
    "err_link_join": (
        "<b>❌ Invalid link</b>\n"
        "Send it like <code>@username</code> or <code>t.me/username</code>.",
        "<b>❌ لینک نامعتبر است</b>\n"
        "مثل <code>@username</code> یا <code>t.me/username</code> بفرستید."),
    "err_link_post": (
        "<b>❌ Invalid link</b>\n"
        "Format: <code>https://t.me/username/123</code>",
        "<b>❌ لینک نامعتبر است</b>\n"
        "قالب درست: <code>https://t.me/username/123</code>"),
    "err_not_found": (
        "<b>❌ Not found</b>\n"
        "The channel or group must be public and have a username.",
        "<b>❌ پیدا نشد</b>\n"
        "کانال یا گروه باید عمومی و دارای آیدی باشد."),
    "err_not_admin": (
        "<b>❌ Bot is not an admin</b>\n"
        "Add @{bot} as admin of <b>{title}</b>, then send the link again.",
        "<b>❌ ربات ادمین نیست</b>\n"
        "ابتدا @{bot} را در «{title}» ادمین کنید، سپس لینک را دوباره بفرستید."),
    "err_count_admin": (
        "<b>❌ Bot is not an admin</b>\n"
        "Channel reactions are verified by the bot, so it must be an admin of <b>{title}</b>. Add it, then send the post link again.",
        "<b>❌ ربات ادمین نیست</b>\n"
        "برای بررسی ریکشن کانال، ربات باید در «{title}» ادمین باشد. ادمینش کنید و لینک پست را دوباره بفرستید."),
    "err_react_dest": ("<b>Unsupported destination</b>\nReaction tasks require a channel where the bot is an administrator, "
                       "or a group where the bot is an administrator.",
                       "<b>مقصد پشتیبانی نمی‌شود</b>\nتسک واکنش نیازمند کانالی است که ربات در آن ادمین باشد، "
                       "یا گروهی که ربات در آن ادمین است."),
    "err_forward_noid": ("<b>Post could not be identified</b>\nTelegram did not expose the public post ID. "
                         "Send the post link instead, or enter the @username and message number.",
                         "<b>پست شناسایی نشد</b>\nتلگرام شناسه‌ی عمومی پست را در اختیار ربات قرار نداد. "
                         "به‌جای آن لینک پست را ارسال کنید یا @username و شماره‌ی پیام را وارد نمایید."),
    "err_forward_group": ("<b>Forwarded group message</b>\nTelegram does not include the original message ID of group forwards. "
                          "To verify reactions on the exact message, send the message link.",
                          "<b>پیام فورواردشده‌ی گروه</b>\nتلگرام شناسه‌ی پیام اصلی گروه را در فوروارد ارائه نمی‌دهد. "
                          "برای بررسی دقیق واکنش روی همان پیام، لینک پیام را ارسال کنید."),
    "err_forward_other": ("<b>Forward not recognized</b>\nThe source information is not enough to identify the post. "
                          "Send the post link. For private groups, Telegram may hide the original message ID.",
                          "<b>فوروارد شناسایی نشد</b>\nاطلاعات مبدأ برای شناسایی پست کافی نیست. "
                          "لینک پست را ارسال کنید. در گروه‌های خصوصی ممکن است تلگرام شناسه‌ی پیام اصلی را پنهان کند."),

    "baseline_wait": (
        "<b>⏳ Preparing monitoring</b>\n"
        "\n"
        "Add or remove a reaction on that post (or ask an admin to). Telegram sends the count within a few minutes, and you'll move on automatically.",
        "<b>⏳ آماده‌سازی پایش</b>\n"
        "\n"
        "روی همان پست یک ریکشن بزنید یا بردارید (یا از ادمین بخواهید). تلگرام ظرف چند دقیقه شمارش را می‌فرستد و خودکار به مرحله‌ی بعد می‌روید."),
    "baseline_pending": ("The count update has not arrived yet. Add or remove a reaction on the same post and wait a moment.",
                         "به‌روزرسانی شمارش هنوز نرسیده است. یک واکنش روی همان پست اضافه یا حذف کنید و کمی صبر نمایید."),
    "baseline_need_action": ("<b>Fresh count required</b>\nAdd or remove a reaction on the same post and wait for the update.",
                             "<b>شمارش تازه لازم است</b>\nیک واکنش به همان پست اضافه یا حذف کنید و منتظر به‌روزرسانی بمانید."),
    "baseline_restart": ("<b>Fresh count required</b>\nPlace the reaction order again from the menu.",
                         "<b>شمارش تازه لازم است</b>\nثبت سفارش واکنش را دوباره از منو آغاز کنید."),
    "window_ready": (
        "<b>✅ Monitoring ready</b>\n"
        "<blockquote>📊 Current reactions: <code>{total}</code></blockquote>\n"
        "Choose the time limit for each task:",
        "<b>✅ پایش آماده است</b>\n"
        "<blockquote>📊 ریکشن‌های فعلی: <code>{total}</code></blockquote>\n"
        "مهلت انجام هر تسک را انتخاب کنید:"),
    "window_received": (
        "<b>✅ Count received</b>\n"
        "<blockquote>📊 Reactions: <code>{total}</code></blockquote>\n"
        "Choose the time limit for each task:",
        "<b>✅ شمارش دریافت شد</b>\n"
        "<blockquote>📊 ریکشن‌ها: <code>{total}</code></blockquote>\n"
        "مهلت انجام هر تسک را انتخاب کنید:"),
    "window_hint": ("Choose the time limit using the buttons: 2 or 5 minutes.",
                    "مهلت را با دکمه‌ها انتخاب کنید: 2 یا 5 دقیقه."),
    "qty_prompt": (
        "<b>📦 Quantity</b> · step 3/3\n"
        "Tap a button or send a number (1 to {max}).\n"
        "<blockquote>💰 Balance: <code>{points}</code> · per unit: <code>{cost}</code> Stars</blockquote>",
        "<b>📦 تعداد</b> · مرحله 3 از 3\n"
        "دکمه‌ای بزنید یا عدد بفرستید (1 تا {max}).\n"
        "<blockquote>💰 موجودی: <code>{points}</code> · هر واحد: <code>{cost}</code> استارز</blockquote>"),
    "qty_insufficient": (
        "<b>💰 Not enough Stars</b>\n"
        "Balance: <code>{points}</code> · per unit: <code>{cost}</code> Stars\n"
        "Earn Stars with tasks or by inviting friends.",
        "<b>💰 موجودی کافی نیست</b>\n"
        "موجودی: <code>{points}</code> · هر واحد: <code>{cost}</code> استارز\n"
        "با تسک یا دعوت دوستان استارز بگیرید."),
    "qty_nan": ("Please send a number only.", "لطفاً فقط یک عدد ارسال کنید."),
    "qty_range": ("The number must be between 1 and {max}.", "عدد باید بین 1 تا {max} باشد."),
    "summary": (
        "<b>🧾 Confirm order</b>\n"
        "<blockquote>{type} · {title}\n"
        "📦 Quantity: <code>{qty}</code>\n"
        "💰 Cost: <code>{total}</code> Stars\n"
        "🔍 Check: {how}</blockquote>{admin_note}",
        "<b>🧾 تأیید سفارش</b>\n"
        "<blockquote>{type} · {title}\n"
        "📦 تعداد: <code>{qty}</code>\n"
        "💰 هزینه: <code>{total}</code> استارز\n"
        "🔍 روش تأیید: {how}</blockquote>{admin_note}"),
    "summary_admin": (
        "\n"
        "<i>⚠️ Keep the bot as admin until the order ends, or it pauses.</i>",
        "\n"
        "<i>⚠️ تا پایان سفارش ربات را ادمین نگه دارید، وگرنه سفارش متوقف می‌شود.</i>"),
    "how_join": (
        "Automatic, re-checked at the end of the review period",
        "خودکار، با بازبینی در پایان دوره"),
    "how_view": (
        "Time-based",
        "زمانی"),
    "how_react_auto": (
        "Per user (group)",
        "فردی (گروه)"),
    "how_react_count": (
        "Channel count · {window} limit",
        "شمارشی کانال · مهلت {window}"),
    "published": (
        "<b>✅ Order placed</b>\n"
        "Your task is live in the showcase and rewards are paid automatically.\n"
        "Track it under <b>My orders</b>.",
        "<b>✅ سفارش ثبت شد</b>\n"
        "تسک شما در ویترین منتشر شد و پاداش‌ها خودکار پرداخت می‌شود.\n"
        "پیشرفت را از «سفارش‌های من» ببینید."),
    "publish_failed": (
        "<b>Order not placed — cost refunded</b>\n\nThe bot administrator must set <code>TASKS_CHANNEL</code>, "
        "add the bot to the showcase channel as an administrator and allow it to post and edit messages.\n\n"
        "You can place the order again once the showcase is ready. Your Stars have been returned.",
        "<b>سفارش ثبت نشد — هزینه بازگردانده شد</b>\n\nمدیر ربات باید متغیر <code>TASKS_CHANNEL</code> را تنظیم کند، "
        "ربات را در کانال ویترین ادمین نماید و دسترسی ارسال و ویرایش پیام را فعال کند.\n\n"
        "پس از آماده شدن ویترین می‌توانید سفارش را دوباره ثبت کنید. استارز‌های شما بازگردانده شده است."),

    # ───────── My campaigns ─────────
    "my": (
        "<b>📋 My orders</b>\n"
        "\n"
        "{rows}",
        "<b>📋 سفارش‌های من</b>\n"
        "\n"
        "{rows}"),
    "my_empty": (
        "<b>📋 My orders</b>\n"
        "You have no orders yet.",
        "<b>📋 سفارش‌های من</b>\n"
        "هنوز سفارشی ندارید."),
    "my_row": ("<b>{n}.</b> {type} — {title}\n{bar} <code>{done}/{target}</code> · {state}{pending}",
               "<b>{n}.</b> {type} — {title}\n{bar} <code>{done}/{target}</code> · {state}{pending}"),
    "my_pending": (" · {p} pending", " · {p} در انتظار"),
    "cancel_ask": (
        "<b>Cancel order?</b>\n"
        "The remaining capacity is cancelled and its cost refunded.",
        "<b>لغو سفارش؟</b>\n"
        "ظرفیت باقی‌مانده لغو و هزینه‌اش برگردانده می‌شود."),

    # ───────── Reaction monitor ─────────
    "rw_head": ("<b>Reaction monitor</b>\n<i>Updates arrive only when a count changes. Telegram may group or delay them by a few minutes.</i>\n\n{rows}",
                "<b>پایش واکنش‌ها</b>\n<i>به‌روزرسانی‌ها فقط هنگام تغییر شمارش می‌رسند و ممکن است تلگرام آن‌ها را گروهی یا با چند دقیقه تأخیر ارسال کند.</i>\n\n{rows}"),
    "rw_empty": ("<b>Reaction monitor</b>\n\nNo posts are monitored yet. A channel post is added here when you place a reaction order.",
                 "<b>پایش واکنش‌ها</b>\n\nهنوز پستی برای پایش ثبت نشده است. با ثبت سفارش واکنش، پست کانال به این فهرست افزوده می‌شود."),
    "rw_row": ("<b>{title}</b> — post <code>{mid}</code>\n<blockquote><b>Count:</b> <code>{total}</code>\n"
               "<b>Last update:</b> {age}\n<b>Delivery delay:</b> {delay}{extra}</blockquote>",
               "<b>{title}</b> — پست <code>{mid}</code>\n<blockquote><b>شمارش:</b> <code>{total}</code>\n"
               "<b>آخرین به‌روزرسانی:</b> {age}\n<b>تأخیر دریافت:</b> {delay}{extra}</blockquote>"),
    "rw_top": ("\n<b>Top reactions:</b> {list}", "\n<b>پرتکرارترین واکنش‌ها:</b> {list}"),
    "rw_camp": ("\n<b>Active order:</b> {target} requested · {remaining} left · {window}{delta}",
                "\n<b>سفارش فعال:</b> {target} عدد · {remaining} باقی‌مانده · {window}{delta}"),
    "rw_delta": (" · change since start {delta}", " · تغییر از شروع سفارش {delta}"),
    "rw_age": ("{m} min {s} s ago", "{m} دقیقه و {s} ثانیه پیش"),
    "rw_age_none": ("no update yet", "هنوز به‌روزرسانی نرسیده"),
    "rw_delay": ("about {d} s", "حدود {d} ثانیه"),
    "hub": (
        "<b>📈 Grow your channel</b>\n"
        "Place a new order or check your orders.",
        "<b>📈 رشد کانال</b>\n"
        "سفارش جدید ثبت کنید یا وضعیت سفارش‌ها را ببینید."),
})
