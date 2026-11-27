# -*- coding: utf-8 -*-
"""تأیید واکنش: مسیر شمارشی کانال (accept/fail/consume/process/expire)، on_reaction_count/on_reaction،
پایش زنده + nudge (یادآور ریکشن) + درفت‌های ریکشن مینی‌اپ. افزایش شمارش ≤ یک ادعا؛ این قانون تغییر نکند.
Reaction verification: count-based pipeline, reaction updates, live watch text, nudges and mini-app reaction drafts."""

from flask import jsonify
from pymongo.errors import DuplicateKeyError
import random
import threading
import time
from bot_core_config import ADMINS, fmt_win
from bot_core_app import app, log
from bot_core_db import counter_take, db
from bot_core_tg import post_key, send, tg
from bot_text_i18n import H, K, lang_of, notify, short, t, tb
from bot_ui_keyboards import window_kb
from bot_ui_screens import clean_desc, ctitle
from bot_users_accounts import add_points, set_state
from bot_campaigns_listing import refresh_campaign_listing


# ═════════════════════════════ Channel reaction verification (count-based) ═════════════════════════════
def accept_count_claim(comp):
    """Assign one unit of count increase to one claim inside its time window and pay immediately."""
    from bot_tasks_settle import pay    # late binding: defined in a later part
    c = db.campaigns.find_one({"_id": comp["cid"]}) or {}
    if c.get("status") != "active":
        fail_count_claim(comp, "r_stopped")
        return False
    r = db.completions.find_one_and_update({"_id": comp["_id"], "status": "count_pending"},
                                           {"$set": {"status": "settling", "verified_at": time.time(),
                                                     "due": time.time(), "lock": time.time()}})
    if not r:
        return False
    db.users.update_one({"_id": r["uid"]}, {"$inc": {"hold": r["reward"]}})
    pay(r)
    c = db.campaigns.find_one({"_id": r["cid"]}) or {}
    if (c.get("status") == "active" and c.get("remaining", 1) == 0
            and db.completions.count_documents({"cid": r["cid"], "status": "count_pending"}) == 0):
        notify(c["owner"], "n_full_count", type=K("tn_react"), title=ctitle(c))
    return True


def fail_count_claim(comp, reason_key):
    """Close a claim that got no count increase, without reward, and return the spot safely."""
    r = db.completions.find_one_and_update({"_id": comp["_id"], "status": "count_pending"},
                                           {"$set": {"status": "failed", "failed_at": time.time()}})
    if not r:
        return False
    c = db.campaigns.find_one({"_id": r["cid"]}) or {}
    if c.get("status") == "active":
        db.campaigns.update_one({"_id": r["cid"], "status": "active"}, {"$inc": {"remaining": 1}})
        refresh_campaign_listing(r["cid"])
    elif c.get("cost"):
        add_points(r["owner"], c["cost"], "refund", r["cid"])
    if r.get("day_key"):
        db.counters.update_one({"_id": r["day_key"]}, {"$inc": {"n": -1}})
    notify(r["uid"], "n_claim_failed", reason=K(reason_key))
    # The user may retry the same campaign; the failure stays in the log for debugging.
    db.reaction_claim_logs.insert_one({"uid": r["uid"], "cid": r["cid"], "post_key": r.get("post_key"),
                                       "status": "failed", "reason": reason_key, "t": time.time()})
    db.completions.delete_one({"_id": r["_id"], "status": "failed"})
    return True


def consume_credit_for_claim(comp):
    """Consume one unit of a count-increase credit; each increase verifies at most its real number of units."""
    c = db.campaigns.find_one({"_id": comp["cid"]}) or {}
    if c.get("status") != "active":
        fail_count_claim(comp, "r_paused")
        return False
    # A per-user baseline taken when the user returns would already include their reaction, so unused aggregate
    # credits from the eligible window are used. This stays a count-based estimate: it cannot prove who reacted.
    query = {"post_key": comp.get("post_key"),
             "event_at": {"$gte": float(comp.get("task_started", 0)), "$lte": float(comp.get("task_deadline", 0))},
             "delta": {"$gt": 0}}
    for credit in db.reaction_credits.find(query).sort([("event_at", 1)]):
        while True:
            current = db.reaction_credits.find_one({"_id": credit["_id"]})
            if not current or int(current.get("used", 0)) >= int(current.get("delta", 0)):
                break
            used = int(current.get("used", 0))
            updated = db.reaction_credits.update_one({"_id": current["_id"], "used": used,
                                                      "delta": {"$gte": used + 1}}, {"$inc": {"used": 1}})
            if updated.modified_count:
                if accept_count_claim(comp):
                    return True
                db.reaction_credits.update_one({"_id": current["_id"], "used": used + 1}, {"$inc": {"used": -1}})
                return False
            # another worker consumed this unit; re-read the credit
    return False


