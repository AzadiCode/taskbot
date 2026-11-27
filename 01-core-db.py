# -*- coding: utf-8 -*-
"""اتصال Mongo (یا mongomock)، ایندکس کالکشن‌ها و کمک‌تابع‌های دیتابیس: day/ledger/track_user_event،
counter_take/counter_get و take_lock/release_lock. نام کالکشن‌ها و فیلدها هرگز تغییر نکند.
Mongo connection (or mongomock), collection indexes, db helpers, atomic counters and cross-worker locks."""

from pymongo.errors import DuplicateKeyError
from pymongo import MongoClient
import time
from bot_core_config import MONGO_URI
from bot_core_app import log

if MONGO_URI:
    db = MongoClient(MONGO_URI, serverSelectionTimeoutMS=8000).get_database("taskbot")
else:
    import mongomock
    db = mongomock.MongoClient().get_database("taskbot")
    log.warning("MONGO_URI is not set: using volatile in-memory storage (all data is lost on restart)")
db.completions.create_index([("uid", 1), ("cid", 1)], unique=True)     # one completion per user per campaign
db.completions.create_index([("status", 1), ("due", 1)])
db.completions.create_index([("status", 1), ("claim_expires", 1)])
db.campaigns.create_index([("status", 1), ("remaining", 1)])
db.campaigns.create_index("owner")
db.users.create_index("referred_by")
db.reaction_watch.create_index([("chat_id", 1), ("mid", 1)])
db.campaign_drafts.create_index([("post_key", 1), ("status", 1)])
db.campaign_drafts.create_index([("owner", 1), ("status", 1)])
db.reaction_credits.create_index([("post_key", 1), ("event_at", 1)])
db.user_events.create_index([("uid", 1), ("t", -1)])
db.user_events.create_index([("t", -1)])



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



def counter_take(key, limit):
    try:
        db.counters.find_one_and_update({"_id": key, "n": {"$lt": limit}}, {"$inc": {"n": 1}}, upsert=True)
        return True
    except DuplicateKeyError:
        return False


def counter_get(key):
    d = db.counters.find_one({"_id": key})
    return d["n"] if d else 0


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