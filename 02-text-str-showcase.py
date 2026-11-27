# -*- coding: utf-8 -*-
"""پست‌های عمومی ویترین (دوزبانه: انگلیسی، سپس فارسی)، متن کارت تسک، دستورالعمل هر نوع، پایش واکنش‌ها و
اعلان‌های مالک سفارش (تکمیل/توقف ادمین).
Public showcase post texts (bilingual), task cards, per-type instructions, reaction monitor, owner notifications.

قاعده / Rule: پست عمومی همیشه اول انگلیسی، بعد فارسی؛ اعداد انگلیسی."""

from bot_text_i18n import register_strings

register_strings({   # ─── ویترین و پایش واکنش ───
    "rw_head": ("<b>📊 Reaction monitor</b>\n<i>Updates arrive only when a count changes — Telegram may group or delay them by a few minutes.</i>\n\n{rows}",
        "<b>📊 پایش واکنش‌ها</b>\n<i>به‌روزرسانی فقط هنگام تغییر شمارش می‌آید و ممکن است تلگرام آن‌ها را گروهی یا با چند دقیقه تأخیر بفرستد.</i>\n\n{rows}"),
    "rw_empty": ("<b>📊 Reaction monitor</b>\n\nNothing is monitored yet. Place a reaction order and the channel post shows up here automatically.",
        "<b>📊 پایش واکنش‌ها</b>\n\nهنوز پستی زیر پایش نیست. با ثبت سفارش واکنش، پست کانال خودکار به این فهرست اضافه می‌شود."),
    "rw_row": ("<b>{title}</b> — post <code>{mid}</code>\n<blockquote>❤️‍🔥 <b>Count:</b> <code>{total}</code>\n"
        "🕐 <b>Last update:</b> {age}\n⏳ <b>Delivery delay:</b> {delay}{extra}</blockquote>",
        "<b>{title}</b> — پست <code>{mid}</code>\n<blockquote>❤️‍🔥 <b>شمارش:</b> <code>{total}</code>\n"
        "🕐 <b>آخرین به‌روزرسانی:</b> {age}\n⏳ <b>تأخیر دریافت:</b> {delay}{extra}</blockquote>"),
    "rw_top": ("\n<b>❤️‍🔥 Top reactions:</b> {list}",
        "\n<b>❤️‍🔥 پرتکرارترین واکنش‌ها:</b> {list}"),
    "rw_camp": ("\n<b>🛒 Active order:</b> {target} requested · {remaining} left · {window}{delta}",
        "\n<b>🛒 سفارش فعال:</b> {target} عدد · {remaining} باقی‌مانده · {window}{delta}"),
    "rw_delta": (" · 📈 change since start {delta}",
        " · 📈 تغییر از شروع سفارش {delta}"),
    "rw_age": ("{m} min {s} s ago",
        "{m} دقیقه و {s} ثانیه پیش"),
    "rw_age_none": ("no update yet",
        "هنوز به‌روزرسانی نرسیده"),
    "rw_delay": ("about {d} s",
        "حدود {d} ثانیه"),
    "listing": ("<b>{type}</b>{tag} · {target}{desc}\n<blockquote><b>💰 Reward:</b> <code>{reward}</code> ⭐\n"
        "<b>🎯 Remaining spots:</b> <code>{remaining}</code>\n<b>Status:</b> {state}\n{progress}</blockquote>\n{instruction}",
        ""),
    "tag_repost": ("♻️ Reposted",
        "♻️ بازنشر"),
    "listing_q": ("",
        "<b>{type}</b>{tag} · {target}{desc}\n<b>💰 پاداش:</b> <code>{reward}</code> استارز⭐\n"
        "<b>🎯 ظرفیت باقی‌مانده:</b> <code>{remaining}</code>\n<b>وضعیت:</b> {state}\n{progress}\n{instruction}"),
    "ins_done": ("🎉 This task is complete. New tasks are posted in this channel regularly — stay tuned!",
        "🎉 این تسک تکمیل شده است. تسک‌های جدید به‌طور مرتب در همین کانال منتشر می‌شوند؛ منتظر بمان!"),
    "ins_count": ("❤️‍🔥 Add the requested reaction to the post, then tap <b>Claim reward</b> within {window}.",
        "❤️‍🔥 واکنش درخواستی را روی پست بگذار و ظرف {window} روی «دریافت پاداش» بزن."),
    "ins_react": ("❤️‍🔥 React to the destination message, then tap <b>Claim reward</b>.",
        "❤️‍🔥 روی پیام مقصد واکنش بگذار، بعد روی «دریافت پاداش» بزن."),
    "ins_join": ("👥 Join the destination, then tap <b>Claim reward</b>.",
        "👥 در مقصد عضو شو، بعد روی «دریافت پاداش» بزن."),
    "ins_view": ("👁️ Open the destination post, then tap <b>Claim reward</b>.",
        "👁️ پست مقصد را ببین، بعد روی «دریافت پاداش» بزن."),
    "ins_other": ("✅ Complete the task at the destination, then tap <b>Claim reward</b>.",
        "✅ تسک را در مقصد انجام بده، بعد روی «دریافت پاداش» بزن."),
    "n_full": ("<b>🎉 Order completed</b>\n<blockquote>{type} — {title}</blockquote>\n"
        "Final verification runs within {hold_h} hours; if someone breaks the rules, their spot reopens.",
        "<b>🎉 سفارشت تکمیل شد</b>\n<blockquote>{type} — {title}</blockquote>\n"
        "تأیید نهایی تا {hold_h} ساعت انجام می‌شود؛ اگر کسی قانون را رعایت نکند، ظرفیتش دوباره باز می‌شود."),
    "n_full_count": ("<b>🎉 Order completed</b>\n<blockquote>{type} — {title}</blockquote>\nAll reaction increases were verified.",
        "<b>🎉 سفارشت تکمیل شد</b>\n<blockquote>{type} — {title}</blockquote>\nهمه‌ی افزایش واکنش‌ها تأیید شد."),
    "n_admin_restored": ("<b>✅ Access restored</b>\n\nThe bot's access to <b>{title}</b> is back — your order is live again.",
        "<b>✅ دسترسی برگشت</b>\n\nدسترسی ربات در «{title}» دوباره برقرار شد و سفارشت ادامه دارد."),
    "n_admin_lost": ("<b>⚠️ Order paused</b>\n\nThe bot lost admin access to <b>{title}</b>. Add it back and the order resumes automatically.",
        "<b>⚠️ سفارش موقتاً متوقف شد</b>\n\nربات ادمینِ «{title}» نیست. ربات را دوباره ادمین کنید تا سفارش خودش ادامه پیدا کند."),
})
