# -*- coding: utf-8 -*-
"""تسویه: undo (برگشت+strike)، pay (پرداخت+رفرال+گیمیفای)، settle (بازبینی hold) و tick دوره‌ای.
قلب اقتصاد ربات؛ هر تغییری این‌جا رفتار مالی را عوض می‌کند.
Settlement core: undo (reverse+strike), pay (reward+referral+gamification), settle (hold review) and periodic tick."""

import time
from bot_core_config import STRIKE_LIMIT
from bot_core_app import log
from bot_core_db import db, ledger
from bot_core_tg import bot_admin_status, member_ok, send, tg
from bot_text_i18n import H, K, notify, t, ulang
from bot_users_accounts import add_points
from bot_users_referral import ref_on_task_paid
from bot_campaigns_listing import campaign_needs_admin, monitor_campaign_admins, pause_for_admin_loss, refresh_campaign_listing
from bot_tasks_claims import next_kb
from bot_tasks_reactions import expire_count_claims


# ═════════════════════════════ Reversal / payout / review ═════════════════════════════
def undo(comp, had_hold, strike, why_key):
    """Reverse a completion: drop pending coins, reopen the spot (or refund the owner if the campaign was cancelled)."""
    inc = {"hold": -comp["reward"]} if had_hold else {}
    if strike:
        inc["strikes"] = 1
    if inc:
        db.users.update_one({"_id": comp["uid"]}, {"$inc": inc})
    r = db.campaigns.update_one({"_id": comp["cid"], "status": "active"}, {"$inc": {"remaining": 1}})
    if r.matched_count:
        refresh_campaign_listing(comp["cid"])
    else:
        c = db.campaigns.find_one({"_id": comp["cid"]}) or {}
        if c.get("cost"):
            add_points(comp["owner"], c["cost"], "refund", comp["cid"])
    notify(comp["uid"], "n_reversed", why=K(why_key),
           strike=(lambda lang: t(lang, "n_strike", limit=STRIKE_LIMIT)) if strike else H(""))


def pay(comp, announce=True):
    from bot_growth_hooks import gamify_on_paid    # late binding: defined in a later part
    from bot_growth_levels import progress_line    # late binding: defined in a later part
    r = db.completions.find_one_and_update({"_id": comp["_id"], "status": "settling"},
                                           {"$set": {"status": "paid", "paid": time.time()}})
    if not r:
        return
    db.users.update_one({"_id": comp["uid"]}, {"$inc": {"hold": -comp["reward"], "points": comp["reward"],
                                                         "earned": comp["reward"]}})
    ledger(comp["uid"], comp["reward"], "task", comp["cid"])
    try:
        gamify_on_paid(comp)                      # golden hour, level-ups, weekly score, achievements
    except Exception:
        log.exception("gamify_on_paid")
    if announce:
        lg = ulang(comp["uid"])
        send(comp["uid"], H(str(t(lg, "n_paid", reward=comp["reward"])) + progress_line(comp["uid"], lg)), next_kb(lg, comp["uid"]))
    try:
        ref_on_task_paid(comp["uid"], comp.get("type"))
    except Exception:
        log.exception("ref_on_task_paid")


def settle(comp):
    """End of the review period: re-check, then pay or reverse."""
    c = db.campaigns.find_one({"_id": comp["cid"]}) or {}
    ok = True
    if campaign_needs_admin(c):
        if c.get("admin_paused"):
            raise RuntimeError("campaign paused: bot admin access missing")
        status = bot_admin_status(c.get("chat_id"))
        if status is None:
            raise RuntimeError("temporary API error while checking bot admin status")
        if not status:
            pause_for_admin_loss(c)
            raise RuntimeError("campaign paused: bot admin access missing")
    if comp["type"] == "join":
        r = tg("getChatMember", chat_id=c.get("chat_id"), user_id=comp["uid"])
        if not r.get("ok"):
            raise RuntimeError("temporary API error while checking user membership")
        ok = member_ok(r["result"])
    elif comp["type"] == "react" and c.get("mode") == "auto":
        d = db.reacts.find_one({"_id": f"{c.get('chat_id')}:{c.get('mid')}:{comp['uid']}"})
        ok = bool(d and d.get("on"))
    if ok:
        return pay(comp)
    r = db.completions.find_one_and_update({"_id": comp["_id"], "status": "settling"}, {"$set": {"status": "reversed"}})
    if r:
        undo(comp, True, True, "r_left")


_last = {"clean": 0}


def tick():
    now = time.time()
    monitor_campaign_admins(now)
    expire_count_claims(now)
    db.completions.update_many({"status": "settling", "lock": {"$lt": now - 600}}, {"$set": {"status": "pending"}})
    while True:
        comp = db.completions.find_one_and_update({"status": "pending", "due": {"$lte": now}},
                                                  {"$set": {"status": "settling", "lock": now}})
        if not comp:
            break
        try:
            settle(comp)
        except Exception:
            log.exception("settle")
            db.completions.update_one({"_id": comp["_id"], "status": "settling"},
                                      {"$set": {"status": "pending", "due": time.time() + 60}})
            break
    if now - _last["clean"] > 3600:
        _last["clean"] = now
        db.reacts.delete_many({"t": {"$lt": now - 40 * 86400}})
        db.sessions.delete_many({"t": {"$lt": now - 7 * 86400}})