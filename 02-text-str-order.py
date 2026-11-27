# -*- coding: utf-8 -*-
"""متن‌های ویزارد ثبت سفارش: انتخاب نوع، مرحله‌ی ادمین، لینک، توضیح، تعداد، پنجره‌ی ریکشن، خلاصه/تأیید،
سفارش‌های من و لغو. مراحل و state machine در 07-order-flow.py است؛ این‌جا فقط نمایش.
Order-wizard texts: type picker, admin step, link, description, quantity, reaction window, summary/confirm, my orders, cancel.

سبک / Style (v67، مطابق JFJ): هر مرحله = یک خط کوتاه + یک مثال؛ بدون شمارنده‌ی مرحله و بدون نوار ▰▱.
خطاها دو خط: «❌ چه شد.» + «چکار کنید.»"""

from bot_text_i18n import register_strings

register_strings({   # ─── ویزارد ثبت سفارش ───
    "new": ("🛒 New order\n\nWhat do you want to get? The price per unit is on each button.",
        "🛒 سفارش جدید\n\nچه چیزی می‌خواهید؟ قیمت هر واحد روی دکمه‌ها نوشته شده است."),
    "admin_step": ("➕ First add the bot as admin.\nTap a button below and approve the permissions.\n\n"
        "Then come back and tap «✅ Done».\n⚠️ Keep the bot as admin until the order ends.",
        "➕ ابتدا ربات را ادمین کنید.\nیکی از دکمه‌های زیر را بزنید و دسترسی را تأیید کنید.\n\n"
        "بعد برگردید و «✅ انجام شد» را بزنید.\n⚠️ تا پایان سفارش، ربات را ادمین نگه دارید."),
    "ask_desc_skipped": ("⏭ No description was saved.", "⏭ توضیحی ثبت نشد."),
    "ask_desc": ("✏️ Write a short description (optional).\nMax 100 characters, no links.\nOr tap «▶️ Skip».",
        "✏️ یک توضیح کوتاه بنویسید (اختیاری).\nحداکثر 100 کاراکتر، بدون لینک.\nیا «▶️ رد کردن» را بزنید."),
    "prompt_join": ("🔗 Send the channel or group link.\nExample: <code>@mychannel</code>\nNothing is charged until you confirm.",
        "🔗 آیدی کانال یا گروه را بفرستید.\nمثال: <code>@mychannel</code>\nتا تأیید نهایی چیزی کسر نمی‌شود."),
    "prompt_react": ("🔗 Send the post link.\nExample: <code>https://t.me/channel/123</code>\nOr just forward the post here.",
        "🔗 لینک پست را بفرستید.\nمثال: <code>https://t.me/channel/123</code>\nیا پست را همین‌جا فوروارد کنید."),
    "prompt_post": ("🔗 Send the destination post link.\nExample: <code>https://t.me/channel/123</code>",
        "🔗 لینک پست مقصد را بفرستید.\nمثال: <code>https://t.me/channel/123</code>"),
    "err_link_join": ("❌ That link doesn't work here.\nSend the @username — like <code>@mychannel</code>.",
        "❌ این لینک قابل قبول نیست.\nآیدی را مثل <code>@mychannel</code> بفرستید."),
    "err_link_post": ("❌ That link doesn't work here.\nThe right format is <code>https://t.me/username/123</code>",
        "❌ این لینک قابل قبول نیست.\nقالب درست: <code>https://t.me/username/123</code>"),
    "err_not_found": ("❌ Destination not found.\nIt must be a public channel or group with a username.",
        "❌ مقصد پیدا نشد.\nمقصد باید کانال یا گروهی عمومی با آیدی باشد."),
    "err_not_admin": ("❌ The bot is not an admin there yet.\nAdd @{bot} as an administrator of «{title}», then send the link again.",
        "❌ ربات هنوز ادمین آن‌جا نیست.\nربات @{bot} را در «{title}» ادمین کنید و بعد لینک را دوباره بفرستید."),
    "err_count_admin": ("❌ The bot must be an admin of «{title}» for count verification.\nAdd it as admin, then send the post link again.",
        "❌ برای تأیید شمارشی، ربات باید ادمین «{title}» باشد.\nربات را ادمین کنید و بعد لینک پست را دوباره بفرستید."),
    "err_react_dest": ("❌ This destination isn't supported for reactions.\nReaction tasks need a channel or group where the bot is an administrator.",
        "❌ این مقصد برای واکنش مناسب نیست.\nتسک واکنش به کانال یا گروهی نیاز دارد که ربات در آن ادمین باشد."),
    "err_forward_noid": ("❌ Couldn't identify that post.\nSend the post link instead.",
        "❌ پست شناسایی نشد.\nلینک پست را بفرستید."),
    "err_forward_group": ("❌ Group forwards don't carry the original message ID.\nTo verify the exact message, send its link.",
        "❌ فورواردِ گروه شناسه‌ی پیام اصلی را ندارد.\nلینک همان پست را بفرستید."),
    "err_forward_other": ("❌ Not enough info in that forward to find the post.\nSend the post link.",
        "❌ از این فوروارد نمی‌شود پست را پیدا کرد.\nلینک پست را بفرستید."),
    "baseline_wait": ("⏳ Waiting for a live count.\nAdd or remove a reaction on the post, then wait a minute or two — we continue automatically.",
        "⏳ منتظر شمارش زنده هستیم.\nروی پست یک واکنش اضافه یا کم کنید و یکی‌دو دقیقه صبر کنید؛ به‌محض رسیدن شمارش ادامه می‌دهیم."),
    "baseline_pending": ("⏳ The count update hasn't arrived yet.\nAdd or remove a reaction on the same post and give it a moment.",
        "⏳ به‌روزرسانی شمارش هنوز نرسیده.\nروی همان پست یک واکنش اضافه یا کم کنید و کمی صبر کنید."),
    "baseline_need_action": ("⏳ A fresh count is needed.\nAdd or remove a reaction on the same post.",
        "⏳ شمارش تازه لازم است.\nروی همان پست یک واکنش اضافه یا کم کنید."),
    "baseline_restart": ("⏳ A fresh count is needed.\nPlease place the reaction order again from the menu.",
        "⏳ شمارش تازه لازم است.\nسفارش واکنش را دوباره از منو ثبت کنید."),
    "window_ready": ("⏱ Monitoring is ready.\nCurrent count: {total} reactions\n\nNow pick the time limit each user gets to react:",
        "⏱ پایش آماده است.\nشمارش فعلی: {total} واکنش\n\nحالا مهلت هر کاربر برای واکنش را انتخاب کنید:"),
    "window_received": ("✅ Count received: {total}\n\nPick the time limit for each task:",
        "✅ شمارش رسید: {total}\n\nمهلت انجام هر تسک را انتخاب کنید:"),
    "window_hint": ("⏱ Pick the time limit with the buttons: 15 seconds or 1 minute.",
        "⏱ مهلت را با دکمه‌ها انتخاب کنید: 15 ثانیه یا 1 دقیقه."),
    "qty_prompt": ("🔢 How many?\nSend a number (1 to {max}) or tap an option below.\n"
        "💰 {cost} ⭐ per unit · Balance: {points} ⭐\n"
        "At max ({max}): {total_max} ⭐ → {left_max} ⭐ left",
        "🔢 چند واحد می‌خواهید؟\nعدد بفرستید (از 1 تا {max}) یا یک گزینه را بزنید.\n"
        "💰 هر واحد {cost} ⭐ · موجودی: {points} ⭐\n"
        "در حداکثر ({max} واحد): {total_max} ⭐ → {left_max} ⭐ باقی می‌ماند"),
    "qty_insufficient": ("❌ Not enough Stars.\nBalance: {points} ⭐ · one unit costs {cost} ⭐.\nEarn Stars with a few tasks or invite friends.",
        "❌ استارز کافی ندارید.\nموجودی: {points} ⭐ و هر واحد {cost} ⭐.\nبا چند تسک یا دعوت دوستان استارز جمع کنید."),
    "qty_nan": ("🔢 Numbers only, please — like <code>25</code>.", "🔢 لطفاً فقط عدد بفرستید — مثلاً <code>25</code>."),
    "qty_range": ("⚠️ The number must be between 1 and {max}.", "⚠️ عدد باید بین 1 و {max} باشد."),
    "summary": ("🧾 Order summary\n\n"
        "Type: {type}\n"
        "🎯 Target: {title}\n"
        "🔢 Quantity: {qty}\n"
        "💰 Cost: {total} ⭐ → {left} ⭐ left\n"
        "🔎 Verification: {how}{admin_note}\n\n"
        "Everything right? Tap «✅ Confirm & pay»:",
        "🧾 خلاصه‌ی سفارش\n\n"
        "نوع: {type}\n"
        "🎯 مقصد: {title}\n"
        "🔢 تعداد: {qty}\n"
        "💰 هزینه: {total} ⭐ → بعد از پرداخت: {left} ⭐\n"
        "🔎 روش تأیید: {how}{admin_note}\n\n"
        "درست است؟ «✅ تأیید و پرداخت» را بزنید:"),
    "summary_admin": ("\n⚠️ Keep the bot as admin of the destination until the order ends.",
        "\n⚠️ ربات را تا پایان سفارش ادمین مقصد نگه دارید."),
    "how_join": ("Automatic membership check + end-of-period review",
        "بررسی خودکار عضویت + بازبینی در پایان دوره"),
    "how_view": ("Time-based (views can't be verified exactly)",
        "زمانی (بازدید دقیقاً قابل راستی‌آزمایی نیست)"),
    "how_react_auto": ("Per-user reaction check (group)",
        "بررسی تکی واکنش در گروه"),
    "how_react_count": ("Channel count check, {window} limit",
        "شمارش کانال با مهلت {window}"),
    "published": ("🎉 Order placed!\nYour task is live in the showcase channel — track it under 📋 My orders.",
        "🎉 سفارش ثبت شد!\nتسک شما در کانال ویترین منتشر شد؛ پیشرفتش را از «📋 سفارش‌های من» دنبال کنید."),
    "publish_failed": ("❌ Order not placed — Stars refunded.\nThe showcase channel isn't ready. Please try again later.",
        "❌ سفارش ثبت نشد؛ استارزها به موجودی برگشت.\nکانال ویترین آماده نیست — کمی بعد دوباره تلاش کنید."),
    "my": ("📋 My orders\n\n{rows}",
        "📋 سفارش‌های من\n\n{rows}"),
    "my_empty": ("📋 My orders\n\nNothing here yet — your first order is one tap away.",
        "📋 سفارش‌های من\n\nهنوز سفارشی ندارید؛ اولین سفارش‌تان را از منو ثبت کنید."),
    "my_row": ("<b>{n}.</b> {type} — {title}\n{done}/{target} · {state}{pending}",
        "<b>{n}.</b> {type} — {title}\n{done}/{target} · {state}{pending}"),
    "my_pending": (" · ⏳ {p} pending",
        " · ⏳ {p} در انتظار"),
    "cancel_ask": ("⭕️ Cancel this order?\nThe remaining capacity is cancelled and its cost returns to your balance.",
        "⭕️ این سفارش لغو شود؟\nظرفیت باقی‌مانده لغو و هزینه‌اش به موجودی‌تان برمی‌گردد."),
    "a_step_expired": ("⏳ This step expired — please place the order again.", "⏳ این مرحله منقضی شد — لطفاً سفارش را دوباره ثبت کنید."),
    "a_window_bad": ("⏱ Invalid time limit.", "⏱ مهلت نامعتبر است."),
    "a_window_only": ("⏱ Only 15 seconds or 1 minute can be selected.", "⏱ فقط 15 ثانیه یا 1 دقیقه قابل انتخاب است."),
    "a_window_set": ("⏱ Time limit set to {window}.", "⏱ مهلت روی {window} تنظیم شد."),
    "a_count_stale": ("⏳ The count is outdated. Add or remove a reaction to refresh it.",
        "⏳ شمارش قدیمی است. برای تازه‌سازی، یک واکنش اضافه یا کم کنید."),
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
