# -*- coding: utf-8 -*-
"""متن‌های ویزارد ثبت سفارش: انتخاب نوع، مرحله‌ی ادمین، لینک، توضیح، تعداد، پنجره‌ی ریکشن، خلاصه/تأیید،
سفارش‌های من و لغو. مراحل و state machine در 07-order-flow.py است؛ این‌جا فقط نمایش.
Order-wizard texts: type picker, admin step, link, description, quantity, reaction window, summary/confirm, my orders, cancel.

نشانگر مرحله / step marker: «مرحله X/5» + نوار ▰▱. نقشه‌ی مراحل:
  join/react-auto : 1 نوع → 2 ادمین → 3 لینک → 4 توضیح → 5 تعداد → کارت تأیید
  react-count     : 1 نوع → 2 لینک پست → 3 پنجره → 4 توضیح → 5 تعداد → کارت تأیید
  view            : 1 نوع → 2 لینک پست → 3 توضیح → 4 تعداد → کارت تأیید"""

from bot_text_i18n import register_strings

register_strings({   # ─── ویزارد ثبت سفارش ───
    "new": ("<b>🛒 New order</b>\n<i>Step 1/5 · ▱▱▱▱▱ — what do you want to promote?</i>\n\n"
        "<blockquote>💰 The price per unit is on each button. Pick one to continue.</blockquote>",
        "<b>🛒 سفارش جدید</b>\n<i>مرحله 1/5 · ▱▱▱▱▱ — چه چیزی می‌خواهی سفارش بدهی؟</i>\n\n"
        "<blockquote>💰 قیمت هر واحد روی دکمه‌ها نوشته شده. یکی را انتخاب کن تا ادامه دهیم.</blockquote>"),
    "admin_step": ("<b>➕ Step 2/5 · ▰▱▱▱▱ — add the bot as admin</b>\n\n"
        "1️⃣ Tap a button below and pick your channel or group.\n"
        "2️⃣ Approve the admin permissions.\n"
        "3️⃣ Come back and tap <b>✅ Done</b>.\n"
        "<blockquote>⚠️ Keep the bot as admin until your order finishes. Removing it earlier pauses the order automatically.</blockquote>",
        "<b>➕ مرحله 2/5 · ▰▱▱▱▱ — ادمین کردن ربات</b>\n\n"
        "1️⃣ یکی از دکمه‌های زیر را بزن و کانال یا گروهت را انتخاب کن.\n"
        "2️⃣ دسترسی‌های ادمین را تأیید کن.\n"
        "3️⃣ برگرد و روی <b>✅ انجام شد</b> بزن.\n"
        "<blockquote>⚠️ تا پایان سفارش، ربات را ادمین نگه دار؛ اگر زودتر حذفش کنی، سفارش خودبه‌خود متوقف می‌شود.</blockquote>"),
    "ask_desc_skipped": ("⏭ Skipped — no description.", "⏭ اوکی، توضیحی ثبت نشد."),
    "ask_desc": ("<b>✏️ Step 4/5 · ▰▰▰▱▱ — short description</b> <i>(optional)</i>\n\n"
        "Write 1–2 short lines about your channel or task; it shows next to your task card.\n"
        "<blockquote>ℹ️ Max 100 characters, no links. Or tap <b>⏭ Skip</b>.</blockquote>",
        "<b>✏️ مرحله 4/5 · ▰▰▰▱▱ — توضیح کوتاه</b> <i>(اختیاری)</i>\n\n"
        "یک یا دو خط کوتاه درباره‌ی کانال یا تسکت بنویس؛ کنار کارت تسکت نمایش داده می‌شود.\n"
        "<blockquote>ℹ️ حداکثر 100 کاراکتر، بدون لینک. یا «⏭ رد کردن» را بزن.</blockquote>"),
    "prompt_join": ("<b>🔗 Step 3/5 · ▰▰▱▱▱ — channel or group link</b>\n\n"
        "Send the public username or link, for example <code>@mychannel</code>.\n"
        "<blockquote>ℹ️ It must be public. Nothing is charged until you confirm the summary.</blockquote>",
        "<b>🔗 مرحله 3/5 · ▰▰▱▱▱ — لینک کانال یا گروه</b>\n\n"
        "آیدی یا لینک عمومی را بفرست؛ مثلاً <code>@mychannel</code>.\n"
        "<blockquote>ℹ️ مقصد باید عمومی باشد. تا وقتی خلاصه را تأیید نکنی، چیزی کسر نمی‌شود.</blockquote>"),
    "prompt_react": ("<b>🔗 Step 3/5 · ▰▰▱▱▱ — post link</b>\n\n"
        "Send the post link, for example <code>https://t.me/channel/123</code>, or simply forward the channel post here.\n"
        "<blockquote>ℹ️ For a group, send the message link. Nothing is charged until you confirm.</blockquote>",
        "<b>🔗 مرحله 3/5 · ▰▰▱▱▱ — لینک پست</b>\n\n"
        "لینک پست را بفرست؛ مثلاً <code>https://t.me/channel/123</code>؛ یا پست کانال را همین‌جا فوروارد کن.\n"
        "<blockquote>ℹ️ برای گروه، لینک پیام را بفرست. تا تأیید نهایی، چیزی کسر نمی‌شود.</blockquote>"),
    "prompt_post": ("<b>🔗 Step 2/5 · ▰▱▱▱▱ — destination post</b>\n\n"
        "Send the post link, for example <code>https://t.me/channel/123</code>.\n"
        "<blockquote>ℹ️ Nothing is charged until you confirm the summary.</blockquote>",
        "<b>🔗 مرحله 2/5 · ▰▱▱▱▱ — پست مقصد</b>\n\n"
        "لینک پست را بفرست؛ مثلاً <code>https://t.me/channel/123</code>.\n"
        "<blockquote>ℹ️ تا وقتی خلاصه را تأیید نکنی، چیزی کسر نمی‌شود.</blockquote>"),
    "err_link_join": ("❌ That link doesn't work here.\nSend <code>@username</code> or <code>t.me/username</code> — like <code>@mychannel</code>.",
        "❌ این لینک قابل قبول نیست.\n<code>@username</code> یا <code>t.me/username</code> بفرست — مثلاً <code>@mychannel</code>."),
    "err_link_post": ("❌ That link doesn't work here.\nThe right format is <code>https://t.me/username/123</code>.",
        "❌ این لینک قابل قبول نیست.\nقالب درست: <code>https://t.me/username/123</code>"),
    "err_not_found": ("❌ Destination not found.\nIt must be a public channel or group with a username.",
        "❌ مقصد پیدا نشد.\nمقصد باید کانال یا گروهی عمومی با آیدی باشد."),
    "err_not_admin": ("❌ The bot is not an admin there yet.\nAdd @{bot} as an administrator of <b>{title}</b>, then send the link again.",
        "❌ ربات هنوز ادمین آن‌جا نیست.\nربات @{bot} را در «{title}» ادمین کن و بعد لینک را دوباره بفرست."),
    "err_count_admin": ("❌ Count-based verification needs the bot as an admin of <b>{title}</b>.\nAdd it as admin, then send the post link again.",
        "❌ تأیید شمارشی لازم دارد ربات در «{title}» ادمین باشد.\nربات را ادمین کن و بعد لینک پست را دوباره بفرست."),
    "err_react_dest": ("❌ This destination isn't supported for reactions.\nReaction tasks need a channel or group where the bot is an administrator.",
        "❌ این مقصد برای واکنش پشتیبانی نمی‌شود.\nتسک واکنش به کانال یا گروهی نیاز دارد که ربات در آن ادمین باشد."),
    "err_forward_noid": ("❌ Couldn't identify that post — Telegram hid its public ID.\nSend the post link instead, or the @username plus the message number.",
        "❌ پست شناسایی نشد — تلگرام شناسه‌ی عمومی‌اش را نداد.\nلینک پست را بفرست یا آیدی و شماره‌ی پیام را بنویس."),
    "err_forward_group": ("❌ Group forwards don't carry the original message ID.\nTo verify the exact message, send its link.",
        "❌ فورواردِ گروه شناسه‌ی پیام اصلی را ندارد.\nبرای بررسی دقیق همان پیام، لینکش را بفرست."),
    "err_forward_other": ("❌ Not enough info in that forward to find the post.\nSend the post link — private groups may hide the original message ID.",
        "❌ از این فوروارد نمی‌شود پست را پیدا کرد.\nلینک پست را بفرست؛ در گروه‌های خصوصی ممکن است شناسه‌ی پیام پنهان باشد."),
    "baseline_wait": ("<b>⏳ Setting up monitoring · Step 3/5 · ▰▰▱▱▱</b>\n\n"
        "Before the order can start, we need one live update of this post's reaction count.\n"
        "<blockquote>➕ Add or remove a reaction on the post inside the channel (or ask an admin to), then wait a minute or two. "
        "As soon as Telegram delivers the count, we'll move to the next step automatically.</blockquote>\n"
        "<i>ℹ️ Telegram doesn't expose reaction counts instantly — updates can lag a few minutes.</i>",
        "<b>⏳ راه‌اندازی پایش · مرحله 3/5 · ▰▰▱▱▱</b>\n\n"
        "برای شروع سفارش، به یک به‌روزرسانی زنده از شمارش واکنش‌های این پست نیاز داریم.\n"
        "<blockquote>➕ روی همان پست یک واکنش اضافه یا حذف کن (یا از یکی از ادمین‌ها بخواهید) و یکی‌دو دقیقه صبر کنید. "
        "هر وقت تلگرام شمارش را فرستاد، خودکار به مرحله‌ی بعد می‌رویم.</blockquote>\n"
        "<i>ℹ️ تلگرام شمارش را آنی نمی‌دهد؛ ممکن است چند دقیقه تأخیر داشته باشد.</i>"),
    "baseline_pending": ("⏳ The count update hasn't arrived yet. Add or remove a reaction on the same post and give it a moment.",
        "⏳ به‌روزرسانی شمارش هنوز نرسیده. روی همان پست یک واکنش اضافه یا حذف کن و کمی صبر کن."),
    "baseline_need_action": ("<b>⏳ Fresh count needed</b>\nAdd or remove a reaction on the same post, then wait for the update.",
        "<b>⏳ شمارش تازه لازم است</b>\nروی همان پست یک واکنش اضافه یا حذف کن و منتظر به‌روزرسانی بمان."),
    "baseline_restart": ("<b>⏳ Fresh count needed</b>\nPlease place the reaction order again from the menu.",
        "<b>⏳ شمارش تازه لازم است</b>\nلطفاً سفارش واکنش را دوباره از منو ثبت کن."),
    "window_ready": ("<b>⏱ Step 3/5 · ▰▰▱▱▱ — monitoring ready</b>\n<blockquote><b>Latest count:</b> <code>{total}</code> reactions</blockquote>\n"
        "Now pick the time limit each user gets to react. Telegram may deliver count updates with a short delay.",
        "<b>⏱ مرحله 3/5 · ▰▰▱▱▱ — پایش آماده است</b>\n<blockquote><b>آخرین شمارش:</b> <code>{total}</code> واکنش</blockquote>\n"
        "حالا مهلتی را انتخاب کن که هر کاربر برای واکنش دارد. ممکن است تلگرام به‌روزرسانی شمارش را کمی دیر برساند."),
    "window_received": ("<b>✅ Count received</b>\n<blockquote><b>Reactions:</b> <code>{total}</code></blockquote>\n"
        "Pick the time limit for each task:",
        "<b>✅ شمارش رسید</b>\n<blockquote><b>واکنش‌ها:</b> <code>{total}</code></blockquote>\n"
        "مهلت انجام هر تسک را انتخاب کن:"),
    "window_hint": ("⏱ Pick the time limit with the buttons: 15 seconds or 1 minute.",
        "⏱ مهلت را با دکمه‌ها انتخاب کن: 15 ثانیه یا 1 دقیقه."),
    "qty_prompt": ("<b>🔢 Step 5/5 · ▰▰▰▰▱ — quantity</b>\n\n"
        "How many units do you need? Send a number from <code>1</code> to <code>{max}</code>, or tap a quick option.\n"
        "<blockquote>💰 <b>Cost per unit:</b> {cost} ⭐ · <b>Your balance:</b> {points} ⭐\n"
        "Total at max: {max} × {cost} = <code>{total_max}</code> ⭐ · Balance after: <code>{left_max}</code> ⭐</blockquote>",
        "<b>🔢 مرحله 5/5 · ▰▰▰▰▱ — تعداد</b>\n\n"
        "چند واحد نیاز داری؟ عددی بین <code>1</code> تا <code>{max}</code> بفرست یا یک گزینه‌ی سریع را بزن.\n"
        "<blockquote>💰 <b>هزینه‌ی هر واحد:</b> {cost} ⭐ · <b>موجودی تو:</b> {points} ⭐\n"
        "هزینه‌ی حداکثری: {max} × {cost} = <code>{total_max}</code> ⭐ · موجودی بعد از آن: <code>{left_max}</code> ⭐</blockquote>"),
    "qty_insufficient": ("<b>❌ Not enough Stars</b>\n\nYour balance is <code>{points}</code> ⭐ — one unit costs <code>{cost}</code> ⭐.\n"
        "<blockquote>💡 Earn Stars by doing a few tasks or inviting friends, then come back.</blockquote>",
        "<b>❌ استارز کافی نداری</b>\n\nموجودی تو <code>{points}</code> ⭐ است و هر واحد <code>{cost}</code> ⭐.\n"
        "<blockquote>💡 با چند تسک یا دعوت دوستان استارز جمع کن و برگرد.</blockquote>"),
    "qty_nan": ("🔢 Numbers only, please — like <code>25</code>.", "🔢 لطفاً فقط عدد بفرست — مثلاً <code>25</code>."),
    "qty_range": ("⚠️ The number must be between 1 and {max}.", "⚠️ عدد باید بین 1 و {max} باشد."),
    "summary": ("<b>🧾 Order summary</b>\n<blockquote><b>Type:</b> {type}\n<b>🎯 Target:</b> {title}\n"
        "<b>🔢 Quantity:</b> <code>{qty}</code>\n<b>💰 Cost:</b> <code>{total}</code> ⭐ · balance after: <code>{left}</code> ⭐\n"
        "<b>🔎 Verification:</b> {how}</blockquote>"
        "{admin_note}\n\nEverything correct? Confirm to go live. 👇",
        "<b>🧾 کارت خلاصه‌ی سفارش</b>\n<blockquote><b>نوع:</b> {type}\n<b>🎯 مقصد:</b> {title}\n"
        "<b>🔢 تعداد:</b> <code>{qty}</code>\n<b>💰 هزینه:</b> <code>{total}</code> ⭐ · موجودی بعد از ثبت: <code>{left}</code> ⭐\n"
        "<b>🔎 روش تأیید:</b> {how}</blockquote>"
        "{admin_note}\n\nهمه‌چیز درست است؟ برای انتشار، تأیید کن. 👇"),
    "summary_admin": ("\n<i>⚠️ The bot must stay an admin of the destination until the order ends; otherwise the order pauses temporarily.</i>",
        "\n<i>⚠️ ربات باید تا پایان سفارش ادمین مقصد بماند؛ در غیر این صورت سفارش موقتاً متوقف می‌شود.</i>"),
    "how_join": ("Automatic membership check, re-checked at the end of the review period",
        "بررسی خودکار عضویت + بازبینی در پایان دوره‌ی بررسی"),
    "how_view": ("Time-based (views can't be verified precisely)",
        "زمانی (بازدید دقیقاً قابل راستی‌آزمایی نیست)"),
    "how_react_auto": ("Per-user reaction check (group)",
        "بررسی تکی واکنش در گروه"),
    "how_react_count": ("Channel count check, {window} limit",
        "بررسی شمارشی کانال با مهلت {window}"),
    "published": ("<b>🎉 Order placed!</b>\n\nYour task is live in the showcase channel — every verified completion pays out automatically.\n"
        "<blockquote>📊 Track progress anytime under <b>📋 My orders</b>.</blockquote>",
        "<b>🎉 سفارشت ثبت شد!</b>\n\nتسکت الان در کانال ویترین منتشر شده است؛ پاداش هر انجامِ تأییدشده خودکار واریز می‌شود.\n"
        "<blockquote>📊 پیشرفت را هر وقت خواستی از <b>📋 سفارش‌های من</b> ببین.</blockquote>"),
    "publish_failed": ("<b>❌ Order not placed — Stars refunded</b>\n\nThe showcase channel isn't ready: the bot admin must set <code>TASKS_CHANNEL</code>, "
        "add the bot to the channel as an administrator and allow it to post and edit.\n\n"
        "<blockquote>💡 Your Stars are back on your balance. Please try again once the showcase is ready.</blockquote>",
        "<b>❌ سفارش ثبت نشد — استارزها برگشت</b>\n\nکانال ویترین آماده نیست: مدیر ربات باید <code>TASKS_CHANNEL</code> را تنظیم کند، "
        "ربات را در کانال ادمین کند و دسترسی ارسال و ویرایش را بدهد.\n\n"
        "<blockquote>💡 استارزهایت به موجودی‌ات برگشت. وقتی ویترین آماده شد، دوباره ثبت کن.</blockquote>"),
    "my": ("<b>📋 My orders</b>\n<i>Your latest 10 orders</i>\n\n{rows}",
        "<b>📋 سفارش‌های من</b>\n<i>10 سفارش آخر تو</i>\n\n{rows}"),
    "my_empty": ("<b>📋 My orders</b>\n\nNothing here yet — your first order is one tap away.",
        "<b>📋 سفارش‌های من</b>\n\nهنوز سفارشی ثبت نکرده‌ای؛ اولین سفارشت فقط یک دکمه فاصله دارد."),
    "my_row": ("<b>{n}.</b> {type} — {title}\n{bar} <code>{done}/{target}</code> · {state}{pending}",
        "<b>{n}.</b> {type} — {title}\n{bar} <code>{done}/{target}</code> · {state}{pending}"),
    "my_pending": (" · ⏳ {p} pending",
        " · ⏳ {p} در انتظار"),
    "cancel_ask": ("<b>⭕️ Cancel this order?</b>\n\nThe remaining capacity is cancelled and its cost goes straight back to your balance. Continue?",
        "<b>⭕️ این سفارش لغو شود؟</b>\n\nظرفیت باقی‌مانده لغو می‌شود و هزینه‌اش بلافاصله به موجودی‌ات برمی‌گردد. ادامه می‌دهی؟"),
    "a_step_expired": ("⏳ This step expired — please place the order again.", "⏳ این مرحله منقضی شد — لطفاً سفارش را دوباره ثبت کن."),
    "a_window_bad": ("⏱ Invalid time limit.", "⏱ مهلت نامعتبر است."),
    "a_window_only": ("⏱ Only 15 seconds or 1 minute can be selected.", "⏱ فقط 15 ثانیه یا 1 دقیقه قابل انتخاب است."),
    "a_window_set": ("⏱ Time limit set to {window}.", "⏱ مهلت روی {window} تنظیم شد."),
    "a_count_stale": ("⏳ The count is outdated. Add or remove a reaction to refresh it.",
        "⏳ شمارش قدیمی است. برای تازه‌سازی، یک واکنش اضافه یا حذف کن."),
    "a_max_active": ("⚠️ You can have at most {n} active orders. Finish or cancel one first.",
        "⚠️ حداکثر {n} سفارش فعال می‌توانی داشته باشی. اول یکی را تمام یا لغو کن."),
    "a_no_funds": ("❌ Insufficient balance.", "❌ موجودی کافی نیست."),
    "a_admin_check_pre": ("⚠️ The destination check is temporarily unavailable. No Stars were charged — please try again.",
        "⚠️ بررسی ادمین مقصد موقتاً ممکن نیست. استارزی کسر نشد — دوباره تلاش کن."),
    "a_admin_needed": ("❌ The bot must be an administrator of the destination until the order ends. No Stars were charged.",
        "❌ ربات باید تا پایان سفارش ادمین مقصد باشد. استارزی کسر نشد."),
    "a_baseline_stale": ("⏳ The baseline count is outdated. Send the post link again to refresh monitoring.",
        "⏳ شمارش پایه قدیمی است. برای تازه‌سازی پایش، لینک پست را دوباره بفرست."),
    "a_showcase_down": ("❌ The showcase is unavailable right now.", "❌ ویترین در حال حاضر در دسترس نیست."),
    "a_my_empty": ("📋 You haven't placed any order yet.", "📋 هنوز سفارشی ثبت نکرده‌ای."),
    "a_published": ("🎉 Order placed!", "🎉 سفارش ثبت شد!"),
    "a_cancel_inactive": ("⚠️ This order is not active.", "⚠️ این سفارش فعال نیست."),
    "a_cancelled": ("⭕️ Cancelled — {n} ⭐ refunded.", "⭕️ لغو شد — {n} ⭐ برگشت داده شد."),
})
