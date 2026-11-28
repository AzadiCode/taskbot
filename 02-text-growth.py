# -*- coding: utf-8 -*-
# 02-text-growth.py — متن هدیه، گردونه، جدول برترین‌ها، لول‌ها، یادآوری
# ویرایش این فایل وقتی: متن بخش‌های رشد
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

S.update({
    # ───────── Buttons ─────────
    "b_gift": ("🎁 Daily gift", "🎁 هدیه‌ی روزانه"),
    "b_gift_ready": ("🎁 Daily gift ✨", "🎁 هدیه‌ی روزانه ✨"),
    "b_top": ("🏆 Leaderboard", "🏆 جدول برترین‌ها"),
    "b_ach": ("🏅 Achievements", "🏅 دستاوردها"),
    "b_wheel": ("🎰 Lucky wheel", "🎰 گردونه‌ی شانس"),
    "b_spin": ("🎰 Spin now", "🎰 چرخاندن"),
    "b_collect": ("🎁 Collect gift", "🎁 دریافت هدیه"),
    "b_rm_on": ("🔔 Reminders: on", "🔔 یادآور: روشن"),
    "b_rm_off": ("🔕 Reminders: off", "🔕 یادآور: خاموش"),
    "b_rm_stop": ("🔕 Stop reminders", "🔕 خاموش کردن یادآور"),
    "b_repeat": ("🔁 Repeat: @{name}", "🔁 تکرار: @{name}"),
    "b_max": ("Max {n}", "حداکثر {n}"),
    "b_earners": ("⭐ Earners", "⭐ درآمدسازها"),
    "b_inviters": ("👥 Inviters", "👥 دعوت‌کننده‌ها"),
    "b_check": ("✅ Check membership", "✅ بررسی عضویت"),
    "b_join_channel": ("📢 Join task channel", "📢 عضویت در کانال تاسک‌ها"),
    "b_open_bot": ("🚀 Open the bot", "🚀 ورود به ربات"),

    # ───────── Daily gift ─────────
    "g_gift_ok": (
        "<b>🎁 Daily gift collected!</b>\n<blockquote><b>Reward:</b> <code>+{reward}</code> ⭐ Stars{bonus}\n"
        "<b>Streak:</b> 🔥 <code>{streak}</code> day(s)</blockquote>\n{cal}\n"
        "<i>Tomorrow: <code>+{next}</code> ⭐ — keep your streak alive!</i>",
        "<b>🎁 هدیه‌ی روزانه دریافت شد!</b>\n<blockquote><b>پاداش:</b> <code>+{reward}</code> ⭐ استارز{bonus}\n"
        "<b>استریک:</b> 🔥 <code>{streak}</code> روز</blockquote>\n{cal}\n"
        "<i>فردا: <code>+{next}</code> ⭐ — استریک خود را حفظ کنید!</i>"),
    "g_milestone": ("\n<b>Streak milestone bonus:</b> <code>+{n}</code> ⭐",
                    "\n<b>جایزه‌ی ویژه‌ی استریک:</b> <code>+{n}</code> ⭐"),
    "g_gift_wait": (
        "<b>🎁 Daily gift</b>\n<blockquote>Today's gift is already collected ✅\n"
        "<b>Streak:</b> 🔥 <code>{streak}</code> day(s)\n<b>Next gift in:</b> {hours}h {mins}m — <code>+{next}</code> ⭐</blockquote>\n{cal}\n"
        "<i>Tip: complete a task today to unlock your free lucky-wheel spin.</i>",
        "<b>🎁 هدیه‌ی روزانه</b>\n<blockquote>هدیه‌ی امروز را قبلاً دریافت کرده‌اید ✅\n"
        "<b>استریک:</b> 🔥 <code>{streak}</code> روز\n<b>هدیه‌ی بعدی:</b> {hours} ساعت و {mins} دقیقه دیگر — <code>+{next}</code> ⭐</blockquote>\n{cal}\n"
        "<i>نکته: با انجام یک تسک در امروز، چرخش رایگان گردونه‌ی شانس باز می‌شود.</i>"),
    "g_gift_join": (
        "<b>🔒 Members-only gift</b>\n\nThe daily gift is for members of the task channel. Join, then tap <b>Check membership</b>.",
        "<b>🔒 هدیه‌ی ویژه‌ی اعضا</b>\n\nهدیه‌ی روزانه مخصوص اعضای کانال تاسک‌هاست. عضو شوید و سپس روی «بررسی عضویت» بزنید."),

    # ───────── Lucky wheel ─────────
    "g_wheel_locked": (
        "<b>🎰 Lucky wheel</b>\n<blockquote>Complete at least <b>1 task</b> today to unlock your free spin.\n"
        "<b>Prizes:</b> <code>1</code> to <code>{top}</code> ⭐ Stars</blockquote>",
        "<b>🎰 گردونه‌ی شانس</b>\n<blockquote>برای باز شدن چرخش رایگان، امروز دست‌کم <b>1 تسک</b> انجام دهید.\n"
        "<b>جوایز:</b> از <code>1</code> تا <code>{top}</code> ⭐ استارز</blockquote>"),
    "g_wheel_ready": (
        "<b>🎰 Lucky wheel</b>\n<blockquote>Your free spin for today is ready!\n<b>Prizes:</b> <code>1</code> to <code>{top}</code> ⭐ Stars</blockquote>",
        "<b>🎰 گردونه‌ی شانس</b>\n<blockquote>چرخش رایگان امروز شما آماده است!\n<b>جوایز:</b> از <code>1</code> تا <code>{top}</code> ⭐ استارز</blockquote>"),
    "g_wheel_used": (
        "<b>🎰 Lucky wheel</b>\n<blockquote>You already spun today ✅\nCome back tomorrow for another free spin.</blockquote>",
        "<b>🎰 گردونه‌ی شانس</b>\n<blockquote>امروز چرخانده‌اید ✅\nفردا برای چرخش رایگان بعدی برگردید.</blockquote>"),
    "g_wheel_win": (
        "<b>🎰 Lucky wheel</b>\n\n<code>{reel}</code>\n<blockquote><b>You won:</b> <code>+{prize}</code> ⭐ Stars</blockquote>",
        "<b>🎰 گردونه‌ی شانس</b>\n\n<code>{reel}</code>\n<blockquote><b>برنده شدید:</b> <code>+{prize}</code> ⭐ استارز</blockquote>"),
    "g_wheel_spin": ("<b>🎰 Lucky wheel</b>\n\n<code>{reel}</code>", "<b>🎰 گردونه‌ی شانس</b>\n\n<code>{reel}</code>"),

    # ───────── Leaderboard ─────────
    "g_lb": (
        "<b>🏆 Weekly leaderboard</b>\n<i>{board} · resets every Monday (UTC)</i>\n\n{rows}\n\n"
        "<blockquote><b>Your rank:</b> {rank}\n<b>Your score:</b> <code>{score}</code></blockquote>\n<i>Weekly prizes: {prizes} ⭐</i>",
        "<b>🏆 جدول برترین‌های هفته</b>\n<i>{board} · هر دوشنبه (UTC) بازنشانی می‌شود</i>\n\n{rows}\n\n"
        "<blockquote><b>رتبه‌ی شما:</b> {rank}\n<b>امتیاز شما:</b> <code>{score}</code></blockquote>\n<i>جوایز هفتگی: {prizes} ⭐</i>"),
    "g_lb_empty": ("No scores yet — be the first this week!", "هنوز امتیازی ثبت نشده؛ این هفته اولین نفر باشید!"),
    "g_rank_none": ("not ranked yet", "هنوز رتبه‌ای ندارید"),
    "g_you": ("← you", "← شما"),

    # ───────── Levels / progress ─────────
    "g_levelup": (
        "<b>{icon} Level up!</b>\n<blockquote>You reached <b>{level}</b>.\n<b>Bonus:</b> <code>+{bonus}</code> ⭐ Stars\n"
        "<b>Perks:</b> gift x{mult} · {cap} tasks per day</blockquote>",
        "<b>{icon} ارتقای سطح!</b>\n<blockquote>به سطح <b>{level}</b> رسیدید.\n<b>جایزه:</b> <code>+{bonus}</code> ⭐ استارز\n"
        "<b>مزایا:</b> هدیه‌ی روزانه x{mult} · {cap} تسک در روز</blockquote>"),
    "g_progress": (
        "\n<blockquote>{icon} <b>{level}</b> {bar} <code>{prog}</code>\n🎯 Today: <code>{today}</code> / {cap}{golden}</blockquote>",
        "\n<blockquote>{icon} <b>{level}</b> {bar} <code>{prog}</code>\n🎯 امروز: <code>{today}</code> از {cap}{golden}</blockquote>"),
    "g_golden_line": ("\n⚡ Golden hour: rewards x{m}", "\n⚡ ساعت طلایی: پاداش x{m}"),
    "g_golden_menu": ("\n⚡ <b>Golden hour is live!</b> Task rewards are x{m} until {end}:00 UTC.",
                      "\n⚡ <b>ساعت طلایی فعال است!</b> پاداش تسک‌ها تا ساعت {end}:00 (UTC) {m} برابر است."),
    "g_menu_line": (
        "<blockquote>{icon} <b>{level}</b> {bar} <code>{prog}</code>\n🔥 Streak: <code>{streak}</code> day(s){gift}</blockquote>{golden}",
        "<blockquote>{icon} <b>{level}</b> {bar} <code>{prog}</code>\n🔥 استریک: <code>{streak}</code> روز{gift}</blockquote>{golden}"),
    "g_menu_gift": ("\n🎁 <b>Your daily gift is ready!</b>", "\n🎁 <b>هدیه‌ی روزانه‌ی شما آماده است!</b>"),
    "g_acc_extra": (
        "<blockquote>{icon} <b>{level}</b> {bar} <code>{prog}</code>\n<b>Perks:</b> gift x{mult} · {cap} tasks/day\n"
        "🔥 <b>Streak:</b> <code>{streak}</code> (best {best})\n🏅 <b>Achievements:</b> <code>{ach}</code> / {total}\n"
        "🏆 <b>Weekly rank:</b> {rank}</blockquote>",
        "<blockquote>{icon} <b>{level}</b> {bar} <code>{prog}</code>\n<b>مزایا:</b> هدیه x{mult} · {cap} تسک در روز\n"
        "🔥 <b>استریک:</b> <code>{streak}</code> (رکورد {best})\n🏅 <b>دستاوردها:</b> <code>{ach}</code> از {total}\n"
        "🏆 <b>رتبه‌ی هفتگی:</b> {rank}</blockquote>"),

    # ───────── Achievements ─────────
    "g_ach": ("<b>🏅 Achievements</b>\n<i>{n} of {total} unlocked</i>\n\n{rows}",
              "<b>🏅 دستاوردها</b>\n<i>{n} از {total} باز شده</i>\n\n{rows}"),
    "g_ach_new": ("<b>🏅 New achievement!</b>\n<blockquote>{rows}</blockquote>\n<b>Total reward:</b> <code>+{total}</code> ⭐ Stars",
                  "<b>🏅 دستاورد جدید!</b>\n<blockquote>{rows}</blockquote>\n<b>مجموع پاداش:</b> <code>+{total}</code> ⭐ استارز"),
    "g_ladder": ("\n\n<b>Invite milestones</b>\n<blockquote>{rows}</blockquote>",
                 "\n\n<b>پله‌های دعوت</b>\n<blockquote>{rows}</blockquote>"),
    "g_ladder_row": ("{mark} <b>{need}</b> active friends — <code>+{reward}</code> ⭐",
                     "{mark} <b>{need}</b> دوست فعال — <code>+{reward}</code> ⭐"),

    # ───────── Reminders / onboarding ─────────
    "g_rm_risk": (
        "<b>🔥 Your {streak}-day streak is at risk!</b>\nCollect today's gift to keep it alive — <code>+{reward}</code> ⭐ is waiting.",
        "<b>🔥 استریک {streak} روزه‌ی شما در خطر است!</b>\nبرای حفظ آن هدیه‌ی امروز را بگیرید — <code>+{reward}</code> ⭐ منتظر شماست."),
    "g_rm_gift": (
        "<b>🎁 Your daily gift is ready</b>\n<code>+{reward}</code> ⭐ Stars and <code>{open}</code> open tasks are waiting for you.",
        "<b>🎁 هدیه‌ی روزانه‌ی شما آماده است</b>\n<code>+{reward}</code> ⭐ استارز و <code>{open}</code> تسک باز منتظر شماست."),
    "g_rm_off": ("<b>🔕 Reminders turned off</b>\nYou can turn them back on from Account.",
                 "<b>🔕 یادآور خاموش شد</b>\nهر زمان خواستید از بخش «حساب کاربری» دوباره روشنش کنید."),
    "g_welcome_bonus": ("\n🤝 <b>Invite bonus:</b> <code>+{n}</code> ⭐", "\n🤝 <b>جایزه‌ی دعوت:</b> <code>+{n}</code> ⭐"),
})
