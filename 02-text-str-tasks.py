# -*- coding: utf-8 -*-
"""متن‌های جریان انجام تسک: صفحه‌ی ادعا، نتیجه‌ی موفق/ناموفق، پیشرفت بررسی ریکشن و اعلان‌های پرداخت.
منطق تأیید در 06-tasks-* است؛ این‌جا فقط متن.
Task-claim flow texts: claim page, results, reaction-check progress, payment notifications.

سبک / Style (v67، مطابق JFJ): کوتاه — عنوان + یک سؤال + دکمه‌ی بعدی؛ نتیجه‌ها در حداکثر 3 خط؛ بدون نوار پیشرفت."""

from bot_text_i18n import register_strings

register_strings({   # ─── جریان ادعای تسک ───
    "claim_page": ("🎁 Claim reward\n\nDone with the task{reacted}? Tap «✅ I've done it» and we check it right away.",
        "🎁 دریافت پاداش\n\nتسک را انجام دادید{reacted}؟ «✅ انجام دادم» را بزنید تا فوراً بررسی کنیم."),
    "claim_reacted": (" and added the reaction",
        " و واکنش را ثبت کرده‌اید"),
    "task_paid": ("✅ Task verified!\n💰 +{reward} ⭐ added to your balance.",
        "✅ تسک تأیید شد!\n💰 +{reward} ⭐ به موجودی‌تان اضافه شد."),
    "count_pending": ("⏳ Claim received.\n🎁 Reward: {reward} ⭐ · ⏱ Time limit: {window}\n\n"
        "We're waiting for Telegram's count update (can be up to {grace} late). If a valid increase is recorded, the reward is paid automatically.",
        "⏳ درخواست شما ثبت شد.\n🎁 پاداش: {reward} ⭐ · ⏱ مهلت: {window}\n\n"
        "منتظر شمارش تلگرام هستیم (ممکن است تا {grace} دیر برسد). اگر افزایش معتبر ثبت شود، پاداش خودکار واریز می‌شود."),
    "count_ok": ("✅ Increase verified!\nYour reward has been paid.",
        "✅ افزایش تأیید شد!\nپاداش شما پرداخت شد."),
    "n_paid": ("✅ Task verified!\n💰 +{reward} ⭐",
        "✅ تسک تأیید شد!\n💰 +{reward} ⭐"),
    "n_claim_failed": ("❌ No reward this time.\n{reason}\nNothing was deducted — you can try again.",
        "❌ این‌بار پاداشی نبود.\n{reason}\nچیزی کم نشد؛ می‌توانید دوباره تلاش کنید."),
    "n_reversed": ("↩️ Reward reversed.\n\n{why}{strike}",
        "↩️ پاداش برگشت داده شد.\n\n{why}{strike}"),
    "n_strike": ("\n⚠️ One warning was recorded ({limit} warnings disable task completion).",
        "\n⚠️ یک اخطار ثبت شد (با {limit} اخطار، انجام تسک غیرفعال می‌شود)."),
    "a_claim_ok": ("✅ Verified! +{reward} ⭐ added.", "✅ تأیید شد! +{reward} ⭐ اضافه شد."),
    "a_claim_fail": ("❌ No reaction detected. React to the post, then tap the button again.",
        "❌ ریکشن شناسایی نشد. اول به پست ریکشن بدهید، بعد دوباره دکمه را بزنید."),
    "a_claim_checking": ("⏳ Checking your reaction…", "⏳ در حال بررسی ریکشن شما…"),
    "claim_progress": ("⏳ Checking… {pct}%", "⏳ در حال بررسی… {pct}٪"),
    "claim_progress_ok": ("✅ Verified!\n+{reward} ⭐ added to your balance.",
        "✅ تأیید شد!\n+{reward} ⭐ به موجودی‌تان اضافه شد."),
    "claim_progress_fail": ("❌ Reaction not detected.\nReact to the post, then tap the button again.",
        "❌ ریکشن شناسایی نشد.\nاول به پست ریکشن بدهید، بعد دوباره بزنید."),
    "a_mission_first": ("🎯 Do the task first, then come back and tap 🎁.",
        "🎯 اول تسک را انجام دهید، بعد برگردید و «🎁 دریافت پاداش» را بزنید."),
    "claim_view_page": ("👁️ View the post\n\nTap the button, view the post, then tap 🎁 under the post.",
        "👁️ بازدید از پست\n\nدکمه را بزنید و پست را ببینید، بعد زیر پست روی 🎁 بزنید."),
    "a_claim_wait": ("⏳ Your previous check is still running — hang on a few seconds.",
        "⏳ بررسی قبلی هنوز در جریان است؛ چند ثانیه صبر کنید."),
})