def invalidate_count_credits(key, decrease):
    """When the count drops, neutralise unused increase credits by the same amount."""
    remaining = int(decrease)
    if remaining <= 0:
        return
    for credit in db.reaction_credits.find({"post_key": key}).sort([("event_at", -1)]):
        used, total_credit = int(credit.get("used", 0)), int(credit.get("delta", 0))
        cut = min(max(0, total_credit - used), remaining)
        if cut:
            db.reaction_credits.update_one({"_id": credit["_id"], "delta": total_credit, "used": used},
                                           {"$set": {"delta": total_credit - cut}})
            remaining -= cut
        if remaining <= 0:
            break


def process_count_claims(key, event_at, old_total, new_total, delta):
    if delta <= 0:
        invalidate_count_credits(key, -delta)
        return
    claims = db.completions.find({"status": "count_pending", "post_key": key,
                                  "task_started": {"$lte": event_at},
                                  "task_deadline": {"$gte": event_at}}, sort=[("task_started", 1)])
    for comp in claims:
        if not consume_credit_for_claim(comp):
            credit_query = {"post_key": key, "event_at": {"$gte": float(comp.get("task_started", 0)),
                                                          "$lte": float(comp.get("task_deadline", 0))}}
            if not any(int(x.get("used", 0)) < int(x.get("delta", 0)) for x in db.reaction_credits.find(credit_query)):
                break


def expire_count_claims(now):
    for comp in db.completions.find({"status": "count_pending", "claim_expires": {"$lte": now}}).limit(200):
        fail_count_claim(comp, "r_no_increase")
    # Credits are kept for one day only (review + double-spend protection) to bound database size.
    db.reaction_credits.delete_many({"received_at": {"$lt": now - 86400}})
    db.reaction_events.delete_many({"received_at": {"$lt": now - 14 * 86400}})


def on_reaction_count(mr, update_id=None):
    """Store the channel's aggregate count snapshot and map each unit of increase to at most one claim."""
    chat = mr.get("chat") or {}
    chat_id, mid = chat.get("id"), mr.get("message_id")
    if chat_id is None or mid is None:
        return
    key = post_key(chat_id, mid)
    received_at = time.time()
    event_at = float(mr.get("date") or received_at)
    old = db.reaction_watch.find_one({"_id": key})
    if not old:
        # Only posts that someone created a campaign for are stored; never every channel.
        if not db.campaigns.count_documents({"chat_id": chat_id, "mid": int(mid), "type": "react", "mode": "count"}):
            return
    if update_id is not None:
        try:
            db.reaction_events.insert_one({"_id": int(update_id), "post_key": key, "received_at": received_at})
        except DuplicateKeyError:
            return
    if old and update_id is not None and int(old.get("last_update_id", -1)) >= int(update_id):
        return
    if old and old.get("event_at") and event_at < float(old["event_at"]):
        return

    reactions, total = [], 0
    for item in (mr.get("reactions") or []):
        typ = item.get("type") or {}
        kind = typ.get("type")
        if kind == "emoji":
            label = str(typ.get("emoji") or "?")
        elif kind == "custom_emoji":
            label = "custom"
        elif kind == "paid":
            label = "paid"
        else:
            label = str(kind or "?")
        count = max(0, int(item.get("total_count", 0)))
        total += count
        reactions.append({"label": label[:40], "count": count, "type": typ})
    reactions.sort(key=lambda x: x["count"], reverse=True)
    old_total = int(old["total"]) if old and old.get("total") is not None else None
    set_fields = {"chat_id": chat_id, "mid": int(mid), "total": total, "reactions": reactions,
                  "event_at": event_at, "updated_at": received_at}
    if update_id is not None:
        set_fields["last_update_id"] = int(update_id)
    if chat.get("username"):
        set_fields["uname"] = chat["username"]
    if chat.get("title"):
        set_fields["title"] = chat["title"][:100]
    if update_id is not None:                                     # Telegram itself reports activity on this post
        set_fields["last_active"] = received_at
        set_fields["kick_at"] = received_at
    elif old and old.get("total") is not None and int(old["total"]) != total:   # the helper saw the counter move
        set_fields["last_active"] = received_at
    db.reaction_watch.update_one({"_id": key}, {"$set": set_fields, "$setOnInsert": {"created_at": received_at}}, upsert=True)

    nudge_up = bool(old and old.get("nudge_up"))
    if old_total is not None and total != old_total:
        delta = total - old_total
        ns, ne = (float(old.get("nudge_start", 0) or 0), float(old.get("nudge_end", 0) or 0)) if old else (0.0, 0.0)
        if ns and ns - 1 <= event_at <= ne + 15:
            # The bot's own temporary reaction (+1 then -1) is not a user reaction: take it out of the delta.
            if delta > 0 and not nudge_up:
                delta -= 1
                nudge_up = True
            elif delta < 0 and nudge_up:
                delta += 1
                nudge_up = False
            db.reaction_watch.update_one({"_id": key}, {"$set": {"nudge_up": nudge_up}})
        if delta > 0:
            credit_id = int(update_id) if update_id is not None else f"{key}:{int(event_at)}:{random.randint(1000, 9999)}"
            try:
                db.reaction_credits.insert_one({"_id": credit_id, "post_key": key, "old_total": old_total,
                                                "new_total": total, "delta": delta, "used": 0,
                                                "event_at": event_at, "received_at": received_at})
            except DuplicateKeyError:
                pass
            process_count_claims(key, event_at, old_total, total, delta)
        elif delta < 0:
            invalidate_count_credits(key, -delta)

    try:
        activate_reaction_drafts(key)
    except Exception:
        log.exception("activate_reaction_drafts")
    # If the campaign owner was waiting for the first snapshot, move them on to choosing the time limit.
    latest = db.reaction_watch.find_one({"_id": key}) or {}
    owner = latest.get("calibrating_owner")
    if owner:
        st = db.states.find_one({"_id": int(owner)})
        if st and st.get("step") == "count_baseline":
            d = st.get("d", {})
            db.reaction_watch.update_one({"_id": key, "calibrating_owner": owner},
                                         {"$unset": {"calibrating_owner": "", "calibrating_at": ""}})
            set_state(int(owner), "window", d)
            notify(int(owner), "window_received", kb=window_kb, total=total)


