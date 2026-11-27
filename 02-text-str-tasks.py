# -*- coding: utf-8 -*-
"""متن‌های جریان انجام تسک: صفحه‌ی ادعا، نتیجه‌ی موفق/ناموفق، نوار پیشرفت ریکشن زنده و اعلان‌های پرداخت.
منطق تأیید در 06-tasks-* است؛ این‌جا فقط متن.
Task-claim flow texts: claim page, results, live reaction progress bar, payment notifications."""

from bot_text_i18n import register_strings

register_strings({   # ─── جریان ادعای تسک ───
    "claim_page": ("<b>🎁 Claim reward</b>\n\nDone with the task{reacted}? Tap <b>I've done it</b> — "
        "the result appears here right after the check.",
        "<b>🎁 دریافت پاداش</b>\n\nتسک را انجام دادی{reacted}؟ روی «انجامش دادم» بزن — "
        "نتیجه‌ی بررسی همین‌جا اعلام می‌شود."),
    "claim_reacted": (" and added the reaction",
        " و واکنش را ثبت کرده‌ای"),
    "task_paid": ("<b>✅ Task verified!</b>\n<blockquote>💰 <b>Reward:</b> <code>+{reward}</code> ⭐</blockquote>\n"
        "The Stars are already on your balance.",
        "<b>✅ تسک تأیید شد!</b>\n<blockquote>💰 <b>پاداش:</b> <code>+{reward}</code> ⭐</blockquote>\n"
        "استارزها به موجودی‌ات اضافه شد."),
    "count_pending": ("<b>⏳ Claim received</b>\n<blockquote>🎁 <b>Reward:</b> <code>{reward}</code> ⭐\n"
        "<b>⏱ Time limit:</b> {window}</blockquote>\n"
        "We're waiting for Telegram's count update — it can arrive up to {grace} late. "
        "If a valid increase is recorded, the reward is paid automatically and you'll get a message.",
        "<b>⏳ درخواستت ثبت شد</b>\n<blockquote>🎁 <b>پاداش:</b> <code>{reward}</code> ⭐\n"
        "<b>⏱ مهلت:</b> {window}</blockquote>\n"
        "منتظر به‌روزرسانی شمارشِ تلگرام هستیم؛ ممکن است تا {grace} دیرتر برسد. "
        "اگر افزایش معتبر ثبت شود، پاداش خودکار واریز می‌شود و بهت خبر می‌دهیم."),
    "count_ok": ("<b>✅ Increase verified!</b>\n\nThe reaction increase checked out and your reward has been paid.",
        "<b>✅ افزایش تأیید شد!</b>\n\nافزایش واکنش تأیید شد و پاداشت پرداخت شد."),
    "n_paid": ("<b>✅ Task verified!</b>\n<blockquote>💰 <b>Reward:</b> <code>+{reward}</code> ⭐</blockquote>",
        "<b>✅ تسک تأیید شد!</b>\n<blockquote>💰 <b>پاداش:</b> <code>+{reward}</code> ⭐</blockquote>"),
    "n_claim_failed": ("<b>❌ No reward this time</b>\n\n{reason} Nothing was deducted — you can try again.",
        "<b>❌ این‌بار پاداشی نبود</b>\n\n{reason} چیزی کم نشد؛ می‌توانی دوباره تلاش کنی."),
    "n_reversed": ("<b>↩️ Reward reversed</b>\n\n{why}{strike}",
        "<b>↩️ پاداش برگشت داده شد</b>\n\n{why}{strike}"),
    "n_strike": ("\n⚠️ One warning was recorded ({limit} warnings disable task completion).",
        "\n⚠️ یک اخطار ثبت شد (با {limit} اخطار، انجام تسک غیرفعال می‌شود)."),
    "a_claim_ok": ("✅ Verified! +{reward} ⭐ added to your balance.",
        "✅ تأیید شد! +{reward} ⭐ به موجودی‌ات اضافه شد."),
    "a_claim_fail": ("❌ No reaction detected. React to the post, then tap the button again.",
        "❌ ریکشن شناسایی نشد. اول به پست ریکشن بده، بعد دوباره دکمه را بزن."),
    "a_claim_checking": ("⏳ Checking your reaction… watch the live progress in this chat.",
        "⏳ در حال بررسی ریکشن تو… نوار پیشرفت را همین‌جا دنبال کن."),
    "claim_progress": ("<b>⏳ Checking your reaction</b>\n\n<code>{bar}</code> {pct}%\n<i>Just a few seconds…</i>",
        "<b>⏳ در حال بررسی ریکشن</b>\n\n<code>{bar}</code> {pct}٪\n<i>چند ثانیه صبر کن…</i>"),
    "claim_progress_ok": ("<b>✅ Verified!</b>\n\n<code>{bar}</code> 100%\n+{reward} ⭐ added to your balance.",
        "<b>✅ تأیید شد!</b>\n\n<code>{bar}</code> 100%\n+{reward} ⭐ به موجودی‌ات اضافه شد."),
    "claim_progress_fail": ("<b>❌ Reaction not detected</b>\n\nReact to the post, then tap the button again.",
        "<b>❌ ریکشن شناسایی نشد</b>\n\nاول به پست ریکشن بده، بعد دوباره دکمه را بزن."),
    "a_mission_first": ("🎯 Tap “Mission” first, do the task, then come back for “Claim”.",
        "🎯 اول «ماموریت» را بزن و تسک را انجام بده، بعد برگرد و «پاداش» را بزن."),
    "claim_view_page": ("<b>👁️ View the post</b>\n\nTap the button, watch the post, then return to the channel and tap <b>Claim reward</b>.",
        "<b>👁️ بازدید از پست</b>\n\nروی دکمه بزن و پست را ببین، بعد به کانال برگرد و «دریافت پاداش» را بزن."),
    "a_claim_wait": ("⏳ Your previous check is still running — hang on a few seconds.",
        "⏳ بررسی قبلی هنوز در جریان است؛ چند ثانیه صبر کن."),
})
