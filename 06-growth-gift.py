# -*- coding: utf-8 -*-
# 06-growth-gift.py — هدیه‌ی روزانه و استریک
# ویرایش این فایل وقتی: منطق و صفحه‌ی هدیه
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

# ───────────────────────── daily gift & streak ─────────────────────────
def gift_reward(streak, u):
    base = DAILY_REWARDS[(max(int(streak), 1) - 1) % len(DAILY_REWARDS)]
    mult = LEVELS[level_index((u or {}).get("done_tasks", 0))][5]
    return max(base, int(round(base * mult))), STREAK_MILESTONES.get(int(streak), 0)


def gift_calendar(streak):
    n = len(DAILY_REWARDS)
    pos = ((int(streak) - 1) % n) + 1 if int(streak) > 0 else 0
    return "".join("✅" if i <= pos else ("🎁" if i == n else "⬜") for i in range(1, n + 1))


def gift_kb(lang):
    return [[B(tb(lang, "b_wheel"), "wheel"), B(tb(lang, "b_top"), "top")], [B(tb(lang, "b_menu"), "home")]]


def gift_wait_screen(u, lang):
    streak = int(u.get("streak", 0))
    secs = 86400 - int(time.time() % 86400)
    nxt, _ = gift_reward(streak + 1, u)
    return (t(lang, "g_gift_wait", streak=streak, hours=secs // 3600, mins=(secs % 3600) // 60, next=nxt,
              cal=gift_calendar(streak)), gift_kb(lang), None)


def gift_claim(uid, lang):
    """Collect today's gift. Returns (text, keyboard, toast)."""
    u = db.users.find_one({"_id": uid}) or {}
    today = day()
    if u.get("daily_last") == today:
        return gift_wait_screen(u, lang)
    if required_channel_member(uid) is False:               # members-only: the gift keeps the showcase channel growing
        kb = []
        if tasks_channel_url():
            kb.append([U(tb(lang, "b_join_channel"), tasks_channel_url(), "primary")])
        kb += [[B(tb(lang, "b_check"), "gift", "success")], [B(tb(lang, "b_menu"), "home")]]
        return t(lang, "g_gift_join"), kb, None
    old = db.users.find_one_and_update({"_id": uid, "daily_last": {"$ne": today}}, {"$set": {"daily_last": today}})
    if not old:                                               # lost a race with a double tap
        return gift_wait_screen(db.users.find_one({"_id": uid}) or u, lang)
    streak = int(old.get("streak", 0)) + 1 if old.get("daily_last") == utc_date(-1) else 1
    amount, milestone = gift_reward(streak, old)
    db.users.update_one({"_id": uid}, {"$set": {"streak": streak, "streak_best": max(int(old.get("streak_best", 0)), streak)}})
    add_points(uid, amount + milestone, "daily", f"s{streak}")
    try:
        check_achievements(uid)
    except Exception:
        log.exception("check_achievements")
    nxt, _ = gift_reward(streak + 1, old)
    bonus = t(lang, "g_milestone", n=milestone) if milestone else H("")
    return (t(lang, "g_gift_ok", reward=amount, bonus=bonus, streak=streak, cal=gift_calendar(streak), next=nxt),
            gift_kb(lang), "🎁 +%d" % (amount + milestone))