def on_reaction(mr):
    """Per-user reactions in groups where the bot is an administrator (anonymous users/channels have no such update)."""
    u = mr.get("user")
    if not u:
        return
    db.reacts.update_one({"_id": f"{mr['chat']['id']}:{mr['message_id']}:{u['id']}"},
                         {"$set": {"on": bool(mr.get("new_reaction")), "t": time.time()}}, upsert=True)




def reaction_watch_text(uid, lang, all_admin=False):
    query = {} if all_admin else {"$or": [{"owner": uid}, {"owners": uid}]}
    watches = list(db.reaction_watch.find(query, sort=[("updated_at", -1)], limit=8))
    if not watches:
        return t(lang, "rw_empty")
    now = time.time()
    rows = []
    for w in watches:
        total = w.get("total")
        upd = w.get("updated_at")
        if upd:
            age = max(0, int(now - upd))
            age_text = tb(lang, "rw_age", m=age // 60, s=age % 60)
            delay = max(0, int(upd - w.get("event_at", upd)))
            delay_text = tb(lang, "rw_delay", d=delay)
        else:
            age_text, delay_text = tb(lang, "rw_age_none"), tb(lang, "unknown")
        extra = ""
        if w.get("reactions"):
            labels = {"custom": tb(lang, "lbl_custom"), "paid": tb(lang, "lbl_paid")}
            lst = ", ".join(f"{labels.get(x['label'], x['label'])} {x['count']}" for x in w["reactions"][:5])
            extra += str(t(lang, "rw_top", list=lst))
        camps = list(db.campaigns.find({"type": "react", "mode": "count", "chat_id": w.get("chat_id"),
                                        "mid": w.get("mid"), "status": "active"},
                                       {"target": 1, "remaining": 1, "base_count": 1, "window_min": 1}))
        if camps:
            c = camps[-1]
            base = c.get("base_count")
            delta = ""
            if total is not None and base is not None:
                delta = tb(lang, "rw_delta", delta=f"{int(total) - int(base):+d}")
            extra += str(t(lang, "rw_camp", target=c.get("target", 0), remaining=c.get("remaining", 0),
                           window=fmt_win(lang, c.get("window_min", 5)), delta=delta))
        title = short(w.get("title") or w.get("uname") or str(w.get("chat_id")), 40)
        rows.append(str(t(lang, "rw_row", title=title, mid=w.get("mid", "?"),
                          total=total if total is not None else tb(lang, "unknown"),
                          age=age_text, delay=delay_text, extra=H(extra))))
    return t(lang, "rw_head", rows=H("\n\n".join(rows)))



# ═════════════════════ Channel reactions: no waiting for the first count ═════════════════════
def pick_nudge_emoji(chat_id):
    """An emoji the channel really allows (a fixed 👍 fails when the channel restricts its reactions)."""
    r = tg("getChat", chat_id=chat_id)
    if not r.get("ok"):
        return "\U0001F44D", None
    allowed = (r.get("result") or {}).get("available_reactions")
    if allowed is None:                       # field absent = every emoji reaction is allowed
        return "\U0001F44D", None
    emojis = [x.get("emoji") for x in allowed if x.get("type") == "emoji" and x.get("emoji")]
    if not emojis:                            # empty/odd list: try anyway, Telegram gives the real answer
        return "\U0001F44D", None
    return ("\U0001F44D" if "\U0001F44D" in emojis else emojis[0]), None


def nudge_once(chat_id, mid):
    """Bot adds a reaction and removes it again so Telegram sends a fresh count. Returns (ok, detail) and records it."""
    emoji, why = pick_nudge_emoji(chat_id)
    ok, detail = False, why or ""
    if emoji:
        # Mark the window of the bot's own temporary reaction so on_reaction_count never turns it into a paid credit.
        try:
            t0 = time.time()
            db.reaction_watch.update_one({"_id": post_key(chat_id, mid)},
                                         {"$set": {"nudge_start": t0, "nudge_end": t0 + 30, "nudge_up": False}})
        except Exception:
            log.exception("nudge window")
        r = tg("setMessageReaction", chat_id=chat_id, message_id=int(mid), reaction=[{"type": "emoji", "emoji": emoji}])
        ok, detail = bool(r.get("ok")), ("" if r.get("ok") else str(r.get("description", "failed")))
        if ok:
            time.sleep(2)
            tg("setMessageReaction", chat_id=chat_id, message_id=int(mid), reaction=[])
            try:
                db.reaction_watch.update_one({"_id": post_key(chat_id, mid)}, {"$set": {"nudge_end": time.time()}})
            except Exception:
                log.exception("nudge window end")
    if not ok:
        log.warning("nudge_reaction failed for %s/%s: %s", chat_id, mid, detail)
    try:
        db.reaction_watch.update_one({"_id": post_key(chat_id, mid)},
                                     {"$set": {"nudge_at": time.time(), "nudge_ok": ok, "nudge_err": detail[:200]}})
    except Exception:
        log.exception("nudge record")
    return ok, detail


def nudge_reaction(chat_id, mid):
    """Background nudge, at most once a minute per post. Failures are logged and stored (see /reactcheck)."""
    from bot_userbot_reader import UB    # late binding: defined in a later part
    try:
        if UB.enabled_cached():                      # helper account reads the counter directly: no bot reaction needed
            w = db.reaction_watch.find_one({"_id": post_key(chat_id, mid)}, {"ub_bad_until": 1}) or {}
            if float(w.get("ub_bad_until", 0) or 0) < time.time():
                return
    except Exception:
        log.exception("nudge guard")
    if not counter_take(f"nudge:{post_key(chat_id, mid)}:{int(time.time() // 60)}", 1):
        return

    def run():
        try:
            nudge_once(chat_id, mid)
        except Exception:
            log.exception("nudge_reaction")
    threading.Thread(target=run, daemon=True).start()


def touch_post_active(chat_id, mid, kick=False, min_gap=60):
    """Marks a count-order post as 'in demand' so the helper account reads it more often for a while.
    Cheap and throttled: it only writes when the last mark is older than `min_gap` seconds."""
    try:
        now = time.time()
        q = {"_id": post_key(chat_id, mid)}
        if not kick:
            q["last_active"] = {"$not": {"$gt": now - min_gap}}
        upd = {"last_active": now}
        if kick:
            upd["kick_at"] = now
        db.reaction_watch.update_one(q, {"$set": upd})
    except Exception:
        log.exception("touch_post_active")


def live_reaction_posts():
    """Posts the helper account must read: active count orders (warm), pending claims / waiting drafts / calibration (hot)."""
    posts = {}

    def add(key, hot, uname=None):
        try:
            chat_id, mid = str(key).rsplit(":", 1)
            chat_id, mid = int(chat_id), int(mid)
        except (TypeError, ValueError):
            return
        p = posts.setdefault(key, {"chat_id": chat_id, "mid": mid, "uname": None, "hot": False,
                                   "active_at": 0.0, "kick_at": 0.0})
        p["hot"] = p["hot"] or hot
        p["uname"] = p["uname"] or uname

    for c in db.campaigns.find({"type": "react", "mode": "count", "status": "active", "remaining": {"$gt": 0}},
                               {"chat_id": 1, "mid": 1, "uname": 1, "listed_at": 1}).limit(80):
        if c.get("chat_id") is not None and c.get("mid"):
            add(post_key(c["chat_id"], c["mid"]), False, c.get("uname"))
            posts[post_key(c["chat_id"], c["mid"])]["active_at"] = max(posts[post_key(c["chat_id"], c["mid"])]["active_at"],
                                                                         float(c.get("listed_at") or 0))
    for key in db.completions.distinct("post_key", {"status": "count_pending"}):
        add(key, True)
    for d in db.campaign_drafts.find({"status": {"$in": ["waiting", "activating"]}}, {"post_key": 1, "uname": 1}):
        add(d.get("post_key"), True, d.get("uname"))
    for w in db.reaction_watch.find({"calibrating_owner": {"$exists": True}}, {"uname": 1}):
        add(w["_id"], True, w.get("uname"))
    if posts:                                                    # demand signals: last change / app visit / bot update
        for w in db.reaction_watch.find({"_id": {"$in": list(posts)}}, {"last_active": 1, "kick_at": 1}):
            p = posts.get(w["_id"])
            if p:
                p["active_at"] = max(p["active_at"], float(w.get("last_active") or 0))
                p["kick_at"] = float(w.get("kick_at") or 0)
    return posts


def userbot_notify(text):
    for a in list(ADMINS)[:5]:
        try:
            send(a, text)
        except Exception:
            log.exception("userbot notify")


def queue_reaction_draft(uid, link, qty, body, d, key):
    try:
        window = int(body.get("windowMin", 5))
    except (TypeError, ValueError):
        window = 5
    db.campaign_drafts.delete_many({"owner": uid, "post_key": key, "status": "waiting"})
    if db.campaign_drafts.count_documents({"owner": uid, "status": "waiting"}) >= 5:
        return jsonify(error="max_active", message="Too many orders are being prepared. Wait for them to start."), 409
    db.campaign_drafts.insert_one({"owner": uid, "post_key": key, "link": link, "quantity": qty,
                                   "windowMin": window if window in (2, 5) else 5, "title": d["title"], "uname": d["uname"], "desc": clean_desc(body.get("desc")),
                                   "status": "waiting", "created": time.time()})
    return jsonify(ok=True, status="preparing"), 202


def expire_drafts():
    db.campaign_drafts.update_many({"status": "waiting", "created": {"$lt": time.time() - 3 * 3600}},
                                   {"$set": {"status": "expired", "error": "expired", "finished": time.time()}})


def activate_reaction_drafts(key):
    """Called when a fresh count for a post has just been stored: start every waiting order for that post."""
    from bot_miniapp_tasks import make_campaign    # late binding: defined in a later part
    expire_drafts()
    for dr in list(db.campaign_drafts.find({"post_key": key, "status": "waiting"})):
        if not db.campaign_drafts.find_one_and_update({"_id": dr["_id"], "status": "waiting"}, {"$set": {"status": "activating"}}):
            continue
        uid = int(dr["owner"])
        u = db.users.find_one({"_id": uid}) or {"_id": uid}
        lang = lang_of(u)
        try:
            with app.app_context():
                resp, code = make_campaign(u, {"type": "react", "link": dr["link"], "quantity": dr["quantity"],
                                               "windowMin": dr["windowMin"], "desc": dr.get("desc", "")}, activating=True)
                data = resp.get_json() or {}
        except Exception:
            log.exception("activate draft")
            resp, code, data = None, 500, {"error": "publish_failed"}
        if code == 201:
            db.campaign_drafts.update_one({"_id": dr["_id"]}, {"$set": {"status": "done", "finished": time.time()}})
            send(uid, ("✅ کمپین واکنش شما فعال شد." if lang == "fa" else "✅ Your reaction campaign is now live."))
        elif data.get("error") == "baseline_pending":
            db.campaign_drafts.update_one({"_id": dr["_id"]}, {"$set": {"status": "waiting"}})
        else:
            db.campaign_drafts.update_one({"_id": dr["_id"]}, {"$set": {"status": "failed", "error": data.get("error", "publish_failed"),
                                                                       "finished": time.time()}})
            send(uid, ("❌ کمپین واکنش شروع نشد؛ استارزی کم نشد. " if lang == "fa" else "❌ The reaction campaign could not start; no Stars were charged. ")
                 + str(data.get("message", ""))[:200])