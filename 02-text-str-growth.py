# -*- coding: utf-8 -*-
"""متن‌های موتور رشد: هدیه‌ی روزانه، گردونه، لیدربرد، لول‌ها، دستاوردها، یادآورها و اعلان بازنشر.
منطق در 08-growth-* است؛ این‌جا فقط متن.
Growth texts: daily gift, lucky wheel, leaderboard, levels, achievements, reminders, repost notice."""

from bot_text_i18n import register_strings

register_strings({   # ─── رشد (هدیه/گردونه/لیدربرد/لول/دستاورد/یادآور/بازنشر) ───
    "g_gift_ok": ("<b>🎁 Daily gift collected!</b>\n💰 +{reward} ⭐{bonus}\n🔥 Streak: {streak} day(s)\n{cal}\n⏭ Tomorrow: +{next} ⭐",
        "<b>🎁 هدیه‌ی روزانه دریافت شد!</b>\n💰 +{reward} ⭐{bonus}\n🔥 استریک: {streak} روز\n{cal}\n⏭ فردا: +{next} ⭐ — استریک را نگه دارید!"),
    "g_milestone": ("\n🏅 Streak milestone bonus: +{n} ⭐",
        "\n🏅 جایزه‌ی استریک: +{n} ⭐"),
    "g_gift_wait": ("<b>🎁 Daily gift</b>\n✅ Today's gift is already collected\n🔥 Streak: {streak} day(s)\n"
        "⏳ Next gift: {hours}h {mins}m — +{next} ⭐\n{cal}\n💡 One task today unlocks your free 🎰 spin.",
        "<b>🎁 هدیه‌ی روزانه</b>\n✅ هدیه‌ی امروز را گرفته‌اید\n🔥 استریک: {streak} روز\n"
        "⏳ هدیه‌ی بعدی: {hours} ساعت و {mins} دقیقه دیگر — +{next} ⭐\n{cal}\n💡 با یک تسک امروز، چرخش رایگان 🎰 باز می‌شود."),
    "g_gift_join": ("<b>🔒 Members-only gift</b>\n\nThe daily gift is for members of the task channel. Join, then tap <b>✅ Check membership</b>.",
        "<b>🔒 هدیه‌ی مخصوص اعضا</b>\n\nهدیه‌ی روزانه مخصوص اعضای کانال تسک‌هاست. عضو شوید و بعد «✅ بررسی عضویت» را بزنید."),
    "g_wheel_locked": ("<b>🎰 Lucky wheel</b>\n🔒 Finish 1 task today to unlock your free spin.\n💰 Prizes: 1 to {top} ⭐",
        "<b>🎰 گردونه‌ی شانس</b>\n🔒 برای باز شدن چرخش رایگان، امروز 1 تسک تمام کنید.\n💰 جوایز: از 1 تا {top} ⭐"),
    "g_wheel_ready": ("<b>🎰 Lucky wheel</b>\n✨ Your free spin for today is ready!\n💰 Prizes: 1 to {top} ⭐",
        "<b>🎰 گردونه‌ی شانس</b>\n✨ چرخش رایگان امروزتان آماده است!\n💰 جوایز: از 1 تا {top} ⭐"),
    "g_wheel_used": ("<b>🎰 Lucky wheel</b>\n✅ Already spun today — come back tomorrow!",
        "<b>🎰 گردونه‌ی شانس</b>\n✅ امروز چرخاندید؛ فردا دوباره!"),
    "g_wheel_win": ("<b>🎰 Lucky wheel</b>\n\n<code>{reel}</code>\n🎉 You won: +{prize} ⭐",
        "<b>🎰 گردونه‌ی شانس</b>\n\n<code>{reel}</code>\n🎉 برنده شدید: +{prize} ⭐"),
    "g_wheel_spin": ("<b>🎰 Lucky wheel</b>\n\n<code>{reel}</code>",
        "<b>🎰 گردونه‌ی شانس</b>\n\n<code>{reel}</code>"),
    "g_lb": ("<b>🏆 Weekly leaderboard</b>\n{board} · resets every Monday (UTC)\n\n{rows}\n\n"
        "🎖 Your rank: {rank} · ⭐ Score: <code>{score}</code>\n💰 Weekly prizes: {prizes} ⭐",
        "<b>🏆 برترین‌های هفته</b>\n{board} · هر دوشنبه از نو (UTC)\n\n{rows}\n\n"
        "🎖 رتبه‌ی شما: {rank} · ⭐ امتیاز: <code>{score}</code>\n💰 جوایز هفتگی: {prizes} ⭐"),
    "g_lb_empty": ("🌱 No scores yet — be the first this week!", "🌱 هنوز امتیازی ثبت نشده؛ این هفته اولین نفر باشید!"),
    "g_rank_none": ("not ranked yet", "هنوز رتبه‌ای ندارید"),
    "g_you": ("← you", "← شما"),
    "g_levelup": ("<b>🎖 {icon} Level up!</b>\nYou reached <b>{level}</b>.\n💰 Bonus: +{bonus} ⭐\n🔓 Perks: gift ×{mult} · {cap} tasks/day",
        "<b>🎖 {icon} لول تازه!</b>\nبه سطح <b>{level}</b> رسیدید.\n💰 جایزه: +{bonus} ⭐\n🔓 مزایا: هدیه ×{mult} · {cap} تسک در روز"),
    "g_progress": ("\n{icon} <b>{level}</b> {bar} <code>{prog}</code>\n🎯 Today: <code>{today}</code> / {cap}{golden}",
        "\n{icon} <b>{level}</b> {bar} <code>{prog}</code>\n🎯 امروز: <code>{today}</code> از {cap}{golden}"),
    "g_golden_line": ("\n⚡ Golden hour: rewards ×{m}",
        "\n⚡ ساعت طلایی: پاداش ×{m}"),
    "g_golden_menu": ("\n⚡ <b>Golden hour is live!</b> Task rewards are ×{m} until {end}:00 UTC.",
        "\n⚡ <b>ساعت طلایی شروع شد!</b> پاداش تسک‌ها تا ساعت {end}:00 (UTC) ×{m} است."),
    "g_menu_line": ("\n{icon} <b>{level}</b> {bar} <code>{prog}</code>\n🔥 Streak: {streak} day(s){gift}",
        "\n{icon} <b>{level}</b> {bar} <code>{prog}</code>\n🔥 استریک: {streak} روز{gift}"),
    "g_menu_gift": ("\n🎁 <b>Your daily gift is ready!</b>", "\n🎁 <b>هدیه‌ی روزانه‌تان آماده است!</b>"),
    "g_acc_extra": ("{icon} <b>{level}</b> {bar} <code>{prog}</code>\n"
        "🔓 Perks: gift ×{mult} · {cap} tasks/day\n"
        "🔥 Streak: {streak} (best {best})\n"
        "🏅 Achievements: {ach} / {total}\n"
        "🏆 Weekly rank: {rank}",
        "{icon} <b>{level}</b> {bar} <code>{prog}</code>\n"
        "🔓 مزایا: هدیه ×{mult} · {cap} تسک در روز\n"
        "🔥 استریک: {streak} (رکورد {best})\n"
        "🏅 دستاوردها: {ach} از {total}\n"
        "🏆 رتبه‌ی هفتگی: {rank}"),
    "g_ach": ("<b>🏅 Achievements</b>\n{n} of {total} unlocked\n\n{rows}",
        "<b>🏅 دستاوردها</b>\n{n} از {total} باز شده\n\n{rows}"),
    "g_ach_new": ("<b>🏅 New achievement!</b>\n{rows}\n💰 Total reward: +{total} ⭐",
        "<b>🏅 دستاورد جدید!</b>\n{rows}\n💰 مجموع پاداش: +{total} ⭐"),
    "g_ladder": ("\n\n<b>👥 Invite milestones</b>\n{rows}",
        "\n\n<b>👥 پله‌های دعوت</b>\n{rows}"),
    "g_ladder_row": ("{mark} <b>{need}</b> active friends — +{reward} ⭐",
        "{mark} <b>{need}</b> دوست فعال — +{reward} ⭐"),
    "g_rm_risk": ("<b>🔥 Your {streak}-day streak is at risk!</b>\nCollect today's gift to keep it alive — +{reward} ⭐ is waiting.",
        "<b>🔥 استریک {streak} روزه‌ی شما در خطر است!</b>\nهدیه‌ی امروز را بگیرید تا نشکند — +{reward} ⭐ منتظرتان است."),
    "g_rm_gift": ("<b>🎁 Your daily gift is ready</b>\n+{reward} ⭐ and {open} open tasks are waiting for you.",
        "<b>🎁 هدیه‌ی روزانه‌تان آماده است</b>\n+{reward} ⭐ و {open} تسک باز منتظرتان است."),
    "g_rm_off": ("<b>🔕 Reminders turned off</b>\nYou can turn them back on anytime from Account.",
        "<b>🔕 یادآور خاموش شد</b>\nهر وقت خواستید از «حساب کاربری» دوباره روشنش کنید."),
    "g_welcome_bonus": ("\n🤝 Invite bonus: +{n} ⭐", "\n🤝 جایزه‌ی دعوت: +{n} ⭐"),
    "rp_notice": ("<b>♻️ Open tasks are back!</b>\n{tasks}\nSpots are limited — complete them and collect your ⭐ Stars 👇",
        "<b>♻️ تسک‌های باز برگشتند!</b>\n{tasks}\nظرفیت محدود است؛ انجامشان دهید و استارزهایتان را بردارید ⭐👇"),
})
