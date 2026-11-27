# -*- coding: utf-8 -*-
"""متن‌های موتور رشد: هدیه‌ی روزانه، گردونه، لیدربرد، لول‌ها، دستاوردها، یادآورها و اعلان بازنشر.
منطق در 08-growth-* است؛ این‌جا فقط متن.
Growth texts: daily gift, lucky wheel, leaderboard, levels, achievements, reminders, repost notice."""

from bot_text_i18n import register_strings

register_strings({   # ─── رشد (هدیه/گردونه/لیدربرد/لول/دستاورد/یادآور/بازنشر) ───
    "g_gift_ok": ("<b>🎁 Daily gift collected!</b>\n<blockquote>💰 <b>Reward:</b> <code>+{reward}</code> ⭐{bonus}\n"
        "🔥 <b>Streak:</b> <code>{streak}</code> day(s)</blockquote>\n{cal}\n"
        "<i>⏭ Tomorrow: <code>+{next}</code> ⭐ — keep the streak alive!</i>",
        "<b>🎁 هدیه‌ی روزانه دریافت شد!</b>\n<blockquote>💰 <b>پاداش:</b> <code>+{reward}</code> ⭐{bonus}\n"
        "🔥 <b>استریک:</b> <code>{streak}</code> روز</blockquote>\n{cal}\n"
        "<i>⏭ فردا: <code>+{next}</code> ⭐ — استریک را نگه دار!</i>"),
    "g_milestone": ("\n🏅 <b>Streak milestone bonus:</b> <code>+{n}</code> ⭐",
        "\n🏅 <b>جایزه‌ی استریک:</b> <code>+{n}</code> ⭐"),
    "g_gift_wait": ("<b>🎁 Daily gift</b>\n<blockquote>✅ Today's gift is already collected\n"
        "🔥 <b>Streak:</b> <code>{streak}</code> day(s)\n⏳ <b>Next gift in:</b> {hours}h {mins}m — <code>+{next}</code> ⭐</blockquote>\n{cal}\n"
        "<i>💡 Tip: finish one task today to unlock your free 🎰 spin.</i>",
        "<b>🎁 هدیه‌ی روزانه</b>\n<blockquote>✅ هدیه‌ی امروز را قبلاً گرفتی\n"
        "🔥 <b>استریک:</b> <code>{streak}</code> روز\n⏳ <b>هدیه‌ی بعدی:</b> {hours} ساعت و {mins} دقیقه دیگر — <code>+{next}</code> ⭐</blockquote>\n{cal}\n"
        "<i>💡 نکته: با یک تسک در امروز، چرخش رایگان 🎰 باز می‌شود.</i>"),
    "g_gift_join": ("<b>🔒 Members-only gift</b>\n\nThe daily gift is for members of the task channel. Join, then tap <b>✅ Check membership</b>.",
        "<b>🔒 هدیه‌ی مخصوص اعضا</b>\n\nهدیه‌ی روزانه مخصوص اعضای کانال تسک‌هاست. عضو شو و بعد «✅ بررسی عضویت» را بزن."),
    "g_wheel_locked": ("<b>🎰 Lucky wheel</b>\n<blockquote>🔒 Finish at least <b>1 task</b> today to unlock your free spin.\n"
        "💰 <b>Prizes:</b> <code>1</code> to <code>{top}</code> ⭐</blockquote>",
        "<b>🎰 گردونه‌ی شانس</b>\n<blockquote>🔒 برای باز شدن چرخش رایگان، امروز دست‌کم <b>1 تسک</b> تمام کن.\n"
        "💰 <b>جوایز:</b> از <code>1</code> تا <code>{top}</code> ⭐</blockquote>"),
    "g_wheel_ready": ("<b>🎰 Lucky wheel</b>\n<blockquote>✨ Your free spin for today is ready!\n"
        "💰 <b>Prizes:</b> <code>1</code> to <code>{top}</code> ⭐</blockquote>",
        "<b>🎰 گردونه‌ی شانس</b>\n<blockquote>✨ چرخش رایگان امروزت آماده است!\n"
        "💰 <b>جوایز:</b> از <code>1</code> تا <code>{top}</code> ⭐</blockquote>"),
    "g_wheel_used": ("<b>🎰 Lucky wheel</b>\n<blockquote>✅ You already spun today.\nCome back tomorrow for another free spin!</blockquote>",
        "<b>🎰 گردونه‌ی شانس</b>\n<blockquote>✅ امروز چرخاندی.\nفردا برای چرخش رایگان بعدی برگرد!</blockquote>"),
    "g_wheel_win": ("<b>🎰 Lucky wheel</b>\n\n<code>{reel}</code>\n<blockquote>🎉 <b>You won:</b> <code>+{prize}</code> ⭐</blockquote>",
        "<b>🎰 گردونه‌ی شانس</b>\n\n<code>{reel}</code>\n<blockquote>🎉 <b>برنده شدی:</b> <code>+{prize}</code> ⭐</blockquote>"),
    "g_wheel_spin": ("<b>🎰 Lucky wheel</b>\n\n<code>{reel}</code>",
        "<b>🎰 گردونه‌ی شانس</b>\n\n<code>{reel}</code>"),
    "g_lb": ("<b>🏆 Weekly leaderboard</b>\n<i>{board} · resets every Monday (UTC)</i>\n\n{rows}\n\n"
        "<blockquote>🎖 <b>Your rank:</b> {rank}\n⭐ <b>Your score:</b> <code>{score}</code></blockquote>\n<i>💰 Weekly prizes: {prizes} ⭐</i>",
        "<b>🏆 برترین‌های هفته</b>\n<i>{board} · هر دوشنبه (UTC) از نو</i>\n\n{rows}\n\n"
        "<blockquote>🎖 <b>رتبه‌ی تو:</b> {rank}\n⭐ <b>امتیاز تو:</b> <code>{score}</code></blockquote>\n<i>💰 جوایز هفتگی: {prizes} ⭐</i>"),
    "g_lb_empty": ("🌱 No scores yet — be the first this week!", "🌱 هنوز امتیازی ثبت نشده؛ این هفته اولین نفر باش!"),
    "g_rank_none": ("not ranked yet", "هنوز رتبه‌ای نداری"),
    "g_you": ("← you", "← تو"),
    "g_levelup": ("<b>🎖 {icon} Level up!</b>\n<blockquote>You reached <b>{level}</b>.\n💰 <b>Bonus:</b> <code>+{bonus}</code> ⭐\n"
        "🔓 <b>Perks:</b> gift ×{mult} · {cap} tasks/day</blockquote>",
        "<b>🎖 {icon} لول تازه!</b>\n<blockquote>به سطح <b>{level}</b> رسیدی.\n💰 <b>جایزه:</b> <code>+{bonus}</code> ⭐\n"
        "🔓 <b>مزایا:</b> هدیه ×{mult} · {cap} تسک در روز</blockquote>"),
    "g_progress": ("\n<blockquote>{icon} <b>{level}</b> {bar} <code>{prog}</code>\n🎯 Today: <code>{today}</code> / {cap}{golden}</blockquote>",
        "\n<blockquote>{icon} <b>{level}</b> {bar} <code>{prog}</code>\n🎯 امروز: <code>{today}</code> از {cap}{golden}</blockquote>"),
    "g_golden_line": ("\n⚡ Golden hour: rewards ×{m}",
        "\n⚡ ساعت طلایی: پاداش ×{m}"),
    "g_golden_menu": ("\n⚡ <b>Golden hour is live!</b> Task rewards are ×{m} until {end}:00 UTC.",
        "\n⚡ <b>ساعت طلایی شروع شد!</b> پاداش تسک‌ها تا ساعت {end}:00 (UTC) ×{m} است."),
    "g_menu_line": ("<blockquote>{icon} <b>{level}</b> {bar} <code>{prog}</code>\n🔥 Streak: <code>{streak}</code> day(s){gift}</blockquote>{golden}",
        "<blockquote>{icon} <b>{level}</b> {bar} <code>{prog}</code>\n🔥 استریک: <code>{streak}</code> روز{gift}</blockquote>{golden}"),
    "g_menu_gift": ("\n🎁 <b>Your daily gift is ready!</b>", "\n🎁 <b>هدیه‌ی روزانه‌ات آماده است!</b>"),
    "g_acc_extra": ("<blockquote>{icon} <b>{level}</b> {bar} <code>{prog}</code>\n"
        "🔓 <b>Perks:</b> gift ×{mult} · {cap} tasks/day\n"
        "🔥 <b>Streak:</b> <code>{streak}</code> (best {best})\n"
        "🏅 <b>Achievements:</b> <code>{ach}</code> / {total}\n"
        "🏆 <b>Weekly rank:</b> {rank}</blockquote>",
        "<blockquote>{icon} <b>{level}</b> {bar} <code>{prog}</code>\n"
        "🔓 <b>مزایا:</b> هدیه ×{mult} · {cap} تسک در روز\n"
        "🔥 <b>استریک:</b> <code>{streak}</code> (رکورد {best})\n"
        "🏅 <b>دستاوردها:</b> <code>{ach}</code> از {total}\n"
        "🏆 <b>رتبه‌ی هفتگی:</b> {rank}</blockquote>"),
    "g_ach": ("<b>🏅 Achievements</b>\n<i>{n} of {total} unlocked</i>\n\n{rows}",
        "<b>🏅 دستاوردها</b>\n<i>{n} از {total} باز شده</i>\n\n{rows}"),
    "g_ach_new": ("<b>🏅 New achievement!</b>\n<blockquote>{rows}</blockquote>\n💰 <b>Total reward:</b> <code>+{total}</code> ⭐",
        "<b>🏅 دستاورد جدید!</b>\n<blockquote>{rows}</blockquote>\n💰 <b>مجموع پاداش:</b> <code>+{total}</code> ⭐"),
    "g_ladder": ("\n\n<b>👥 Invite milestones</b>\n<blockquote>{rows}</blockquote>",
        "\n\n<b>👥 پله‌های دعوت</b>\n<blockquote>{rows}</blockquote>"),
    "g_ladder_row": ("{mark} <b>{need}</b> active friends — <code>+{reward}</code> ⭐",
        "{mark} <b>{need}</b> دوست فعال — <code>+{reward}</code> ⭐"),
    "g_rm_risk": ("<b>🔥 Your {streak}-day streak is at risk!</b>\nCollect today's gift to keep it alive — <code>+{reward}</code> ⭐ is waiting.",
        "<b>🔥 استریک {streak} روزه‌ات در خطر است!</b>\nهدیه‌ی امروز را بگیر تا نشکند — <code>+{reward}</code> ⭐ منتظرت است."),
    "g_rm_gift": ("<b>🎁 Your daily gift is ready</b>\n<code>+{reward}</code> ⭐ and <code>{open}</code> open tasks are waiting for you.",
        "<b>🎁 هدیه‌ی روزانه‌ات آماده است</b>\n<code>+{reward}</code> ⭐ و <code>{open}</code> تسک باز منتظرت است."),
    "g_rm_off": ("<b>🔕 Reminders turned off</b>\nYou can turn them back on anytime from Account.",
        "<b>🔕 یادآور خاموش شد</b>\nهر وقت خواستی از «حساب کاربری» دوباره روشنش کن."),
    "g_welcome_bonus": ("\n🤝 <b>Invite bonus:</b> <code>+{n}</code> ⭐", "\n🤝 <b>جایزه‌ی دعوت:</b> <code>+{n}</code> ⭐"),
    "rp_notice": ("<b>♻️ Open tasks are back!</b>\n<blockquote>{tasks}</blockquote>\n"
        "Spots are limited — complete them and collect your ⭐ Stars 👇",
        "<b>♻️ تسک‌های باز برگشتند!</b>\n<blockquote>{tasks}</blockquote>\n"
        "ظرفیت محدود است؛ انجامشان بده و استارزهایت را بردار ⭐👇"),
})
