# -*- coding: utf-8 -*-
""" jobs پس‌زمینه: growth_tick (شغل‌های زمان‌بندی‌شده)، worker (حلقه‌ی اصلی) و growth_callback (روتر کال‌بک رشد).
اگر شغل‌ها اجرا نمی‌شوند take_lock و این فایل را ببینید.
Background jobs: growth_tick, the worker loop, and the growth callback router."""

import time
from bot_core_config import MAX_ACTIVE
from bot_core_app import log
from bot_core_db import db, take_lock
from bot_core_tg import B, ans, view
from bot_text_i18n import t, tb
from bot_ui_keyboards import acc_kb
from bot_ui_screens import acc_text
from bot_users_accounts import set_state
from bot_tasks_reactions import expire_count_claims
from bot_tasks_settle import tick
from bot_order_flow import on_state_text
from bot_growth_levels import ach_screen
from bot_growth_fun import gift_claim, wheel_screen, wheel_spin
from bot_growth_channel import daily_report, golden_announce, send_reminders
from bot_growth_leaderboard import lb_screen, weekly_close
from bot_growth_broadcast import pump_broadcasts
from bot_growth_repost import pump_repost_notices, repost_tick


# ───────────────────────── background jobs ─────────────────────────
def growth_tick():
    for job in (weekly_close, golden_announce, daily_report, send_reminders, repost_tick):
        try:
            job()
        except Exception:
            log.exception("growth job %s", job.__name__)


def worker():
    last_tick, last_exp, pending = 0.0, 0.0, False
    while True:
        try:
            now = time.time()
            if now - last_exp >= 3:
                last_exp = now
                expire_count_claims(now)                        # atomic per claim: safe on every worker
            if now - last_tick >= 30:
                last_tick = now
                if take_lock("tick", 25):
                    tick()
                    growth_tick()
            pending = pump_broadcasts()
            pending = pump_repost_notices() or pending
        except Exception:
            log.exception("tick")
        time.sleep(2 if pending else 5)


# ───────────────────────── callback router for the new screens ─────────────────────────
def growth_callback(cq, uid, u, lang, chat, mid, data):
    """Returns True when the callback belongs to the growth engine."""
    if data == "gift":
        text, kb, toast = gift_claim(uid, lang)
        ans(cq, toast)
        view(chat, mid, text, kb)
        return True
    if data == "wheel":
        ans(cq)
        text, kb = wheel_screen(uid, lang)
        view(chat, mid, text, kb)
        return True
    if data == "spin":
        wheel_spin(cq, uid, lang, chat, mid)
        return True
    if data == "top" or data in ("lb:e", "lb:r"):
        ans(cq)
        text, kb = lb_screen(uid, lang, "r" if data == "lb:r" else "e")
        view(chat, mid, text, kb)
        return True
    if data == "ach":
        ans(cq)
        text, kb = ach_screen(uid, lang)
        view(chat, mid, text, kb)
        return True
    if data in ("rm", "rm:off"):
        off = True if data == "rm:off" else not u.get("remind_off")
        db.users.update_one({"_id": uid}, {"$set": {"remind_off": off}})
        u["remind_off"] = off
        ans(cq)
        if data == "rm:off":
            view(chat, mid, t(lang, "g_rm_off"), [[B(tb(lang, "b_menu"), "home")]])
        else:
            view(chat, mid, acc_text(u), acc_kb(lang, uid))
        return True
    if data == "rep":
        last = u.get("last_join")
        if not last:
            ans(cq)
            return True
        if db.campaigns.count_documents({"owner": uid, "status": "active"}) >= MAX_ACTIVE:
            ans(cq, tb(lang, "a_max_active", n=MAX_ACTIVE), True)
            return True
        ans(cq)
        set_state(uid, "link", {"type": "join"})
        on_state_text(uid, chat, "@" + last, db.states.find_one({"_id": uid}), lang)
        return True
    if data.startswith("q:"):
        st = db.states.find_one({"_id": uid})
        if not st or st.get("step") != "qty":
            ans(cq, tb(lang, "a_step_expired"), True)
            return True
        ans(cq)
        on_state_text(uid, chat, data[2:], st, lang)
        return True
    return False