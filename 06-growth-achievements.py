# -*- coding: utf-8 -*-
# 06-growth-achievements.py — دستاوردها، لول‌ها، نوار پیشرفت
# ویرایش این فایل وقتی: دستاوردها و لول
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

# ───────────────────────── achievements & levels ─────────────────────────
def check_achievements(uid):
    u = db.users.find_one({"_id": uid}) or {}
    have, won = set(u.get("ach", [])), []
    for a in ACH:
        if a[0] not in have and int(u.get(a[5], 0) or 0) >= a[6]:
            if db.users.update_one({"_id": uid, "ach": {"$ne": a[0]}}, {"$push": {"ach": a[0]}}).modified_count:
                won.append(a)
    if not won:
        return
    total = sum(a[4] for a in won)
    add_points(uid, total, "achievement", ",".join(a[0] for a in won))
    lang = lang_of(u)
    rows = "\n".join(f"{a[1]} {html.escape(a[3] if lang == 'fa' else a[2])} — <code>+{a[4]}</code>" for a in won)
    send(uid, t(lang, "g_ach_new", rows=H(rows), total=total), [[B(tb(lang, "b_ach"), "ach")]])


def ach_screen(uid, lang):
    u = db.users.find_one({"_id": uid}) or {}
    have = set(u.get("ach", []))
    rows = [f"{'✅' if a[0] in have else '🔒'} {a[1]} {html.escape(a[3] if lang == 'fa' else a[2])} — <code>+{a[4]}</code> ⭐" for a in ACH]
    text = t(lang, "g_ach", n=len(have & {a[0] for a in ACH}), total=len(ACH), rows=H("\n".join(rows)))
    return text, [[B(tb(lang, "b_acc"), "acc")], [B(tb(lang, "b_menu"), "home")]]


def ladder_text(u, lang):
    have = set((u or {}).get("ach", []))
    rows = [str(t(lang, "g_ladder_row", mark="✅" if a[0] in have else "🔒", need=a[6], reward=a[4])) for a in ACH if a[5] == "ref_active_count"]
    return t(lang, "g_ladder", rows=H("\n".join(rows)))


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


def progress_line(uid, lang):
    u = db.users.find_one({"_id": uid}) or {}
    lv = level_view(u, lang)
    gold = t(lang, "g_golden_line", m=GOLDEN_MULT) if golden_active() else H("")
    return str(t(lang, "g_progress", icon=lv["icon"], level=lv["level"], bar=lv["bar"], prog=lv["prog"],
                 today=counter_get(f"d:{uid}:{day()}"), cap=lv["cap"], golden=gold))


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
