# -*- coding: utf-8 -*-
"""پست‌های کانال: post_to_channel، گزارش روزانه، اعلام ساعت طلایی و یادآورهای هوشمند.
پست‌های عمومی دوزبانه‌اند: انگلیسی، سپس فارسی؛ ساعت ارسال از env.
Channel posts: shared poster, daily report, golden-hour announce, smart reminders."""

from pymongo.errors import DuplicateKeyError
import time
from bot_core_config import BRAND, BRAND_FA, TASKS_CHANNEL
from bot_core_app import log
from bot_core_db import day, db
from bot_core_tg import B, U, _me, send, tg
from bot_text_i18n import _rtl, bi_btn, lang_of, t, tb
from bot_growth_core import GOLDEN_MULT, GOLDEN_WINDOW, REMIND_ON, REMIND_WINDOW, REPORT_HOUR, golden_active, in_window, utc_date
from bot_growth_fun import gift_reward


# ───────────────────────── channel posts ─────────────────────────
def post_to_channel(text, kb=None):
    if not TASKS_CHANNEL:
        return
    p = {"chat_id": TASKS_CHANNEL, "text": text, "parse_mode": "HTML", "disable_web_page_preview": True}
    if kb:
        p["reply_markup"] = {"inline_keyboard": kb}
    r = tg("sendMessage", **p)
    if not r.get("ok"):
        log.warning("post_to_channel failed: %s", r.get("description"))


def once(key):
    try:
        db.meta.insert_one({"_id": key, "t": time.time()})
        return True
    except DuplicateKeyError:
        return False


def daily_report():
    now = time.time()
    if time.gmtime().tm_hour < REPORT_HOUR or not TASKS_CHANNEL or not once(f"report:{day()}"):
        return
    start = now - now % 86400
    tasks = db.completions.count_documents({"status": "paid", "paid": {"$gte": start}})
    if tasks < 1:
        return
    new = db.users.count_documents({"joined": {"$gte": start}})
    live = db.campaigns.count_documents({"status": "active", "remaining": {"$gt": 0}})
    en = (f"<b>📊 Today on {BRAND}</b>\n<blockquote>✅ Tasks completed: <code>{tasks}</code>\n👥 New members: <code>{new}</code>\n"
          f"📣 Live orders: <code>{live}</code></blockquote>\nOpen tasks are waiting in this channel 👆")
    fa = _rtl(f"<b>📊 امروز در {BRAND_FA}</b>\n<blockquote>✅ تسک‌های انجام‌شده: <code>{tasks}</code>\n👥 اعضای جدید: <code>{new}</code>\n"
              f"📣 سفارش‌های فعال: <code>{live}</code></blockquote>\nتسک‌های باز در همین کانال منتظر شما هستند 👆")
    post_to_channel(en + "\n────────\n" + fa)


def golden_announce():
    if not golden_active() or not TASKS_CHANNEL or not once(f"golden:{day()}"):
        return
    en = (f"⚡ <b>Golden hour is LIVE!</b>\nEvery task reward is <b>x{GOLDEN_MULT}</b> until {GOLDEN_WINDOW[1]}:00 UTC. "
          "Grab the open tasks now 👇")
    fa = _rtl(f"⚡ <b>ساعت طلایی شروع شد!</b>\nپاداش تمام تسک‌ها تا ساعت {GOLDEN_WINDOW[1]}:00 (UTC) <b>{GOLDEN_MULT} برابر</b> است. "
              "همین حالا تسک‌های باز را انجام دهید 👇")
    username = _me.get("username")
    post_to_channel(en + "\n────────\n" + fa, [[U(bi_btn("b_open_bot"), f"https://t.me/{username}", "primary")]] if username else None)


# ───────────────────────── smart reminders ─────────────────────────
def send_reminders(limit=25):
    if not REMIND_ON or not in_window(REMIND_WINDOW):
        return
    now, today = time.time(), day()
    q = {"remind_off": {"$ne": True}, "blocked": {"$ne": True}, "banned": {"$ne": True}, "last_remind_day": {"$ne": today},
         "daily_last": {"$ne": today}, "last_seen": {"$lt": now - 20 * 3600, "$gt": now - 14 * 86400},
         "$or": [{"remind_miss": {"$exists": False}}, {"remind_miss": {"$lt": 3}}]}
    open_n = db.campaigns.count_documents({"status": "active", "remaining": {"$gt": 0}, "admin_paused": {"$ne": True}})
    yesterday = utc_date(-1)
    for u in list(db.users.find(q).sort("last_seen", -1).limit(limit)):
        uid, lang = u["_id"], lang_of(u)
        db.users.update_one({"_id": uid}, {"$set": {"last_remind_day": today}, "$inc": {"remind_miss": 1}})
        streak = int(u.get("streak", 0))
        at_risk = u.get("daily_last") == yesterday and streak >= 2
        reward, _ = gift_reward(streak + 1 if at_risk else 1, u)
        text = t(lang, "g_rm_risk", streak=streak, reward=reward) if at_risk else t(lang, "g_rm_gift", reward=reward, open=open_n)
        r = send(uid, text, [[B(tb(lang, "b_collect"), "gift", "success")], [B(tb(lang, "b_rm_stop"), "rm:off")]])
        if not r.get("ok") and r.get("error_code") == 403:
            db.users.update_one({"_id": uid}, {"$set": {"blocked": True}})
        time.sleep(0.05)