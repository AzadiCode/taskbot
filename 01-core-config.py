# -*- coding: utf-8 -*-
# 01-core-config.py — تنظیمات و متغیرهای محیطی، نوع تسک‌ها (TYPES)، اتصال دیتابیس، ساخت app
# ویرایش این فایل وقتی: عوض کردن مقدار پیش‌فرض، پاداش/هزینه‌ی تسک‌ها، env جدید
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

import os, re, time, html, hashlib, hmac, json, random, logging, threading


import requests


from urllib.parse import quote, parse_qsl


from flask import Flask, request, jsonify, send_from_directory, redirect, Response


from pymongo import MongoClient


from pymongo.errors import DuplicateKeyError


from bson import ObjectId


from bson.errors import InvalidId


# ═════════════════════════════ Configuration ═════════════════════════════
BOT_TOKEN = os.environ["BOT_TOKEN"]


BASE_URL = os.environ["BASE_URL"].rstrip("/")                      # e.g. https://yourapp.onrender.com


MONGO_URI = os.environ.get("MONGO_URI", "").strip()                # empty = in-memory (not persisted)


SECRET_KEY = os.environ.get("SECRET_KEY", BOT_TOKEN)


ADMINS = {int(x) for x in re.findall(r"\d+", os.environ.get("ADMIN_IDS", ""))}


TASKS_CHANNEL = os.environ.get("TASKS_CHANNEL", "").strip()        # e.g. @MyTasksChannel (bot must be admin)


TASKS_CHANNEL_URL = os.environ.get("TASKS_CHANNEL_URL", "").strip()


BRAND = os.environ.get("BRAND_NAME", "Memberland").strip() or "Memberland"          # English display name


BRAND_FA = os.environ.get("BRAND_NAME_FA", "ممبرلند").strip() or "ممبرلند"            # Persian display name


BRAND_ID = os.environ.get("BRAND_ID", "mmberland").strip().lstrip("@") or "mmberland"  # public ID shown as @mmberland


MENU_BUTTON = os.environ.get("MENU_BUTTON", "commands").strip().lower()              # commands (default, keeps the / menu) | webapp


START_POINTS = int(os.environ.get("START_POINTS", "13"))


HOLD_HOURS = float(os.environ.get("HOLD_HOURS", "24"))


DAILY_TASKS = int(os.environ.get("DAILY_TASKS", "60"))


STRIKE_LIMIT = int(os.environ.get("STRIKE_LIMIT", "3"))


REF_JOIN_BONUS = int(os.environ.get("REF_JOIN_BONUS", "2"))


REF_ACTIVE_BONUS = int(os.environ.get("REF_ACTIVE_BONUS", "8"))


REF_ACTIVE_TASKS = int(os.environ.get("REF_ACTIVE_TASKS", "3"))


REF_DAILY_CAP = int(os.environ.get("REF_DAILY_CAP", "20"))


MAX_QTY = int(os.environ.get("MAX_QTY", "500"))


MAX_ACTIVE = int(os.environ.get("MAX_ACTIVE", "10"))


REACTION_UPDATE_GRACE = int(os.environ.get("REACTION_UPDATE_GRACE", "25"))   # extra seconds after the time limit for Telegram's count to arrive


REACTION_BASELINE_MAX_AGE = int(os.environ.get("REACTION_BASELINE_MAX_AGE", "900"))


CLAIM_WAIT_SEC = max(3, int(os.environ.get("CLAIM_WAIT_SEC", "15")))            # Mini App: length of the verification bar


CHANNEL_WAIT_SEC = max(3, min(13, int(os.environ.get("CHANNEL_WAIT_SEC", "12"))))   # channel button: Telegram drops callback answers after ~15 s


def fmt_secs(lang, sec):
    sec = max(1, int(round(float(sec))))
    if sec < 60:
        return f"{sec} ثانیه" if lang == "fa" else f"{sec} seconds"
    m = sec / 60.0
    m = int(m) if m == int(m) else round(m, 1)
    return f"{m} دقیقه" if lang == "fa" else f"{m} min"


def fmt_win(lang, minutes):
    return fmt_secs(lang, float(minutes or 5) * 60)


def claim_deadline(window_min, now):
    """Time limit chosen by the order owner + a short grace for the count update (was a fixed 3 minutes)."""
    return now + float(window_min) * 60 + REACTION_UPDATE_GRACE


ONLINE_WINDOW_SEC = int(os.environ.get("ONLINE_WINDOW_SEC", "300"))        # "online now" = activity in the last 5 minutes


ADMIN_PANEL_KEY = os.environ.get("ADMIN_PANEL_KEY", "")


TG_API_ID = os.environ.get("TG_API_ID", "")          # helper account (userbot): from my.telegram.org


TG_API_HASH = os.environ.get("TG_API_HASH", "")


ADMIN_MONITOR_INTERVAL = int(os.environ.get("ADMIN_MONITOR_INTERVAL", "60"))


VERSION = "v65-memberland"


# reward for the doer / cost per unit for the campaign owner / minimum wait (seconds)
TYPES = {
    "join":  {"reward": 3, "cost": 4, "wait": 0},
    "react": {"reward": 2, "cost": 3, "wait": 0},
    "view":  {"reward": 1, "cost": 2, "wait": 0},
}


logging.basicConfig(level=logging.INFO)


log = logging.getLogger("taskbot")


app = Flask(__name__)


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


HOOK_SECRET = hashlib.sha256(("hook" + SECRET_KEY).encode()).hexdigest()[:32]


_me = {}


_last_admin_check = 0.0
