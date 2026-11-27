# -*- coding: utf-8 -*-
"""متن‌های موتور رشد: هدیه‌ی روزانه، گردونه، لیدربرد، لول‌ها، دستاوردها، یادآورها و اعلان بازنشر.
منطق در 08-growth-* است؛ این‌جا فقط متن.
Growth texts: daily gift, lucky wheel, leaderboard, levels, achievements, reminders, repost notice.

سبک / Style (v67، مطابق JFJ): خط‌های کوتاه؛ هر خط حداکثر یک ایموجی؛ بدون بلوک‌های تزئینی و بدون نوار ▰▱.
{cal} (تقویم استریک) و {reel} (چرخ گردونه) محتوای تصویری معنادار خودشان هستند و حفظ شده‌اند."""

from bot_text_i18n import register_strings

register_strings({   # ─── رشد (هدیه/گردونه/لیدربرد/لول/دستاورد/یادآور/بازنشر) ───
    "g_gift_ok": ("🎁 Daily gift collected!\n💰 +{reward} ⭐{bonus}\n🔥 Streak: {streak} day(s)\n{cal}\nTomorrow: +{next} ⭐",
        "🎁 هدیه‌ی روزانه دریافت شد.\n💰 +{reward} ⭐{bonus}\n🔥 استریک: {streak} روز\n{cal}\nفردا: +{next} ⭐"),
    "g_milestone": ("\n🏅 Streak milestone bonus: +{n} ⭐",
        "\n🏅 جایزه‌ی استریک: +{n} ⭐"),
    "g_gift_wait": ("🎁 Daily gift\n✅ Today's gift is already collected\n🔥 Streak: {streak} day(s)\n"
        "⏳ Next gift: {hours}h {mins}m — +{next} ⭐\n{cal}\n💡 One task today unlocks a free 🎰 spin.",
        "🎁 هدیه‌ی روزانه\n✅ هدیه‌ی امروز را گرفته‌اید\n🔥 استریک: {streak} روز\n"
        "⏳ هدیه‌ی بعدی: {hours} ساعت و {mins} دقیقه دیگر — +{next} ⭐\n{cal}\n💡 با یک تسک امروز، چرخش رایگان 🎰 باز می‌شود."),
    "g_gift_join": ("🔒 The daily gift is for members of the task channel.\nJoin first, then tap «✅ Check membership».",
        "🔒 هدیه‌ی روزانه مخصوص اعضای کانال تسک‌هاست.\nابتدا عضو شوید، بعد «✅ بررسی عضویت» را بزنید."),
    "g_wheel_locked": ("🎰 Lucky wheel\n🔒 Finish 1 task today to unlock your free spin.\n💰 Prizes: 1 to {top} ⭐",
        "🎰 گردونه\n🔒 برای باز شدن چرخش رایگان، امروز 1 تسک تمام کنید.\n💰 جوایز: از 1 تا {top} ⭐"),
    "g_wheel_ready": ("🎰 Lucky wheel\n✅ Your free spin for today is ready.\n💰 Prizes: 1 to {top} ⭐",
        "🎰 گردونه\n✅ چرخش رایگان امروزتان آماده است.\n💰 جوایز: از 1 تا {top} ⭐"),
    "g_wheel_used": ("🎰 Lucky wheel\n✅ Already spun today — come back tomorrow!",
        "🎰 گردونه\n✅ امروز چرخاندید؛ فردا دوباره!"),
    "g_wheel_win": ("🎰 Lucky wheel\n\n{reel}\n🎉 You won: +{prize} ⭐",
        "🎰 گردونه\n\n{reel}\n🎉 برنده شدید: +{prize} ⭐"),
    "g_wheel_spin": ("🎰 Lucky wheel\n\n{reel}",
        "🎰 گردونه\n\n{reel}"),
    "g_lb": ("🏆 Weekly leaderboard\n{board} · resets every Monday (UTC)\n\n{rows}\n\n"
        "🎖 Your rank: {rank} · ⭐ Score: {score}\n💰 Weekly prizes: {prizes} ⭐",
        "🏆 برترین‌های هفته\n{board} · هر دوشنبه از نو (UTC)\n\n{rows}\n\n"
        "🎖 رتبه‌ی شما: {rank} · ⭐ امتیاز: {score}\n💰 جوایز هفتگی: {prizes} ⭐"),
    "g_lb_empty": ("🌱 No scores yet — be the first this week!", "🌱 هنوز امتیازی ثبت نشده؛ این هفته اولین نفر باشید!"),
    "g_rank_none": ("not ranked yet", "هنوز رتبه‌ای ندارید"),
    "g_you": ("← you", "← شما"),
    "g_levelup": ("🎖 {icon} Level up!\nYou reached {level}.\n💰 Bonus: +{bonus} ⭐\n🔓 Perks: gift ×{mult} · {cap} tasks/day",
        "🎖 {icon} لول تازه!\nبه سطح {level} رسیدید.\n💰 جایزه: +{bonus} ⭐\n🔓 مزایا: هدیه ×{mult} · {cap} تسک در روز"),
    "g_progress": ("\n{icon} {level} — {prog}\n🎯 Today: {today} / {cap}{golden}",
        "\n{icon} {level} — {prog}\n🎯 امروز: {today} از {cap}{golden}"),
    "g_golden_line": ("\n⚡ Golden hour: rewards ×{m}",
        "\n⚡ ساعت طلایی: پاداش ×{m}"),
    "g_golden_menu": ("\n⚡ Golden hour is live! Task rewards are ×{m} until {end}:00 UTC.",
        "\n⚡ ساعت طلایی شروع شد! پاداش تسک‌ها تا ساعت {end}:00 (UTC) ×{m} است."),
    "g_menu_line": ("\n{icon} {level} — {prog}\n🔥 Streak: {streak} day(s){gift}",
        "\n{icon} {level} — {prog}\n🔥 استریک: {streak} روز{gift}"),
    "g_menu_gift": ("\n🎁 Your daily gift is ready!", "\n🎁 هدیه‌ی روزانه‌تان آماده است!"),
    "g_acc_extra": ("{icon} {level} — {prog}\n"
        "🔓 Perks: gift ×{mult} · {cap} tasks/day\n"
        "🔥 Streak: {streak} (best {best})\n"
        "🏅 Achievements: {ach} / {total}\n"
        "🏆 Weekly rank: {rank}",
        "{icon} {level} — {prog}\n"
        "🔓 مزایا: هدیه ×{mult} · {cap} تسک در روز\n"
        "🔥 استریک: {streak} (رکورد {best})\n"
        "🏅 دستاوردها: {ach} از {total}\n"
        "🏆 رتبه‌ی هفتگی: {rank}"),
    "g_ach": ("🏅 Achievements\n{n} of {total} unlocked\n\n{rows}",
        "🏅 دستاوردها\n{n} از {total} باز شده\n\n{rows}"),
    "g_ach_new": ("🏅 New achievement!\n{rows}\n💰 Total reward: +{total} ⭐",
        "🏅 دستاورد جدید!\n{rows}\n💰 مجموع پاداش: +{total} ⭐"),
    "g_ladder": ("\n\n👥 Invite milestones\n{rows}",
        "\n\n👥 پله‌های دعوت\n{rows}"),
    "g_ladder_row": ("{mark} {need} active friends — +{reward} ⭐",
        "{mark} {need} دوست فعال — +{reward} ⭐"),
    "g_rm_risk": ("🔥 Your {streak}-day streak is at risk!\nCollect today's gift to keep it alive — +{reward} ⭐ is waiting.",
        "🔥 استریک {streak} روزه‌ی شما در خطر است!\nهدیه‌ی امروز را بگیرید تا نشکند — +{reward} ⭐ منتظرتان است."),
    "g_rm_gift": ("🎁 Your daily gift is ready\n+{reward} ⭐ and {open} open tasks are waiting for you.",
        "🎁 هدیه‌ی روزانه‌تان آماده است\n+{reward} ⭐ و {open} تسک باز منتظرتان است."),
    "g_rm_off": ("🔕 Reminders turned off\nYou can turn them back on anytime from Account.",
        "🔕 یادآور خاموش شد\nهر وقت خواستید از «حساب کاربری» دوباره روشنش کنید."),
    "g_welcome_bonus": ("\n🤝 Invite bonus: +{n} ⭐", "\n🤝 جایزه‌ی دعوت: +{n} ⭐"),
    "rp_notice": ("♻️ Open tasks are back!\n{tasks}\nSpots are limited — complete them and collect your ⭐ Stars.",
        "♻️ تسک‌های باز برگشتند!\n{tasks}\nظرفیت محدود است؛ انجامشان دهید و استارزهایتان را بردارید."),
})
