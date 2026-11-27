# -*- coding: utf-8 -*-
"""قلاب‌های رشد روی جریان اصلی: gamify_on_paid (امتیاز/لول/جدول)، اضافه‌های منو و حساب (growth_*_extra).
پس از هر پرداخت صدا زده می‌شود؛ حذفش یعنی خاموش‌شدن رشد.
Growth hooks on the core flow: gamify_on_paid after each payout, menu/account growth lines."""

from bot_core_db import day, db
from bot_core_tg import B, send
from bot_text_i18n import H, lang_of, t, tb
from bot_users_accounts import add_points
from bot_growth_core import ACH, GOLDEN_MULT, GOLDEN_WINDOW, LEVELS, board_rank, golden_active, level_index, utc_date, week_id, wk_add
from bot_growth_levels import check_achievements, level_view


def gamify_on_paid(comp):
    """Everything that happens when a task reward is finally paid: golden-hour bonus, counters, weekly score, level-up, badges."""
    uid, reward = comp["uid"], int(comp["reward"])
    extra = 0
    if golden_active():
        extra = reward * (GOLDEN_MULT - 1)
        if extra > 0:
            add_points(uid, extra, "golden", comp.get("cid"))
    cur = db.users.find_one({"_id": uid}, {"done_tasks": 1}) or {}
    if "done_tasks" not in cur:                                # lazy back-fill for users created before v52
        n = db.completions.count_documents({"uid": uid, "status": "paid"})
        db.users.update_one({"_id": uid, "done_tasks": {"$exists": False}}, {"$set": {"done_tasks": n}})
    else:
        db.users.update_one({"_id": uid}, {"$inc": {"done_tasks": 1}})
    u = db.users.find_one({"_id": uid}) or {}
    wk_add(uid, reward + extra)
    idx, old = level_index(u.get("done_tasks", 0)), int(u.get("level", 0) or 0)
    if idx > old and db.users.update_one({"_id": uid, "$or": [{"level": {"$lt": idx}}, {"level": {"$exists": False}}]},
                                         {"$set": {"level": idx}}).modified_count:
        bonus = sum(LEVELS[i][4] for i in range(old + 1, idx + 1))
        if bonus:
            add_points(uid, bonus, "level_up", idx)
        lang = lang_of(u)
        lv = level_view(u, lang)
        send(uid, t(lang, "g_levelup", icon=lv["icon"], level=lv["level"], bonus=bonus, mult=lv["mult"], cap=lv["cap"]),
             [[B(tb(lang, "b_earn"), "earn", "primary")]])
    check_achievements(uid)
    return {"golden": extra}



def growth_menu_extra(u, lang):
    lv = level_view(u, lang)
    gift = t(lang, "g_menu_gift") if (u or {}).get("daily_last") != day() else H("")
    gold = t(lang, "g_golden_menu", m=GOLDEN_MULT, end=GOLDEN_WINDOW[1]) if golden_active() else H("")
    streak = int(u.get("streak", 0)) if u.get("daily_last") in (day(), utc_date(-1)) else 0
    return str(t(lang, "g_menu_line", icon=lv["icon"], level=lv["level"], bar=lv["bar"], prog=lv["prog"],
                 streak=streak, gift=gift, golden=gold))


def growth_acc_extra(u, lang):
    lv = level_view(u, lang)
    rank, _ = board_rank(week_id(), "score", u["_id"])
    return str(t(lang, "g_acc_extra", icon=lv["icon"], level=lv["level"], bar=lv["bar"], prog=lv["prog"], mult=lv["mult"], cap=lv["cap"],
                 streak=int(u.get("streak", 0)) if u.get("daily_last") in (day(), utc_date(-1)) else 0,
                 best=int(u.get("streak_best", 0)), ach=len(set(u.get("ach", [])) & {a[0] for a in ACH}), total=len(ACH),
                 rank=f"#{rank}" if rank else tb(lang, "g_rank_none")))