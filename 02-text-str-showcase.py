# -*- coding: utf-8 -*-
"""پست‌های عمومی ویترین (دوزبانه: فارسی اول، انگلیسی در نقل‌قول جمع‌شونده)، کارت تسک، دستورالعمل هر نوع،
پایش واکنش‌ها و اعلان‌های مالک سفارش (تکمیل/توقف ادمین).
Public showcase post texts (bilingual), task cards, per-type instructions, reaction monitor, owner notifications.

قاعده / Rule: پست عمومی همیشه اول فارسی، بعد انگلیسی؛ اعداد انگلیسی."""

from bot_text_i18n import register_strings

register_strings({   # ─── ویترین و پایش واکنش ───
    "rw_head": ("<b>📊 Reaction monitor</b>\n<i>Updates arrive only when a count changes — Telegram may group or delay them by a few minutes.</i>\n\n{rows}",
        "<b>📊 پایش واکنش‌ها</b>\n<i>به‌روزرسانی فقط هنگام تغییر شمارش می‌آید و ممکن است تلگرام آن‌ها را گروهی یا با چند دقیقه تأخیر بفرستد.</i>\n\n{rows}"),
    "rw_empty": ("<b>📊 Reaction monitor</b>\n\nNothing is monitored yet. Place a reaction order and the channel post shows up here automatically.",
        "<b>📊 پایش واکنش‌ها</b>\n\nهنوز پستی زیر پایش نیست. با ثبت سفارش واکنش، پست کانال شما خودکار به این فهرست اضافه می‌شود."),
    "rw_row": ("<b>{title}</b> — post <code>{mid}</code>\n<blockquote>❤️‍🔥 Count: <code>{total}</code>\n"
        "🕐 Last update: {age}\n⏳ Delivery delay: {delay}{extra}</blockquote>",
        "<b>{title}</b> — پست <code>{mid}</code>\n<blockquote>❤️‍🔥 شمارش: <code>{total}</code>\n"
        "🕐 آخرین به‌روزرسانی: {age}\n⏳ تأخیر دریافت: {delay}{extra}</blockquote>"),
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
    "listing": ("<b>{type}</b>{tag} · {target}{desc}\n<blockquote>💰 <code>{reward}</code> ⭐ · 🎯 <code>{remaining}</code> spots\n"
        "{state}\n{progress}</blockquote>\n{instruction}",
        "<b>{type}</b>{tag} · {target}{desc}\n<blockquote>💰 <code>{reward}</code> ⭐ · 🎯 <code>{remaining}</code> ظرفیت\n"
        "{state}\n{progress}</blockquote>\n{instruction}"),
    "tag_repost": ("♻️ Reposted",
        "♻️ بازنشر"),
    "listing_q": ("<b>{type}</b>{tag} · {target}{desc}\n<blockquote>💰 <code>{reward}</code> ⭐ · 🎯 <code>{remaining}</code> spots\n"
        "{state}\n{progress}</blockquote>\n{instruction}",
        "<b>{type}</b>{tag} · {target}{desc}\n<blockquote>💰 <code>{reward}</code> ⭐ · 🎯 <code>{remaining}</code> ظرفیت\n"
        "{state}\n{progress}</blockquote>\n{instruction}"),
    "ins_done": ("🎉 This task is complete. New tasks are posted here regularly — stay tuned!",
        "🎉 این تسک تکمیل شده است. تسک‌های جدید به‌طور مرتب در همین کانال منتشر می‌شوند؛ منتظر بمانید!"),
    "ins_count": ("❤️‍🔥 Add the requested reaction to the post, then tap <b>Claim reward</b> within {window}.",
        "❤️‍🔥 واکنش درخواستی را روی پست بگذارید و ظرف {window} روی «دریافت پاداش» بزنید."),
    "ins_react": ("❤️‍🔥 React to the destination message, then tap <b>Claim reward</b>.",
        "❤️‍🔥 روی پیام مقصد واکنش بگذارید، بعد روی «دریافت پاداش» بزنید."),
    "ins_join": ("👥 Join the destination, then tap <b>Claim reward</b>.",
        "👥 در مقصد عضو شوید، بعد روی «دریافت پاداش» بزنید."),
    "ins_view": ("👁️ Open the destination post, then tap <b>Claim reward</b>.",
        "👁️ پست مقصد را ببینید، بعد روی «دریافت پاداش» بزنید."),
    "ins_other": ("✅ Complete the task at the destination, then tap <b>Claim reward</b>.",
        "✅ تسک را در مقصد انجام دهید، بعد روی «دریافت پاداش» بزنید."),
    "n_full": ("<b>🎉 Order completed</b>\n{type} — {title}\nFinal verification runs within {hold_h} hours; rule-breakers free up their spots.",
        "<b>🎉 سفارش شما تکمیل شد!</b>\n{type} — {title}\nتأیید نهایی تا {hold_h} ساعت انجام می‌شود؛ اگر کسی قانون را رعایت نکند، ظرفیتش دوباره باز می‌شود."),
    "n_full_count": ("<b>🎉 Order completed</b>\n{type} — {title}\nAll reaction increases were verified.",
        "<b>🎉 سفارش شما تکمیل شد!</b>\n{type} — {title}\nهمه‌ی افزایش واکنش‌ها تأیید شد."),
    "n_admin_restored": ("<b>✅ Access restored</b>\nThe bot's access to {title} is back — your order is live again.",
        "<b>✅ دسترسی برگشت</b>\nدسترسی ربات در «{title}» برقرار شد و سفارش شما ادامه دارد."),
    "n_admin_lost": ("<b>⚠️ Order paused</b>\nThe bot lost admin access to {title}. Add it back as admin — the order resumes automatically.",
        "<b>⚠️ سفارش شما موقتاً متوقف شد</b>\nربات دیگر ادمین «{title}» نیست. دوباره ادمین‌اش کنید؛ سفارش خودکار ادامه می‌یابد."),
})
