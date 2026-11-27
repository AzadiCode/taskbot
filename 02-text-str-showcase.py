# -*- coding: utf-8 -*-
"""پست‌های عمومی ویترین (دوزبانه: فارسی اول، انگلیسی در نقل‌قول جمع‌شونده)، کارت تسک، دستورالعمل هر نوع،
پایش واکنش‌ها و اعلان‌های مالک سفارش (تکمیل/توقف ادمین).
Public showcase post texts (bilingual), task cards, per-type instructions, reaction monitor, owner notifications.

قاعده / Rule: پست عمومی همیشه اول فارسی، بعد انگلیسی؛ اعداد انگلیسی.
سبک / Style (v67، مطابق JFJ): کارت تسک ۵ خط کوتاه؛ دکمه‌های پست فقط فارسی؛ دستورالعمل به دکمه با ایموجی 🎁 اشاره می‌کند."""

from bot_text_i18n import register_strings

register_strings({   # ─── ویترین و پایش واکنش ───
    "rw_head": ("📊 Reaction monitor\nUpdates arrive only when a count changes — Telegram may group or delay them by a few minutes.\n\n{rows}",
        "📊 پایش واکنش‌ها\nبه‌روزرسانی فقط هنگام تغییر شمارش می‌آید و ممکن است تلگرام آن‌ها را با چند دقیقه تأخیر بفرستد.\n\n{rows}"),
    "rw_empty": ("📊 Reaction monitor\n\nNothing is monitored yet. Place a reaction order and the channel post shows up here automatically.",
        "📊 پایش واکنش‌ها\n\nهنوز پستی زیر پایش نیست. با ثبت سفارش واکنش، پست کانال شما خودکار به این فهرست اضافه می‌شود."),
    "rw_row": ("{title} — post {mid}\n❤️‍🔥 Count: {total}\n"
        "🕐 Last update: {age}\n⏳ Delivery delay: {delay}{extra}",
        "{title} — پست {mid}\n❤️‍🔥 شمارش: {total}\n"
        "🕐 آخرین به‌روزرسانی: {age}\n⏳ تأخیر دریافت: {delay}{extra}"),
    "rw_top": ("\n❤️‍🔥 Top reactions: {list}",
        "\n❤️‍🔥 پرتکرارترین واکنش‌ها: {list}"),
    "rw_camp": ("\n🛒 Active order: {target} requested · {remaining} left · {window}{delta}",
        "\n🛒 سفارش فعال: {target} عدد · {remaining} باقی‌مانده · {window}{delta}"),
    "rw_delta": (" · 📈 change since start {delta}",
        " · 📈 تغییر از شروع سفارش {delta}"),
    "rw_age": ("{m} min {s} s ago",
        "{m} دقیقه و {s} ثانیه پیش"),
    "rw_age_none": ("no update yet",
        "هنوز به‌روزرسانی نرسیده"),
    "rw_delay": ("about {d} s",
        "حدود {d} ثانیه"),
    "listing": ("<b>{type}</b>{tag} — {target}{desc}\n\n"
        "💰 Reward: {reward} ⭐\n"
        "🎯 Spots left: {remaining}\n"
        "{state} · {progress}\n\n"
        "{instruction}",
        "<b>{type}</b>{tag} — {target}{desc}\n\n"
        "💰 پاداش: {reward} ⭐\n"
        "🎯 ظرفیت باقی‌مانده: {remaining}\n"
        "{state} · {progress}\n\n"
        "{instruction}"),
    "tag_repost": ("♻️ Reposted",
        "♻️ بازنشر"),
    "listing_q": ("<b>{type}</b>{tag} — {target}{desc}\n\n"
        "💰 Reward: {reward} ⭐\n"
        "🎯 Spots left: {remaining}\n"
        "{state} · {progress}\n\n"
        "{instruction}",
        "<b>{type}</b>{tag} — {target}{desc}\n\n"
        "💰 پاداش: {reward} ⭐\n"
        "🎯 ظرفیت باقی‌مانده: {remaining}\n"
        "{state} · {progress}\n\n"
        "{instruction}"),
    "ins_done": ("🎉 This task is complete. New tasks are posted here regularly — stay tuned!",
        "🎉 این تسک تکمیل شده است. تسک‌های جدید را در همین کانال دنبال کنید."),
    "ins_count": ("❤️‍🔥 Add the requested reaction to the post, then tap 🎁 within {window}.",
        "❤️‍🔥 واکنش درخواستی را روی پست بگذارید و ظرف {window} روی دکمه‌ی 🎁 بزنید."),
    "ins_react": ("❤️‍🔥 React to the destination message, then tap 🎁.",
        "❤️‍🔥 روی پیام مقصد واکنش بگذارید، بعد روی دکمه‌ی 🎁 بزنید."),
    "ins_join": ("👥 Join the destination, then tap 🎁.",
        "👥 در مقصد عضو شوید، بعد روی دکمه‌ی 🎁 بزنید."),
    "ins_view": ("👁️ Open the destination post, then tap 🎁.",
        "👁️ پست مقصد را ببینید، بعد روی دکمه‌ی 🎁 بزنید."),
    "ins_other": ("✅ Complete the task at the destination, then tap 🎁.",
        "✅ تسک را در مقصد انجام دهید، بعد روی دکمه‌ی 🎁 بزنید."),
    "n_full": ("🎉 Order completed\n{type} — {title}\nFinal verification runs within {hold_h} hours; rule-breakers free up their spots.",
        "🎉 سفارش شما تکمیل شد\n{type} — {title}\nتأیید نهایی تا {hold_h} ساعت انجام می‌شود؛ ظرفیت قانون‌شکن‌ها دوباره باز می‌شود."),
    "n_full_count": ("🎉 Order completed\n{type} — {title}\nAll reaction increases were verified.",
        "🎉 سفارش شما تکمیل شد\n{type} — {title}\nهمه‌ی افزایش واکنش‌ها تأیید شد."),
    "n_admin_restored": ("✅ Access restored\nThe bot's access to {title} is back — your order is live again.",
        "✅ دسترسی برگشت\nدسترسی ربات در «{title}» برقرار شد و سفارش شما ادامه دارد."),
    "n_admin_lost": ("⚠️ Order paused\nThe bot lost admin access to {title}. Add it back as admin — the order resumes automatically.",
        "⚠️ سفارش شما موقتاً متوقف شد\nربات دیگر ادمین «{title}» نیست. دوباره ادمین‌اش کنید تا سفارش ادامه یابد."),
})
