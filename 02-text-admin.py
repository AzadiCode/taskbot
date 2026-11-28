# -*- coding: utf-8 -*-
# 02-text-admin.py — متن پنل ادمین در ربات، پخش همگانی، بازنشر
# ویرایش این فایل وقتی: متن بخش مدیریت
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

S.update({
    # ───────── Admin ─────────
    "ad_stats": (
        "<b>Statistics</b>\n<blockquote><b>Users:</b> <code>{users}</code>\n<b>Active orders:</b> <code>{active}</code>\n"
        "<b>Pending:</b> <code>{pending}</code>\n<b>Paid:</b> <code>{paid}</code>\n<b>Reversed:</b> <code>{rev}</code>\n"
        "<b>Referred:</b> <code>{refs}</code> ({refs_active} active)</blockquote>",
        "<b>آمار</b>\n<blockquote><b>کاربران:</b> <code>{users}</code>\n<b>سفارش‌های فعال:</b> <code>{active}</code>\n"
        "<b>در انتظار:</b> <code>{pending}</code>\n<b>پرداخت‌شده:</b> <code>{paid}</code>\n<b>برگشتی:</b> <code>{rev}</code>\n"
        "<b>دعوت‌شده‌ها:</b> <code>{refs}</code> ({refs_active} فعال)</blockquote>"),
    "ad_done": ("Done.", "انجام شد."),
    "ad_unbanned": ("Warnings reset to zero.", "اخطارها صفر شد."),
    "ad_stopped": ("Order stopped and the remaining balance refunded.", "سفارش متوقف و باقی‌مانده بازگردانده شد."),
    "ad_not_found": ("No active order found.", "سفارش فعالی پیدا نشد."),
    "ad_usage": (
        "<b>Admin commands</b>\n\n<code>/stats</code>\n<code>/reactwatch</code>\n<code>/give &lt;uid&gt; &lt;n&gt;</code>\n"
        "<code>/unban &lt;uid&gt;</code>\n<code>/stop &lt;order_id&gt;</code>",
        "<b>دستورهای مدیر</b>\n\n<code>/stats</code>\n<code>/reactwatch</code>\n<code>/give &lt;uid&gt; &lt;n&gt;</code>\n"
        "<code>/unban &lt;uid&gt;</code>\n<code>/stop &lt;order_id&gt;</code>"),
})


S.update({
    "b_rp_moved": ("Moved — open the new post", "منتقل شد — مشاهده پست جدید"),
    "rp_notice": (
        "<b>♻️ Open tasks are back in the channel!</b>\n<blockquote>{tasks}</blockquote>\n"
        "Spots are limited — complete them and collect your ⭐ Stars 👇",
        "<b>♻️ تسک‌های باز دوباره در کانال!</b>\n<blockquote>{tasks}</blockquote>\n"
        "ظرفیت محدود است؛ انجام دهید و استارز خود را دریافت کنید ⭐👇"),
})
