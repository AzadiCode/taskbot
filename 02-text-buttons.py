# -*- coding: utf-8 -*-
# 02-text-buttons.py — متن دکمه‌ها، برچسب‌ها، دلایل رد/شکست
# ویرایش این فایل وقتی: اسم و ایموجی دکمه‌ها
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

S.update({
    # ───────── Buttons (plain text) ─────────
    "b_menu": ("⌂ Main menu", "⌂ منوی اصلی"),
    "b_app": (
        "✦ Mini App",
        "✦ مینی‌اپ"),
    "b_add_channel": ("✚ Add to channel", "✚ افزودن به کانال"),
    "b_add_group": ("✚ Add to group", "✚ افزودن به گروه"),
    "b_added": ("✓ Done, next step", "✓ انجام شد، مرحله بعد"),
    "b_skip": ("Skip", "رد کردن"),
    "b_back": ("← Back", "→ بازگشت"),
    "b_cancel": (
        "✕ Cancel",
        "✕ انصراف"),
    "b_earn": ("★ Earn Stars", "★ کسب استارز"),
    "b_new": (
        "✚ New order",
        "✚ سفارش جدید"),
    "b_my": (
        "◆ Grow channel & group",
        "◆ رشد کانال و گروه"),
    "b_mine": ("❖ My orders", "❖ سفارش‌های من"),
    "b_ref": ("✧ Invite friends", "✧ دعوت دوستان"),
    "b_acc": ("✦ Account", "✦ حساب کاربری"),
    "b_acc_dot": ("✦ Account ●", "✦ حساب کاربری ●"),
    "b_help": ("◇ Help", "◇ راهنما"),
    "b_lang": ("◇ Language", "◇ زبان"),
    "b_refresh": ("↻ Refresh", "↻ به‌روزرسانی"),
    "b_showcase": ("★ Open tasks", "★ ورود به تسک‌ها"),
    "b_view_showcase": ("View in showcase", "مشاهده در ویترین"),
    "b_back_showcase": ("Back to showcase", "بازگشت به ویترین"),
    "b_share": ("Share link", "اشتراک‌گذاری لینک"),
    "b_done": ("I have completed it", "انجامش دادم"),
    "b_back_target": ("Back to destination", "بازگشت به مقصد"),
    "b_target": ("◆ Mission", "◆ ماموریت"),
    "b_claim": ("✦ Claim", "✦ پاداش"),
    "b_order": ("✚ Place order", "✚ ثبت سفارش"),
    "b_confirm": (
        "✓ Confirm · {cost} Stars",
        "✓ تأیید · {cost} استارز"),
    "b_yes_cancel": ("Yes, cancel order", "بله، سفارش لغو شه"),
    "b_cancel_n": ("Cancel #{n}", "لغو شماره {n}"),
    "b_next": ("Next task", "تسک بعدی"),
    "b_watch": ("Reaction monitor", "پایش ریکشن‌ها"),
    "b_win2": ("15 seconds", "۱۵ ثانیه"),
    "b_win5": ("1 minute", "۱ دقیقه"),
    "b_cancel_campaign": ("Cancel order", "لغو سفارش"),
    "b_full": ("Task completed", "تسک تکمیل شد ✓"),
    "b_legacy": ("Retired verification method", "روش تأیید قدیمی غیرفعال"),
    "type_btn": (
        "{name} · {cost} ★",
        "{name} · {cost} ★"),

    # ───────── Plain labels ─────────
    "tn_join": (
        "👥 Members",
        "👥 عضو"),
    "tn_react": (
        "❤️‍🔥 Reactions",
        "❤️‍🔥 ریکشن"),
    "tn_view": (
        "👁️ Views",
        "👁️ ویو"),
    "st_active": ("Active", "فعال"),
    "st_done": ("Completed", "تکمیل‌شده"),
    "st_cancelled": ("Cancelled", "لغو شده"),
    "st_waiting": ("Awaiting update", "در انتظار به‌روزرسانی"),
    "st_full": ("Task completed ✓", "تسک تکمیل شد ✓"),
    "st_legacy": ("Inactive (retired verification)", "غیرفعال (روش تأیید قدیمی)"),
    "st_admin_paused": ("Paused (bot access)", "متوقف موقت (دسترسی ربات)"),
    "friend": ("friend", "کاربر"),
    "unknown": ("unknown", "نامشخص"),
    "lbl_custom": ("Custom emoji", "ایموجی اختصاصی"),
    "lbl_paid": ("Paid reaction", "واکنش پولی"),
    "user_fallback": ("A user", "یک کاربر"),
    "campaign_fallback": ("Order", "سفارش"),
    "share_text": ("✦ Memberland — free growth for your Telegram channel! Do quick tasks, earn Stars, then use them to get members, reactions and views. No payment, no catch. @mmberland",
                   "✦ ممبرلند؛ رشد رایگان کانال و گروه تلگرامی! چند تا تسک ساده انجام بده، استارز جمع کن و باهاش عضو، ریکشن و بازدید بگیر. بدون پرداخت و بدون شرط. @mmberland"),

    # ───────── Failure reasons (used inside notifications) ─────────
    "r_stopped": ("The order was stopped before verification and the spot was returned.",
                  "سفارش پیش از تأیید متوقف شد و ظرفیت آن بازگردانده شد."),
    "r_paused": ("The order has been stopped.", "سفارش متوقف شده است."),
    "r_no_increase": ("No verifiable increase in the count was received within the time limit.",
                      "در مهلت تعیین‌شده، افزایش قابل‌تأییدی در شمارش دریافت نشد."),
    "r_left": ("You left the channel or removed your reaction, so the Stars for this task were reversed.",
               "از کانال خارج شده‌اید یا واکنش خود را برداشته‌اید؛ استارز این تسک برگشت داده شد."),

    # ───────── Language picker is built separately (see LANG_PICK) ─────────
})
