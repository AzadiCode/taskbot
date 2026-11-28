# -*- coding: utf-8 -*-
# 02-text-growth.py — متن هدیه، گردونه، جدول برترین‌ها، لول‌ها، یادآوری
# ویرایش این فایل وقتی: متن بخش‌های رشد
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

S.update({
    # ───────── Buttons ─────────
    "b_gift": ("✦ Daily gift", "✦ هدیه‌ی روزانه"),
    "b_gift_ready": ("✦ Daily gift · Ready", "✦ هدیه‌ی روزانه · آماده"),
    "b_top": ("◆ Leaderboard", "◆ جدول برترین‌ها"),
    "b_ach": ("❖ Achievements", "❖ دستاوردها"),
    "b_wheel": ("✧ Lucky wheel", "✧ گردونه‌ی شانس"),
    "b_spin": ("✧ Spin now", "✧ بچرخون"),
    "b_collect": ("✦ Collect gift", "✦ دریافت هدیه"),
    "b_rm_on": ("◇ Reminders: on", "◇ یادآوری: روشن"),
    "b_rm_off": ("◇ Reminders: off", "◇ یادآوری: خاموش"),
    "b_rm_stop": ("◇ Stop reminders", "◇ خاموش کردن یادآوری"),
    "b_repeat": ("↻ Repeat: @{name}", "↻ تکرار: @{name}"),
    "b_max": ("Max {n}", "حداکثر {n}"),
    "b_earners": ("★ Earners", "★ پردرآمدها"),
    "b_inviters": ("✧ Inviters", "✧ دعوت‌کننده‌ها"),
    "b_check": ("✓ Check membership", "✓ بررسی عضویت"),
    "b_join_channel": ("✚ Join task channel", "✚ عضویت در کانال تسک‌ها"),
    "b_open_bot": ("✦ Open the bot", "✦ ورود به ربات"),

    # ───────── Daily gift ─────────
    "g_gift_ok": (
        "<b>✦ Daily gift collected</b>\n<blockquote>Reward: <code>+{reward}</code> Stars{bonus}\n"
        "Streak: <code>{streak}</code> day(s)</blockquote>\n{cal}\n"
        "<i>Tomorrow: <code>+{next}</code> Stars. Come back to keep your streak.</i>",
        "<b>✦ هدیه‌ی روزانه دریافت شد</b>\n<blockquote>پاداش: <code>+{reward}</code> استارز{bonus}\n"
        "روزهای پشت‌سرهم: <code>{streak}</code></blockquote>\n{cal}\n"
        "<i>فردا: <code>+{next}</code> استارز. برای حفظ روزهات، فردا هم سر بزن.</i>"),
    "g_milestone": ("\nStreak bonus: <code>+{n}</code>",
                    "\nجایزه‌ی ویژه‌ی روزهای پشت‌سرهم: <code>+{n}</code>"),
    "g_gift_wait": (
        "<b>✦ Daily gift</b>\n<blockquote>You already collected today's gift.\n"
        "Streak: <code>{streak}</code> day(s)\nNext gift in: {hours}h {mins}m (<code>+{next}</code> Stars)</blockquote>\n{cal}\n"
        "<i>Tip: finish a task today to unlock your free wheel spin.</i>",
        "<b>✦ هدیه‌ی روزانه</b>\n<blockquote>هدیه‌ی امروز رو قبلاً گرفتی.\n"
        "روزهای پشت‌سرهم: <code>{streak}</code>\nهدیه‌ی بعدی: {hours} ساعت و {mins} دقیقه دیگه (<code>+{next}</code> استارز)</blockquote>\n{cal}\n"
        "<i>نکته: با انجام یک تسک توی امروز، یک بار چرخش رایگان گردونه برات باز می‌شه.</i>"),
    "g_gift_join": (
        "<b>✦ Gift for channel members</b>\n\nThe daily gift is only for members of the task channel. Join, then tap <b>Check membership</b>.",
        "<b>✦ هدیه‌ی ویژه‌ی اعضای کانال</b>\n\nهدیه‌ی روزانه فقط برای اعضای کانال تسک‌هاست. عضو شو و بعد روی «بررسی عضویت» بزن."),

    # ───────── Lucky wheel ─────────
    "g_wheel_locked": (
        "<b>✧ Lucky wheel</b>\n<blockquote>Finish at least <b>1 task</b> today to unlock your free spin.\n"
        "Prizes: <code>1</code> to <code>{top}</code> Stars</blockquote>",
        "<b>✧ گردونه‌ی شانس</b>\n<blockquote>برای باز شدن چرخش رایگان، امروز حداقل <b>۱ تسک</b> انجام بده.\n"
        "جایزه‌ها: از <code>1</code> تا <code>{top}</code> استارز</blockquote>"),
    "g_wheel_ready": (
        "<b>✧ Lucky wheel</b>\n<blockquote>Your free spin for today is ready.\nPrizes: <code>1</code> to <code>{top}</code> Stars</blockquote>",
        "<b>✧ گردونه‌ی شانس</b>\n<blockquote>چرخش رایگان امروزت آماده‌ست.\nجایزه‌ها: از <code>1</code> تا <code>{top}</code> استارز</blockquote>"),
    "g_wheel_used": (
        "<b>✧ Lucky wheel</b>\n<blockquote>You already spun today.\nCome back tomorrow for another free spin.</blockquote>",
        "<b>✧ گردونه‌ی شانس</b>\n<blockquote>امروز چرخوندی.\nفردا برای چرخش رایگان بعدی برگرد.</blockquote>"),
    "g_wheel_win": (
        "<b>✧ Lucky wheel</b>\n\n<code>{reel}</code>\n<blockquote>You won: <code>+{prize}</code> Stars</blockquote>",
        "<b>✧ گردونه‌ی شانس</b>\n\n<code>{reel}</code>\n<blockquote>برنده شدی: <code>+{prize}</code> استارز</blockquote>"),
    "g_wheel_spin": ("<b>✧ Lucky wheel</b>\n\n<code>{reel}</code>", "<b>✧ گردونه‌ی شانس</b>\n\n<code>{reel}</code>"),

    # ───────── Leaderboard ─────────
    "g_lb": (
        "<b>◆ Weekly leaderboard</b>\n<i>{board} · resets every Monday (UTC)</i>\n\n{rows}\n\n"
        "<blockquote>Your rank: {rank}\nYour score: <code>{score}</code></blockquote>\n<i>Weekly prizes: {prizes} Stars</i>",
        "<b>◆ جدول برترین‌های هفته</b>\n<i>{board} · هر دوشنبه (UTC) از نو شروع می‌شه</i>\n\n{rows}\n\n"
        "<blockquote>رتبه‌ی تو: {rank}\nامتیاز تو: <code>{score}</code></blockquote>\n<i>جایزه‌های هفتگی: {prizes} استارز</i>"),
    "g_lb_empty": ("No scores yet. Be the first this week!", "هنوز امتیازی ثبت نشده؛ این هفته اولین نفر باش!"),
    "g_rank_none": ("not ranked yet", "هنوز رتبه‌ای نداری"),
    "g_you": ("← you", "← تو"),

    # ───────── Levels / progress ─────────
    "g_levelup": (
        "<b>✦ Level up</b>\n<blockquote>You reached <b>{level}</b>.\nBonus: <code>+{bonus}</code> Stars\n"
        "Perks: gift x{mult} · {cap} tasks per day</blockquote>",
        "<b>✦ لولت بالا رفت</b>\n<blockquote>به لول <b>{level}</b> رسیدی.\nجایزه: <code>+{bonus}</code> استارز\n"
        "مزیت‌ها: هدیه‌ی روزانه {mult} برابر · {cap} تسک در روز</blockquote>"),
    "g_progress": (
        "\n<blockquote>Your level: <b>{level}</b>\n{bar} <code>{prog}</code>\nToday: <code>{today}</code> of {cap}{golden}</blockquote>",
        "\n<blockquote>لول شما: <b>{level}</b>\n{bar} <code>{prog}</code>\nامروز: <code>{today}</code> از {cap}{golden}</blockquote>"),
    "g_golden_line": ("\nGolden hour: rewards x{m}", "\nساعت طلایی: پاداش {m} برابر"),
    "g_golden_menu": ("\n<b>✦ Golden hour is on.</b> Task rewards are x{m} until {end}:00 UTC.",
                      "\n<b>✦ ساعت طلاییه!</b> تا ساعت {end}:00 (UTC) پاداش تسک‌ها {m} برابره."),
    "g_menu_line": (
        "<blockquote>Your level: <b>{level}</b>\n{bar} <code>{prog}</code></blockquote>{golden}",
        "<blockquote>لول شما: <b>{level}</b>\n{bar} <code>{prog}</code></blockquote>{golden}"),
    "g_menu_gift": ("\n<b>Your daily gift is ready.</b>", "\n<b>هدیه‌ی روزانه‌ات آماده‌ست.</b>"),
    "g_acc_gift": (
        "<blockquote><b>✦ Your daily gift is ready.</b> Tap the gift button below.</blockquote>\n",
        "<blockquote><b>✦ هدیه‌ی روزانه‌ات آماده‌ست.</b> دکمه‌ی هدیه رو بزن.</blockquote>\n"),
    "g_acc_extra": (
        "<blockquote>Your level: <b>{level}</b>\n{bar} <code>{prog}</code>\nPerks: gift x{mult} · {cap} tasks per day</blockquote>\n"
        "<blockquote>Streak: <code>{streak}</code> day(s) (best {best})\nAchievements: <code>{ach}</code> of {total}\n"
        "Weekly rank: {rank}</blockquote>",
        "<blockquote>لول شما: <b>{level}</b>\n{bar} <code>{prog}</code>\nمزیت‌ها: هدیه {mult} برابر · {cap} تسک در روز</blockquote>\n"
        "<blockquote>روزهای پشت‌سرهم: <code>{streak}</code> (رکورد {best})\nدستاوردها: <code>{ach}</code> از {total}\n"
        "رتبه‌ی هفتگی: {rank}</blockquote>"),

    # ───────── Achievements ─────────
    "g_ach": ("<b>❖ Achievements</b>\n<i>{n} of {total} unlocked</i>\n\n{rows}",
              "<b>❖ دستاوردها</b>\n<i>{n} از {total} باز شده</i>\n\n{rows}"),
    "g_ach_new": ("<b>❖ New achievement</b>\n<blockquote>{rows}</blockquote>\nTotal reward: <code>+{total}</code> Stars",
                  "<b>❖ دستاورد جدید</b>\n<blockquote>{rows}</blockquote>\nمجموع پاداش: <code>+{total}</code> استارز"),
    "g_ladder": ("\n\n<b>Invite milestones</b>\n<blockquote>{rows}</blockquote>",
                 "\n\n<b>پله‌های دعوت</b>\n<blockquote>{rows}</blockquote>"),
    "g_ladder_row": ("{mark} <b>{need}</b> active friends: <code>+{reward}</code> Stars",
                     "{mark} <b>{need}</b> دوست فعال: <code>+{reward}</code> استارز"),

    # ───────── Reminders / onboarding ─────────
    "g_rm_risk": (
        "<b>✦ Your {streak}-day streak is at risk</b>\nCollect today's gift to keep it. <code>+{reward}</code> Stars are waiting.",
        "<b>✦ روزهای پشت‌سرهمت ({streak} روز) داره می‌سوزه</b>\nهدیه‌ی امروز رو بگیر تا حفظ بشه. <code>+{reward}</code> استارز منتظرته."),
    "g_rm_gift": (
        "<b>✦ Your daily gift is ready</b>\n<code>+{reward}</code> Stars and <code>{open}</code> open tasks are waiting for you.",
        "<b>✦ هدیه‌ی روزانه‌ات آماده‌ست</b>\n<code>+{reward}</code> استارز و <code>{open}</code> تسک باز منتظرته."),
    "g_rm_off": ("<b>✦ Reminders turned off</b>\nYou can turn them back on from Account.",
                 "<b>✦ یادآوری خاموش شد</b>\nهر وقت خواستی از «حساب کاربری» دوباره روشنش کن."),
    "g_welcome_bonus": ("\nInvite bonus: <code>+{n}</code> Stars", "\nجایزه‌ی دعوت: <code>+{n}</code> استارز"),
})
