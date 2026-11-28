# -*- coding: utf-8 -*-
# 06-growth-helpers.py — قفل‌ها، پنجره‌ی زمانی، ساعت طلایی، لول، سقف روزانه
# ویرایش این فایل وقتی: کمک‌های مشترک بخش رشد
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

# ───────────────────────── locks & helpers ─────────────────────────
def take_lock(name, ttl):
    """Cross-worker lock: only one gunicorn worker runs a background job at a time."""
    now = time.time()
    try:
        db.locks.update_one({"_id": name, "until": {"$lt": now}}, {"$set": {"until": now + ttl}}, upsert=True)
        return True
    except DuplicateKeyError:
        return False


def release_lock(name):
    db.locks.update_one({"_id": name}, {"$set": {"until": 0}})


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


def level_view(u, lang):
    done = int((u or {}).get("done_tasks", 0) or 0)
    i = level_index(done)
    lv = LEVELS[i]
    if i + 1 < len(LEVELS):
        need = LEVELS[i + 1][0]
        b, prog = bar(done - lv[0], need - lv[0]), f"{done}/{need}"
    else:
        b, prog = bar(1, 1), f"{done} · MAX"
    return {"icon": lv[1], "level": lv[3] if lang == "fa" else lv[2], "bar": b, "prog": prog,
            "mult": lv[5], "cap": DAILY_TASKS + lv[6], "idx": i}


def daily_cap(uid):
    u = db.users.find_one({"_id": uid}, {"done_tasks": 1}) or {}
    return DAILY_TASKS + LEVELS[level_index(u.get("done_tasks", 0))][6]


def utc_date(offset_days=0):
    return time.strftime("%Y-%m-%d", time.gmtime(time.time() + offset_days * 86400))


def week_id(ts=None):
    return time.strftime("%G-W%V", time.gmtime(ts if ts is not None else time.time()))
