# -*- coding: utf-8 -*-
"""حساب کاربر: ensure_user، add_points/spend (تنها مسیر تغییر موجودی)، user_is_banned، set_state.
اقتصاد و فیلدهای دیتابیس عوض نشود؛ هر موجودی‌سنجی از همین توابع می‌گذرد.
User accounts: ensure_user, add_points/spend (the only balance paths), ban check, wizard state store."""

from pymongo.errors import DuplicateKeyError
import time
from bot_core_config import START_POINTS
from bot_core_db import db, ledger

def user_is_banned(uid):
    u = db.users.find_one({"_id": int(uid)}, {"banned": 1}) or {}
    return bool(u.get("banned"))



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




def set_state(uid, step, d):
    db.states.replace_one({"_id": uid}, {"_id": uid, "step": step, "d": d, "t": time.time()}, upsert=True)