# -*- coding: utf-8 -*-
"""متن‌های پنل مدیریت داخل ربات (ad_*). ویرایش سبک فقط؛ فرمت/کلیدها ثابت.
Admin command texts (ad_*)."""

from bot_text_i18n import register_strings

register_strings({   # ─── ادمین ───
    "ad_stats": ("🛡 Statistics\n👥 Users: {users}\n🛒 Active orders: {active}\n"
        "⏳ Pending: {pending}\n✅ Paid: {paid}\n↩️ Reversed: {rev}\n"
        "👥 Referred: {refs} ({refs_active} active)",
        "🛡 آمار\n👥 کاربران: {users}\n🛒 سفارش فعال: {active}\n"
        "⏳ در انتظار: {pending}\n✅ پرداخت‌شده: {paid}\n↩️ برگشتی: {rev}\n"
        "👥 دعوت‌شده: {refs} ({refs_active} فعال)"),
    "ad_done": ("✅ Done.", "✅ انجام شد."),
    "ad_unbanned": ("✅ Warnings reset to zero.", "✅ اخطارها صفر شد."),
    "ad_stopped": ("✅ Order stopped and the remaining balance refunded.", "✅ سفارش متوقف و باقی‌مانده برگشت داده شد."),
    "ad_not_found": ("❌ No active order found.", "❌ سفارش فعالی پیدا نشد."),
    "ad_usage": ("🛡 Admin commands\n\n<code>/stats</code> — statistics\n<code>/reactwatch</code> — reaction diagnostics\n"
        "<code>/give &lt;uid&gt; &lt;n&gt;</code> — adjust points\n<code>/unban &lt;uid&gt;</code> — reset warnings\n<code>/stop &lt;order_id&gt;</code> — stop an order",
        "🛡 دستورهای مدیر\n\n<code>/stats</code> — آمار\n<code>/reactwatch</code> — عیب‌یابی واکنش‌ها\n"
        "<code>/give &lt;uid&gt; &lt;n&gt;</code> — تغییر امتیاز\n<code>/unban &lt;uid&gt;</code> — صفر کردن اخطار\n<code>/stop &lt;order_id&gt;</code> — توقف سفارش"),
})
