# -*- coding: utf-8 -*-
# 02-text-listing.py — متن کارت ویترین و اعلان‌های صاحب سفارش
# ویرایش این فایل وقتی: متن پست کانال و اعلان‌ها
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

S.update({
    # ───────── Campaign / showcase post ─────────
    "listing": (
        "<b>{type}</b>{tag} · {target}{desc}\n"
        "<blockquote>🎁 <b>Reward:</b> <code>{reward}</code> Stars\n"
        "📦 <b>Spots left:</b> <code>{remaining}</code>\n"
        "<b>Status:</b> {state}\n"
        "{progress}</blockquote>\n"
        "{instruction}",
        "<b>{type}</b>{tag} · {target}{desc}\n"
        "<blockquote>🎁 <b>پاداش:</b> <code>{reward}</code> استارز\n"
        "📦 <b>ظرفیت باقی‌مانده:</b> <code>{remaining}</code>\n"
        "<b>وضعیت:</b> {state}\n"
        "{progress}</blockquote>\n"
        "{instruction}"),
    "tag_repost": ("Reposted", "بازنشر"),
    "listing_q": (
        "<b>🌐 English translation · ترجمه انگلیسی</b>\n<b>{type}</b>{tag} · {target}{desc}\n<b>Reward:</b> <code>{reward}</code> Stars⭐\n"
        "<b>Remaining spots:</b> <code>{remaining}</code>\n<b>Status:</b> {state}\n{progress}\n{instruction}",
        ""),
    "ins_done": ("This task is complete 🎉 New tasks are posted in this channel regularly.",
                 "این تسک تکمیل شده است 🎉 تسک‌های جدید به‌طور مرتب در همین کانال منتشر می‌شود."),
    "ins_count": ("Add the requested reaction to the post, then tap <b>Claim reward</b> within {window}.",
                  "واکنش درخواستی را روی پست ثبت کنید و ظرف {window} روی «دریافت پاداش» بزنید."),
    "ins_react": ("React to the destination message, then tap <b>Claim reward</b>.",
                  "روی پیام مقصد واکنش بزنید، سپس روی «دریافت پاداش» بزنید."),
    "ins_join": ("Join the destination, then tap <b>Claim reward</b>.",
                 "در مقصد عضو شوید، سپس روی «دریافت پاداش» بزنید."),
    "ins_view": ("Open the destination post, then tap <b>Claim reward</b>.",
                 "پست مقصد را مشاهده کنید، سپس روی «دریافت پاداش» بزنید."),
    "ins_other": ("Complete the task at the destination, then tap <b>Claim reward</b>.",
                  "تسک را در مقصد انجام دهید، سپس روی «دریافت پاداش» بزنید."),

    # ───────── Notifications to campaign owners ─────────
    "n_full": (
        "<b>Order completed</b>\n<blockquote>{type} — {title}</blockquote>\n"
        "Final verification runs within {hold_h} hours. If a participant breaks the rules, their spot reopens.",
        "<b>سفارش تکمیل شد</b>\n<blockquote>{type} — {title}</blockquote>\n"
        "تأیید نهایی طی {hold_h} ساعت انجام می‌شود و در صورت تخلف هر شرکت‌کننده، ظرفیت او دوباره باز می‌شود."),
    "n_full_count": (
        "<b>Order completed</b>\n<blockquote>{type} — {title}</blockquote>\nThe reaction increases were verified.",
        "<b>سفارش تکمیل شد</b>\n<blockquote>{type} — {title}</blockquote>\nافزایش واکنش‌ها تأیید شد."),
    "n_admin_restored": (
        "<b>Access restored</b>\n\nThe bot's access to <b>{title}</b> is back and the order is active again.",
        "<b>دسترسی بازیابی شد</b>\n\nدسترسی ربات در «{title}» برگشت و سفارش دوباره فعال است."),
    "n_admin_lost": (
        "<b>Order paused</b>\n\nThe bot lost administrator access to <b>{title}</b>. The order is paused and resumes once access is restored.",
        "<b>سفارش متوقف شد</b>\n\nربات دسترسی ادمین «{title}» را از دست داده است. سفارش موقتاً متوقف شد و پس از بازیابی دسترسی ادامه می‌یابد."),
})
