# -*- coding: utf-8 -*-
"""هدیه‌ی روزانه (استریک+تقویم) و گردونه‌ی شانس (اسپین روزانه پس از یک تسک).
منطق استریک/قفل اسپین تغییر نکند؛ فقط متن‌ها در 02-text-str-growth.
Daily gift (streak + calendar) and the daily lucky wheel (unlocked by one task)."""

import random
import time
from bot_core_app import log
from bot_core_db import counter_get, counter_take, day, db
from bot_core_tg import B, U, ans, tasks_channel_url, view
from bot_text_i18n import H, t, tb
from bot_ui_keyboards import gift_kb
from bot_users_accounts import add_points
from bot_tasks_claims import required_channel_member
from bot_growth_core import DAILY_REWARDS, LEVELS, STREAK_MILESTONES, WHEEL, level_index, utc_date
from bot_growth_levels import check_achievements

# ───────────────────────── daily gift & streak ─────────────────────────
def gift_reward(streak, u):
    base = DAILY_REWARDS[(max(int(streak), 1) - 1) % len(DAILY_REWARDS)]
    mult = LEVELS[level_index((u or {}).get("done_tasks", 0))][5]
    return max(base, int(round(base * mult))), STREAK_MILESTONES.get(int(streak), 0)


def gift_calendar(streak):
    n = len(DAILY_REWARDS)
    pos = ((int(streak) - 1) % n) + 1 if int(streak) > 0 else 0
    return "".join("✅" if i <= pos else ("🎁" if i == n else "⬜") for i in range(1, n + 1))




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



# ───────────────────────── lucky wheel ─────────────────────────
def wheel_state(uid):
    if counter_get(f"wheel:{uid}:{day()}") >= 1:
        return "used"
    return "ready" if counter_get(f"d:{uid}:{day()}") >= 1 else "locked"


def wheel_screen(uid, lang):
    st = wheel_state(uid)
    top = max(p for p, _ in WHEEL)
    kb = []
    if st == "ready":
        kb.append([B(tb(lang, "b_spin"), "spin", "success")])
    elif st == "locked":
        kb.append([B(tb(lang, "b_earn"), "earn", "primary")])
    kb.append([B(tb(lang, "b_gift"), "gift"), B(tb(lang, "b_menu"), "home")])
    return t(lang, "g_wheel_" + st, top=top), kb


def wheel_spin(cq, uid, lang, chat, mid):
    if wheel_state(uid) != "ready" or not counter_take(f"wheel:{uid}:{day()}", 1):
        ans(cq)
        text, kb = wheel_screen(uid, lang)
        return view(chat, mid, text, kb)
    ans(cq)
    prize = random.choices([p for p, _ in WHEEL], weights=[w for _, w in WHEEL])[0]
    for reel in ("🎲 ▫️ ▫️ ▫️", "🎲 🍀 ▫️ ▫️", "🎲 🍀 💫 ▫️"):
        view(chat, mid, t(lang, "g_wheel_spin", reel=reel), [])
        time.sleep(0.5)
    add_points(uid, prize, "wheel", day())
    kb = [[B(tb(lang, "b_earn"), "earn", "primary"), B(tb(lang, "b_gift"), "gift")], [B(tb(lang, "b_menu"), "home")]]
    return view(chat, mid, t(lang, "g_wheel_win", reel="🎲 🍀 💫 ⭐", prize=prize), kb)