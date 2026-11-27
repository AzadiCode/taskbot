# -*- coding: utf-8 -*-
"""متن‌های ویزارد ثبت سفارش: انتخاب نوع، مرحله‌ی ادمین، لینک، توضیح، تعداد، پنجره‌ی ریکشن، خلاصه/تأیید،
سفارش‌های من و لغو. مراحل و state machine در 07-order-flow.py است؛ این‌جا فقط نمایش.
Order-wizard texts: type picker, admin step, link, description, quantity, reaction window, summary/confirm, my orders, cancel.

سبک / Style: هر مرحله = نشانگر کوتاه + یک سؤال + یک مثال + حداکثر یک خط نکته.
نشانگر مرحله / step marker: «مرحله X/5» + نوار ▰▱. نقشه‌ی مراحل:
  join/react-auto : 1 نوع → 2 ادمین → 3 لینک → 4 توضیح → 5 تعداد → کارت تأیید
  react-count     : 1 نوع → 2 لینک پست → 3 پنجره → 4 توضیح → 5 تعداد → کارت تأیید
  view            : 1 نوع → 2 لینک پست → 3 توضیح → 4 تعداد → کارت تأیید"""

from bot_text_i18n import register_strings

register_strings({   # ─── ویزارد ثبت سفارش ───
    "new": ("<b>🛒 New order</b> · step 1/5 ▱▱▱▱▱\n\nWhat do you want to get? The price per unit is on each button 👇",
        "<b>🛒 سفارش جدید</b> · مرحله 1/5 ▱▱▱▱▱\n\nچه چیزی می‌خواهید؟ قیمت هر واحد روی دکمه‌ها نوشته شده 👇"),
    "admin_step": ("<b>➕ Step 2/5 ▰▱▱▱▱ — add the bot as admin</b>\n\n"
        "1️⃣ Tap a button below and pick your channel/group.\n"
        "2️⃣ Approve the admin permissions.\n"
        "3️⃣ Come back and tap <b>✅ Done</b>.\n\n"
        "⚠️ Keep the bot as admin until the order ends.",
        "<b>➕ مرحله 2/5 ▰▱▱▱▱ — ادمین کردن ربات</b>\n\n"
        "1️⃣ یکی از دکمه‌های زیر را بزنید و کانال یا گروه‌تان را انتخاب کنید.\n"
        "2️⃣ دسترسی ادمین را تأیید کنید.\n"
        "3️⃣ برگردید و «✅ انجام شد» را بزنید.\n\n"
        "⚠️ تا پایان سفارش، ربات را ادمین نگه دارید."),
    "ask_desc_skipped": ("⏭ Skipped — no description.", "⏭ اوکی، توضیحی ثبت نشد."),
    "ask_desc": ("<b>✏️ Step 4/5 ▰▰▰▱▱ — short description</b> <i>(optional)</i>\n\n"
        "Write 1–2 short lines about your channel (max 100 chars, no links) — or tap <b>⏭ Skip</b>.",
        "<b>✏️ مرحله 4/5 ▰▰▰▱▱ — توضیح کوتاه</b> <i>(اختیاری)</i>\n\n"
        "یک‌دو خط درباره‌ی کانال‌تان بنویسید (حداکثر 100 کاراکتر، بدون لینک)؛ یا «⏭ رد کردن» را بزنید."),
    "prompt_join": ("<b>🔗 Step 3/5 ▰▰▱▱▱ — channel or group link</b>\n\n"
        "Send the public @username — for example <code>@mychannel</code>.\n"
        "💡 Nothing is charged until you confirm the summary.",
        "<b>🔗 مرحله 3/5 ▰▰▱▱▱ — لینک کانال یا گروه</b>\n\n"
        "آیدی عمومی را بفرستید؛ مثال: <code>@mychannel</code>\n"
        "💡 تا تأیید نهایی، چیزی کسر نمی‌شود."),
    "prompt_react": ("<b>🔗 Step 3/5 ▰▰▱▱▱ — post link</b>\n\n"
        "Send the post link — for example <code>https://t.me/channel/123</code> — or just forward the post here.",
        "<b>🔗 مرحله 3/5 ▰▰▱▱▱ — لینک پست</b>\n\n"
        "لینک پست را بفرستید؛ مثال: <code>https://t.me/channel/123</code>\n"
        "یا پست را همین‌جا فوروارد کنید."),
    "prompt_post": ("<b>🔗 Step 2/5 ▰▱▱▱▱ — destination post</b>\n\n"
        "Send the post link — for example <code>https://t.me/channel/123</code>.",
        "<b>🔗 مرحله 2/5 ▰▱▱▱▱ — پست مقصد</b>\n\n"
        "لینک پست را بفرستید؛ مثال: <code>https://t.me/channel/123</code>."),
    "err_link_join": ("❌ That link doesn't work here.\nSend <code>@username</code> — like <code>@mychannel</code>.",
        "❌ این لینک قابل قبول نیست.\n<code>@username</code> بفرستید — مثلاً <code>@mychannel</code>."),
    "err_link_post": ("❌ That link doesn't work here.\nThe right format is <code>https://t.me/username/123</code>.",
        "❌ این لینک قابل قبول نیست.\nقالب درست: <code>https://t.me/username/123</code>"),
    "err_not_found": ("❌ Destination not found.\nIt must be a public channel or group with a username.",
        "❌ مقصد پیدا نشد.\nمقصد باید کانال یا گروهی عمومی با آیدی باشد."),
    "err_not_admin": ("❌ The bot is not an admin there yet.\nAdd @{bot} as an administrator of <b>{title}</b>, then send the link again.",
        "❌ ربات هنوز ادمین آن‌جا نیست.\nربات @{bot} را در «{title}» ادمین کنید و بعد لینک را دوباره بفرستید."),
    "err_count_admin": ("❌ Count-based verification needs the bot as an admin of <b>{title}</b>.\nAdd it as admin, then send the post link again.",
        "❌ تأیید شمارشی نیاز دارد ربات در «{title}» ادمین باشد.\nربات را ادمین کنید و بعد لینک پست را دوباره بفرستید."),
    "err_react_dest": ("❌ This destination isn't supported for reactions.\nReaction tasks need a channel or group where the bot is an administrator.",
        "❌ این مقصد برای واکنش پشتیبانی نمی‌شود.\nتسک واکنش به کانال یا گروهی نیاز دارد که ربات در آن ادمین باشد."),
    "err_forward_noid": ("❌ Couldn't identify that post.\nSend the post link instead, or the @username plus the message number.",
        "❌ پست شناسایی نشد.\nلینک پست را بفرستید، یا آیدی و شماره‌ی پیام را بنویسید."),
    "err_forward_group": ("❌ Group forwards don't carry the original message ID.\nTo verify the exact message, send its link.",
        "❌ فورواردِ گروه شناسه‌ی پیام اصلی را ندارد.\nبرای بررسی دقیق همان پیام، لینکش را بفرستید."),
    "err_forward_other": ("❌ Not enough info in that forward to find the post.\nSend the post link.",
        "❌ از این فوروارد نمی‌شود پست را پیدا کرد.\nلینک پست را بفرستید."),
    "baseline_wait": ("<b>⏳ Step 3/5 ▰▰▱▱▱ — waiting for a live count</b>\n\n"
        "Add or remove a reaction on the post, then wait a minute or two. As soon as Telegram delivers the count, we continue automatically.",
        "<b>⏳ مرحله 3/5 ▰▰▱▱▱ — منتظر شمارش زنده</b>\n\n"
        "روی پست یک واکنش اضافه یا حذف کنید و یکی‌دو دقیقه صبر کنید؛ به‌محض رسیدن شمارش از تلگرام، خودکار ادامه می‌دهیم."),
    "baseline_pending": ("⏳ The count update hasn't arrived yet. Add or remove a reaction on the same post and give it a moment.",
        "⏳ به‌روزرسانی شمارش هنوز نرسیده. روی همان پست یک واکنش اضافه یا حذف کنید و کمی صبر کنید."),
    "baseline_need_action": ("<b>⏳ Fresh count needed</b>\nAdd or remove a reaction on the same post, then wait for the update.",
        "<b>⏳ شمارش تازه لازم است</b>\nروی همان پست یک واکنش اضافه یا حذف کنید و منتظر به‌روزرسانی بمانید."),
    "baseline_restart": ("<b>⏳ Fresh count needed</b>\nPlease place the reaction order again from the menu.",
        "<b>⏳ شمارش تازه لازم است</b>\nلطفاً سفارش واکنش را دوباره از منو ثبت کنید."),
    "window_ready": ("<b>⏱ Step 3/5 ▰▰▱▱▱ — monitoring ready</b>\nCurrent count: <code>{total}</code> reactions\n\n"
        "Now pick the time limit each user gets to react:",
        "<b>⏱ مرحله 3/5 ▰▰▱▱▱ — پایش آماده است</b>\nشمارش فعلی: <code>{total}</code> واکنش\n\n"
        "حالا مهلت هر کاربر برای واکنش را انتخاب کنید:"),
    "window_received": ("<b>✅ Count received: <code>{total}</code></b>\n\nPick the time limit for each task:",
        "<b>✅ شمارش رسید: <code>{total}</code></b>\n\nمهلت انجام هر تسک را انتخاب کنید:"),
    "window_hint": ("⏱ Pick the time limit with the buttons: 15 seconds or 1 minute.",
        "⏱ مهلت را با دکمه‌ها انتخاب کنید: 15 ثانیه یا 1 دقیقه."),
    "qty_prompt": ("<b>🔢 Step 5/5 ▰▰▰▰▱ — quantity</b>\n\n"
        "How many? Send a number (1 to {max}) or tap an option below.\n"
        "💰 {cost} ⭐ per unit · Balance: {points} ⭐\n"
        "At max ({max}): {total_max} ⭐ → <code>{left_max}</code> ⭐ left",
        "<b>🔢 مرحله 5/5 ▰▰▰▰▱ — تعداد</b>\n\n"
        "چند واحد؟ عدد بفرستید (از 1 تا {max}) یا یک گزینه را بزنید.\n"
        "💰 هر واحد {cost} ⭐ · موجودی: {points} ⭐\n"
        "حداکثر ({max} واحد): {total_max} ⭐ → <code>{left_max}</code> ⭐ باقی می‌ماند"),
    "qty_insufficient": ("<b>❌ Not enough Stars</b>\nBalance: {points} ⭐ · one unit costs {cost} ⭐.\n"
        "💡 Earn Stars with a few tasks or invite friends.",
        "<b>❌ استارز کافی ندارید</b>\nموجودی: {points} ⭐ · هر واحد {cost} ⭐.\n"
        "💡 با چند تسک یا دعوت دوستان استارز جمع کنید."),
    "qty_nan": ("🔢 Numbers only, please — like <code>25</code>.", "🔢 لطفاً فقط عدد بفرستید — مثلاً <code>25</code>."),
    "qty_range": ("⚠️ The number must be between 1 and {max}.", "⚠️ عدد باید بین 1 و {max} باشد."),
    "summary": ("<b>🧾 Order summary</b>\n\n"
        "Type: {type}\n"
        "🎯 Target: {title}\n"
        "🔢 Quantity: <code>{qty}</code>\n"
        "💰 Cost: <code>{total}</code> ⭐ → <code>{left}</code> ⭐ left\n"
        "🔎 Verification: {how}{admin_note}\n\n"
        "Everything right? Tap <b>✅ Confirm & pay</b> 👇",
        "<b>🧾 خلاصه‌ی سفارش</b>\n\n"
        "نوع: {type}\n"
        "🎯 مقصد: {title}\n"
        "🔢 تعداد: <code>{qty}</code>\n"
        "💰 هزینه: <code>{total}</code> ⭐ → بعد از پرداخت: <code>{left}</code> ⭐\n"
        "🔎 روش تأیید: {how}{admin_note}\n\n"
        "درست است؟ «✅ تأیید و پرداخت» را بزنید 👇"),
    "summary_admin": ("\n<i>⚠️ Keep the bot as admin of the destination until the order ends.</i>",
        "\n<i>⚠️ ربات را تا پایان سفارش ادمین مقصد نگه دارید.</i>"),
    "how_join": ("Automatic membership check, re-checked at the end of the review period",
        "بررسی خودکار عضویت + بازبینی در پایان دوره‌ی بررسی"),
    "how_view": ("Time-based (views can't be verified precisely)",
        "زمانی (بازدید دقیقاً قابل راستی‌آزمایی نیست)"),
    "how_react_auto": ("Per-user reaction check (group)",
        "بررسی تکی واکنش در گروه"),
    "how_react_count": ("Channel count check, {window} limit",
        "بررسی شمارشی کانال با مهلت {window}"),
    "published": ("<b>🎉 Order placed!</b>\nYour task is live in the showcase channel. Track it anytime under <b>📋 My orders</b>.",
        "<b>🎉 سفارش ثبت شد!</b>\nتسک شما در کانال ویترین منتشر شد؛ پیشرفتش را هر وقت خواستید از «📋 سفارش‌های من» ببینید."),
    "publish_failed": ("<b>❌ Order not placed — Stars refunded</b>\nThe showcase channel isn't ready. Your Stars are back on your balance — please try again later.",
        "<b>❌ سفارش ثبت نشد — استارزها برگشت</b>\nکانال ویترین آماده نیست؛ استارزهای شما به موجودی‌تان برگشت. کمی بعد دوباره تلاش کنید."),
    "my": ("<b>📋 My orders</b>\n\n{rows}",
        "<b>📋 سفارش‌های من</b>\n\n{rows}"),
    "my_empty": ("<b>📋 My orders</b>\n\nNothing here yet — your first order is one tap away.",
        "<b>📋 سفارش‌های من</b>\n\nهنوز سفارشی ندارید؛ اولین سفارش‌تان را از منو ثبت کنید."),
    "my_row": ("<b>{n}.</b> {type} — {title}\n{bar} <code>{done}/{target}</code> · {state}{pending}",
        "<b>{n}.</b> {type} — {title}\n{bar} <code>{done}/{target}</code> · {state}{pending}"),
    "my_pending": (" · ⏳ {p} pending",
        " · ⏳ {p} در انتظار"),
    "cancel_ask": ("<b>⭕️ Cancel this order?</b>\nThe remaining capacity is cancelled and its cost returns to your balance.",
        "<b>⭕️ این سفارش لغو شود؟</b>\nظرفیت باقی‌مانده لغو و هزینه‌اش به موجودی‌تان برگشت داده می‌شود."),
    "a_step_expired": ("⏳ This step expired — please place the order again.", "⏳ این مرحله منقضی شد — لطفاً سفارش را دوباره ثبت کنید."),
    "a_window_bad": ("⏱ Invalid time limit.", "⏱ مهلت نامعتبر است."),
    "a_window_only": ("⏱ Only 15 seconds or 1 minute can be selected.", "⏱ فقط 15 ثانیه یا 1 دقیقه قابل انتخاب است."),
    "a_window_set": ("⏱ Time limit set to {window}.", "⏱ مهلت روی {window} تنظیم شد."),
    "a_count_stale": ("⏳ The count is outdated. Add or remove a reaction to refresh it.",
        "⏳ شمارش قدیمی است. برای تازه‌سازی، یک واکنش اضافه یا حذف کنید."),
    "a_max_active": ("⚠️ You can have at most {n} active orders. Finish or cancel one first.",
        "⚠️ حداکثر {n} سفارش فعال می‌توانید داشته باشید. اول یکی را تمام یا لغو کنید."),
    "a_no_funds": ("❌ Insufficient balance.", "❌ موجودی کافی نیست."),
    "a_admin_check_pre": ("⚠️ The destination check is temporarily unavailable. No Stars were charged — please try again.",
        "⚠️ بررسی ادمین مقصد موقتاً ممکن نیست. استارزی کسر نشد — دوباره تلاش کنید."),
    "a_admin_needed": ("❌ The bot must be an administrator of the destination until the order ends. No Stars were charged.",
        "❌ ربات باید تا پایان سفارش ادمین مقصد باشد. استارزی کسر نشد."),
    "a_baseline_stale": ("⏳ The baseline count is outdated. Send the post link again to refresh monitoring.",
        "⏳ شمارش پایه قدیمی است. برای تازه‌سازی پایش، لینک پست را دوباره بفرستید."),
    "a_showcase_down": ("❌ The showcase is unavailable right now.", "❌ ویترین در حال حاضر در دسترس نیست."),
    "a_my_empty": ("📋 You haven't placed any order yet.", "📋 هنوز سفارشی ثبت نکرده‌اید."),
    "a_published": ("🎉 Order placed!", "🎉 سفارش ثبت شد!"),
    "a_cancel_inactive": ("⚠️ This order is not active.", "⚠️ این سفارش فعال نیست."),
    "a_cancelled": ("⭕️ Cancelled — {n} ⭐ refunded.", "⭕️ لغو شد — {n} ⭐ برگشت داده شد."),
})
