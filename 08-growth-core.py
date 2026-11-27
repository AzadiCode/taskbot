# -*- coding: utf-8 -*-
"""پیکربندی موتور رشد از env، سطوح LEVELS/ACH/WHEEL، سقف روزانه، کمک‌تابع‌های هفته و جدول هفتگی.
مقادیر اقتصادی (WHEEL، WEEKLY_PRIZES، …) با env کنترل می‌شوند؛ فرمول‌ها تغییر نکنند.
Growth engine config from env, LEVELS/ACH/WHEEL tables, daily cap, week helpers and weekly board primitives."""

import os
import re
import time
from bot_core_config import DAILY_TASKS
from bot_core_db import db
from bot_text_i18n import short


# ═════════════════════════════ Growth engine (v52) ═════════════════════════════
# Daily gift + streak · lucky wheel · levels · achievements/referral ladder · weekly leaderboard with prizes
# smart reminders · golden hour · onboarding · admin broadcast queue · auto channel posts · growth analytics
def _env_ints(name, default):
    vals = [int(x) for x in re.findall(r"\d+", os.environ.get(name, default))]
    return vals or [int(x) for x in re.findall(r"\d+", default)]


def _env_window(name, default):
    m = re.fullmatch(r"\s*(\d{1,2})\s*-\s*(\d{1,2})\s*", os.environ.get(name, default) or "")
    return (int(m[1]) % 24, int(m[2]) % 24) if m else None


DAILY_REWARDS = _env_ints("DAILY_REWARDS", "1,1,2,2,3,3,5")            # reward per streak day (cycles every len())
WEEKLY_PRIZES = _env_ints("WEEKLY_PRIZES", "30,20,10")                  # Stars for ranks 1..n on each weekly board
REF_WELCOME_BONUS = int(os.environ.get("REF_WELCOME_BONUS", "5"))       # extra Stars for a friend who joins by invite
REF_HOURLY_MAX = int(os.environ.get("REF_HOURLY_MAX", "12"))            # more invites than this per hour = suspicious
GOLDEN_WINDOW = _env_window("GOLDEN_HOUR", "")                          # e.g. "17-19" (UTC); empty = disabled
GOLDEN_MULT = max(1, int(os.environ.get("GOLDEN_MULT", "2")))
REMIND_ON = os.environ.get("REMINDERS", "1") != "0"
REMIND_WINDOW = _env_window("REMIND_HOURS", "5-18") or (5, 18)          # UTC hours in which reminders may be sent
REPORT_HOUR = int(os.environ.get("DAILY_REPORT_HOUR", "17"))            # UTC hour of the daily channel report
STREAK_MILESTONES = {7: 3, 14: 6, 30: 15, 60: 30, 100: 60}

# need (verified tasks), icon, English, فارسی, one-time level-up bonus, gift multiplier, extra daily task cap
LEVELS = [
    (0,   "🥉", "Bronze",  "برنزی",     0,   1.0, 0),
    (25,  "🥈", "Silver",  "نقره‌ای",   5,   1.2, 10),
    (100, "🥇", "Gold",    "طلایی",     15,  1.4, 20),
    (300, "💎", "Diamond", "الماس",     40,  1.7, 40),
    (800, "👑", "Legend",  "افسانه‌ای", 100, 2.0, 80),
]
# key, icon, English, فارسی, reward, user field, needed value
ACH = [
    ("t1",   "🚀", "First task",          "اولین تسک",           2,   "done_tasks", 1),
    ("t10",  "⭐", "10 tasks",            "10 تسک",              3,   "done_tasks", 10),
    ("t50",  "🌟", "50 tasks",            "50 تسک",              5,   "done_tasks", 50),
    ("t250", "💫", "250 tasks",           "250 تسک",             15,  "done_tasks", 250),
    ("t1000", "🏆", "1000 tasks",         "1000 تسک",            50,  "done_tasks", 1000),
    ("r1",   "🤝", "1 active friend",     "1 دوست فعال",         3,   "ref_active_count", 1),
    ("r5",   "👥", "5 active friends",    "5 دوست فعال",         10,  "ref_active_count", 5),
    ("r25",  "🚀", "25 active friends",   "25 دوست فعال",        40,  "ref_active_count", 25),
    ("r100", "👑", "100 active friends",  "100 دوست فعال",       150, "ref_active_count", 100),
    ("s3",   "🔥", "3-day streak",        "استریک 3 روزه",       2,   "streak_best", 3),
    ("s7",   "🔥", "7-day streak",        "استریک 7 روزه",       5,   "streak_best", 7),
    ("s30",  "🌋", "30-day streak",       "استریک 30 روزه",      25,  "streak_best", 30),
    ("c1",   "📣", "First order",      "اولین سفارش",         3,   "campaigns_made", 1),
    ("c10",  "📢", "10 orders",        "10 سفارش",            10,  "campaigns_made", 10),
]
WHEEL = [(1, 40), (2, 30), (3, 15), (4, 8), (6, 4), (10, 2), (20, 1)]      # (Stars, weight) — average ≈ 2.4


db.weekly.create_index([("wk", 1), ("score", -1)])
db.weekly.create_index([("wk", 1), ("refs", -1)])
db.users.create_index("last_seen")
db.users.create_index("joined")
db.users.create_index([("earned", -1)])
db.broadcasts.create_index("status")



def in_window(win):
    if not win:
        return False
    h, (a, b) = time.gmtime().tm_hour, win
    return (a <= h < b) if a < b else (h >= a or h < b)


def golden_active():
    return GOLDEN_MULT > 1 and in_window(GOLDEN_WINDOW)


def level_index(done):
    idx = 0
    for i, lv in enumerate(LEVELS):
        if int(done or 0) >= lv[0]:
            idx = i
    return idx



def daily_cap(uid):
    u = db.users.find_one({"_id": uid}, {"done_tasks": 1}) or {}
    return DAILY_TASKS + LEVELS[level_index(u.get("done_tasks", 0))][6]


def utc_date(offset_days=0):
    return time.strftime("%Y-%m-%d", time.gmtime(time.time() + offset_days * 86400))


def week_id(ts=None):
    return time.strftime("%G-W%V", time.gmtime(ts if ts is not None else time.time()))


# ───────────────────────── weekly leaderboard ─────────────────────────
def wk_add(uid, score=0, refs=0):
    inc = {k: int(v) for k, v in (("score", score), ("refs", refs)) if v}
    if not inc:
        return
    u = db.users.find_one({"_id": uid}, {"name": 1}) or {}
    wk = week_id()
    db.weekly.update_one({"_id": f"{wk}:{uid}"}, {"$inc": inc, "$set": {"wk": wk, "uid": uid, "name": short(u.get("name"), 20)}},
                         upsert=True)


def board_rows(wk, field, limit=10):
    return list(db.weekly.find({"wk": wk, field: {"$gt": 0}}).sort([(field, -1), ("uid", 1)]).limit(limit))


def board_rank(wk, field, uid):
    mine = db.weekly.find_one({"_id": f"{wk}:{uid}"}) or {}
    score = int(mine.get(field, 0) or 0)
    if score <= 0:
        return None, 0
    return db.weekly.count_documents({"wk": wk, field: {"$gt": score}}) + 1, score