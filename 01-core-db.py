# -*- coding: utf-8 -*-
# 01-core-db.py — کمک‌های دیتابیس: کاربر، امتیاز، خرج‌کردن، شمارنده، state مراحل
# ویرایش این فایل وقتی: ensure_user، add_points، spend، set_state
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

# ═════════════════════════════ Database helpers ═════════════════════════════
def day():
    return time.strftime("%Y-%m-%d", time.gmtime())


def ledger(uid, delta, kind, ref=""):
    db.ledger.insert_one({"uid": uid, "d": delta, "k": kind, "ref": str(ref), "t": time.time()})


def track_user_event(uid, action, detail=""):
    """Store a compact interaction audit trail without saving arbitrary message bodies."""
    try:
        now = time.time()
        label = str(detail or "")[:120]
        db.user_events.insert_one({"uid": int(uid), "action": str(action)[:40], "detail": label, "t": now})
        db.users.update_one({"_id": int(uid)}, {"$set": {"last_seen": now, "last_action": str(action)[:40], "remind_miss": 0, "blocked": False}})
    except Exception:
        log.exception("failed to track user event uid=%s action=%s", uid, action)


def user_is_banned(uid):
    u = db.users.find_one({"_id": int(uid)}, {"banned": 1}) or {}
    return bool(u.get("banned"))


def admin_text(lang, en, fa):
    return H(_rtl(fa) if lang == "fa" else en)


def ensure_user(u):
    uid, name = u["id"], (u.get("first_name") or "")[:40]
    hint = "fa" if str(u.get("language_code") or "").lower().startswith("fa") else "en"
    doc = db.users.find_one({"_id": uid})
    if not doc:
        try:
            db.users.insert_one({"_id": uid, "name": name, "username": u.get("username"), "points": START_POINTS,
                                 "hold": 0, "earned": 0, "strikes": 0, "skip": [], "lang": None,
                                 "lang_hint": hint, "joined": time.time()})
            if START_POINTS:
                ledger(uid, START_POINTS, "bonus")
        except DuplicateKeyError:
            pass
        doc = db.users.find_one({"_id": uid})
    else:
        upd = {}
        if doc.get("name") != name or doc.get("username") != u.get("username"):
            upd.update(name=name, username=u.get("username"))
        if not doc.get("lang") and not doc.get("lang_hint"):
            upd["lang_hint"] = hint
        if upd:
            db.users.update_one({"_id": uid}, {"$set": upd})
            doc.update(upd)
    return doc


def add_points(uid, delta, kind, ref=""):
    db.users.update_one({"_id": uid}, {"$inc": {"points": delta}})
    ledger(uid, delta, kind, ref)


def spend(uid, amount, kind, ref=""):
    """Atomic debit; succeeds only when the balance is sufficient."""
    r = db.users.find_one_and_update({"_id": uid, "points": {"$gte": amount}}, {"$inc": {"points": -amount}})
    if r:
        ledger(uid, -amount, kind, ref)
    return bool(r)


def counter_take(key, limit):
    try:
        db.counters.find_one_and_update({"_id": key, "n": {"$lt": limit}}, {"$inc": {"n": 1}}, upsert=True)
        return True
    except DuplicateKeyError:
        return False


def counter_get(key):
    d = db.counters.find_one({"_id": key})
    return d["n"] if d else 0


def set_state(uid, step, d):
    db.states.replace_one({"_id": uid}, {"_id": uid, "step": step, "d": d, "t": time.time()}, upsert=True)
