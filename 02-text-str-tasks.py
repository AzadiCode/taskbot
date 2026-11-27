# -*- coding: utf-8 -*-
"""متن‌های جریان انجام تسک: صفحه‌ی ادعا، نتیجه‌ی موفق/ناموفق، نوار پیشرفت ریکشن زنده و اعلان‌های پرداخت.
منطق تأیید در 06-tasks-* است؛ این‌جا فقط متن.
Task-claim flow texts: claim page, results, live reaction progress bar, payment notifications.

سبک / Style: کوتاه — عنوان + یک سؤال + دکمه‌ی بعدی؛ نتیجه‌ها در حداکثر 3 خط."""

from bot_text_i18n import register_strings

register_strings({   # ─── جریان ادعای تسک ───
    "claim_page": ("<b>🎁 Claim reward</b>\n\nDone with the task{reacted}? Tap <b>I've done it</b> and we check it right away.",
        "<b>🎁 دریافت پاداش</b>\n\nتسک را انجام دادید{reacted}؟ «✅ انجامش دادم» را بزنید تا فوراً بررسی کنیم."),
    "claim_reacted": (" and added the reaction",
        " و واکنش را ثبت کرده‌اید"),
    "task_paid": ("<b>✅ Task verified!</b>\n💰 +{reward} ⭐ added to your balance.",
        "<b>✅ تسک تأیید شد!</b>\n💰 +{reward} ⭐ به موجودی‌تان اضافه شد."),
    "count_pending": ("<b>⏳ Claim received</b>\n🎁 Reward: <code>{reward}</code> ⭐ · ⏱ Time limit: {window}\n\n"
        "We're waiting for Telegram's count update (can be up to {grace} late). If a valid increase is recorded, the reward is paid automatically.",
        "<b>⏳ درخواست شما ثبت شد</b>\n🎁 پاداش: <code>{reward}</code> ⭐ · ⏱ مهلت: {window}\n\n"
        "منتظر شمارش تلگرام هستیم (ممکن است تا {grace} دیر برسد). اگر افزایش معتبر ثبت شود، پاداش خودکار واریز می‌شود."),
    "count_ok": ("<b>✅ Increase verified!</b>\nYour reward has been paid.",
        "<b>✅ افزایش تأیید شد!</b>\nپاداش شما پرداخت شد."),
    "n_paid": ("<b>✅ Task verified!</b>\n💰 +{reward} ⭐",
        "<b>✅ تسک تأیید شد!</b>\n💰 +{reward} ⭐"),
    "n_claim_failed": ("<b>❌ No reward this time</b>\n{reason}\nNothing was deducted — you can try again.",
        "<b>❌ این‌بار پاداشی نبود</b>\n{reason}\nچیزی کم نشد؛ می‌توانید دوباره تلاش کنید."),
    "n_reversed": ("<b>↩️ Reward reversed</b>\n\n{why}{strike}",
        "<b>↩️ پاداش برگشت داده شد</b>\n\n{why}{strike}"),
    "n_strike": ("\n⚠️ One warning was recorded ({limit} warnings disable task completion).",
        "\n⚠️ یک اخطار ثبت شد (با {limit} اخطار، انجام تسک غیرفعال می‌شود)."),
    "a_claim_ok": ("✅ Verified! +{reward} ⭐ added to your balance.",
        "✅ تأیید شد! +{reward} ⭐ به موجودی‌تان اضافه شد."),
    "a_claim_fail": ("❌ No reaction detected. React to the post, then tap the button again.",
        "❌ ریکشن شناسایی نشد. اول به پست ریکشن بدهید، بعد دوباره دکمه را بزنید."),
    "a_claim_checking": ("⏳ Checking your reaction… watch the live progress in this chat.",
        "⏳ در حال بررسی ریکشن شما… نوار پیشرفت را همین‌جا دنبال کنید."),
    "claim_progress": ("<b>⏳ Checking your reaction</b>\n\n<code>{bar}</code> {pct}%",
        "<b>⏳ در حال بررسی ریکشن شما</b>\n\n<code>{bar}</code> {pct}٪"),
    "claim_progress_ok": ("<b>✅ Verified!</b>\n\n<code>{bar}</code> 100%\n+{reward} ⭐ added to your balance.",
        "<b>✅ تأیید شد!</b>\n\n<code>{bar}</code> 100%\n+{reward} ⭐ به موجودی‌تان اضافه شد."),
    "claim_progress_fail": ("<b>❌ Reaction not detected</b>\n\nReact to the post, then tap the button again.",
        "<b>❌ ریکشن شناسایی نشد</b>\n\nاول به پست ریکشن بدهید، بعد دوباره دکمه را بزنید."),
    "a_mission_first": ("🎯 Tap “Mission” first, do the task, then come back for “Claim”.",
        "🎯 اول «ماموریت» را بزنید و تسک را انجام دهید، بعد برگردید و «پاداش» را بزنید."),
    "claim_view_page": ("<b>👁️ View the post</b>\n\nTap the button, view the post, then come back and tap <b>Claim reward</b>.",
        "<b>👁️ بازدید از پست</b>\n\nدکمه را بزنید و پست را ببینید، بعد برگردید و «دریافت پاداش» را بزنید."),
    "a_claim_wait": ("⏳ Your previous check is still running — hang on a few seconds.",
        "⏳ بررسی قبلی هنوز در جریان است؛ چند ثانیه صبر کنید."),
})
