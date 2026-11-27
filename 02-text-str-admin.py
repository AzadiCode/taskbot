# -*- coding: utf-8 -*-
"""متن‌های پنل مدیریت داخل ربات (ad_*). ویرایش سبک فقط؛ فرمت/کلیدها ثابت.
Admin command texts (ad_*)."""

from bot_text_i18n import register_strings

register_strings({   # ─── ادمین ───
    "ad_stats": ("<b>🛡 Statistics</b>\n<blockquote>👥 <b>Users:</b> <code>{users}</code>\n🛒 <b>Active orders:</b> <code>{active}</code>\n"
        "⏳ <b>Pending:</b> <code>{pending}</code>\n✅ <b>Paid:</b> <code>{paid}</code>\n↩️ <b>Reversed:</b> <code>{rev}</code>\n"
        "👥 <b>Referred:</b> <code>{refs}</code> ({refs_active} active)</blockquote>",
        "<b>🛡 آمار</b>\n<blockquote>👥 <b>کاربران:</b> <code>{users}</code>\n🛒 <b>سفارش فعال:</b> <code>{active}</code>\n"
        "⏳ <b>در انتظار:</b> <code>{pending}</code>\n✅ <b>پرداخت‌شده:</b> <code>{paid}</code>\n↩️ <b>برگشتی:</b> <code>{rev}</code>\n"
        "👥 <b>دعوت‌شده:</b> <code>{refs}</code> ({refs_active} فعال)</blockquote>"),
    "ad_done": ("✅ Done.", "✅ انجام شد."),
    "ad_unbanned": ("✅ Warnings reset to zero.", "✅ اخطارها صفر شد."),
    "ad_stopped": ("✅ Order stopped and the remaining balance refunded.", "✅ سفارش متوقف و باقی‌مانده برگشت داده شد."),
    "ad_not_found": ("❌ No active order found.", "❌ سفارش فعالی پیدا نشد."),
    "ad_usage": ("<b>🛡 Admin commands</b>\n\n<code>/stats</code> — statistics\n<code>/reactwatch</code> — reaction diagnostics\n"
        "<code>/give &lt;uid&gt; &lt;n&gt;</code> — adjust points\n<code>/unban &lt;uid&gt;</code> — reset warnings\n<code>/stop &lt;order_id&gt;</code> — stop an order",
        "<b>🛡 دستورهای مدیر</b>\n\n<code>/stats</code> — آمار\n<code>/reactwatch</code> — عیب‌یابی واکنش‌ها\n"
        "<code>/give &lt;uid&gt; &lt;n&gt;</code> — تغییر امتیاز\n<code>/unban &lt;uid&gt;</code> — صفر کردن اخطار\n<code>/stop &lt;order_id&gt;</code> — توقف سفارش"),
})
