# -*- coding: utf-8 -*-
"""routeهای تسک و سفارش مینی‌اپ: start/claim/claim-status/campaigns/create/stop + make_campaign (نقطه‌ی ساخت سفارش).
make_campaign از جریان‌های دیگر هم صدا زده می‌شود؛ امضایش ثابت بماند.
Mini-app task & campaign routes (start/claim/status/campaigns/create/stop) + make_campaign."""

from flask import jsonify, request
from bson.errors import InvalidId
from bson import ObjectId
import time
from bot_core_config import CLAIM_WAIT_SEC, MAX_ACTIVE, MAX_QTY, STRIKE_LIMIT, TASKS_CHANNEL, TYPES, claim_deadline
from bot_core_app import app, log
from bot_core_db import day, db
from bot_core_tg import bot_admin_status, bot_is_admin, link_of, member_ok, post_key, resolve_chat, tg
from bot_text_i18n import lang_of
from bot_ui_screens import clean_desc
from bot_users_accounts import add_points, spend
from bot_campaigns_listing import campaign_needs_admin, is_legacy, pause_for_admin_loss, publish_campaign, refresh_campaign_listing
from bot_tasks_claims import claim_alert, fresh_reaction_snapshot, grant, required_channel_member, settle_instantly
from bot_tasks_reactions import consume_credit_for_claim, expire_drafts, fail_count_claim, nudge_reaction, queue_reaction_draft, touch_post_active
from bot_order_flow import CHAN_RE, POST_RE, needs_admin_mode
from bot_growth_levels import check_achievements
from bot_miniapp_api import miniapp_campaign_payload, miniapp_dashboard_data, miniapp_identity, miniapp_type_name


@app.post("/api/miniapp/tasks/<cid_s>/start")
def miniapp_start_task(cid_s):
    """Prepare the same verification session as the bot, then return the real task destination."""
    u, err = miniapp_identity()
    if err:
        return err
    uid = int(u["_id"])
    try:
        cid = ObjectId(cid_s)
    except (InvalidId, TypeError):
        return jsonify(error="invalid_id"), 400

    # Keep the existing task-channel membership requirement.
    if TASKS_CHANNEL:
        member = required_channel_member(uid)
        if member is None:
            return jsonify(error="membership_check_unavailable"), 503
        if not member:
            return jsonify(error="task_channel_required"), 403

    c = db.campaigns.find_one({"_id": cid})
    if not c or c.get("status") != "active" or int(c.get("remaining", 0) or 0) < 1:
        return jsonify(error="task_unavailable"), 409
    if is_legacy(c):
        return jsonify(error="task_unavailable"), 409
    if c.get("owner") == uid:
        return jsonify(error="own_task"), 403
    if db.completions.find_one({"uid": uid, "cid": cid}):
        return jsonify(error="already_done"), 409
    if int(u.get("strikes", 0) or 0) >= STRIKE_LIMIT:
        return jsonify(error="account_restricted"), 403
    if campaign_needs_admin(c):
        if c.get("admin_paused"):
            return jsonify(error="task_paused"), 409
        admin_status = bot_admin_status(c.get("chat_id"))
        if admin_status is None:
            return jsonify(error="admin_check_unavailable"), 503
        if not admin_status:
            pause_for_admin_loss(c)
            return jsonify(error="task_paused"), 409

    target_url = link_of(c)
    if not target_url:
        return jsonify(error="target_unavailable"), 409

    session_id = f"{uid}:{cid}"
    existing = db.sessions.find_one({"_id": session_id})
    now = time.time()
    # Do not reset a reaction window on repeated taps. Create a session only when needed.
    session_valid = bool(existing and now - float(existing.get("t", 0) or 0) < 86400)
    if c.get("type") == "react" and c.get("mode") == "count" and existing:
        session_valid = session_valid and now <= float(existing.get("task_deadline", 0) or 0)
    if not session_valid:
        if c.get("type") == "react" and c.get("mode") == "count":
            touch_post_active(c.get("chat_id"), c.get("mid"), kick=True, min_gap=20)   # user is about to react: refresh now
            snap = fresh_reaction_snapshot(c.get("chat_id"), c.get("mid"))
            if not snap:
                return jsonify(error="reaction_data_unavailable"), 409
            window_min = float(c.get("window_min", 5))
            session = {"t": now, "task_started": now - window_min * 60,
                       "task_deadline": claim_deadline(window_min, now),
                       "baseline_total": int(c.get("base_count", snap.get("total", 0))),
                       "baseline_at": float(c.get("base_updated_at", snap.get("updated_at", now))),
                       "post_key": post_key(c["chat_id"], c["mid"])}
        else:
            session = {"t": now}
        db.sessions.update_one({"_id": session_id}, {"$set": session}, upsert=True)
    cur = db.sessions.find_one({"_id": session_id}) or {}
    return jsonify(ok=True, started=True, targetUrl=target_url,
                   deadline=float(cur.get("task_deadline", 0) or 0) if c.get("mode") == "count" else 0,
                   now=time.time(),
                   message="Task opened. Return to this Mini App and verify when finished.")


@app.post("/api/miniapp/tasks/<cid_s>/claim")
def miniapp_claim_task(cid_s):
    """Verify and claim from the Mini App using the existing task engine and Telegram checks."""
    u, err = miniapp_identity()
    if err:
        return err
    uid, lang = int(u["_id"]), lang_of(u)
    try:
        cid = ObjectId(cid_s)
    except (InvalidId, TypeError):
        return jsonify(error="invalid_id"), 400

    c = db.campaigns.find_one({"_id": cid})
    if not c:
        return jsonify(error="task_unavailable"), 409
    prior = db.completions.find_one({"uid": uid, "cid": cid}) or {}
    if prior:
        if prior.get("status") == "count_pending":
            left = max(1.0, float(prior.get("claim_expires", 0) or 0) - time.time())
            return jsonify(ok=True, status="pending", waitSec=round(left, 1), message="Reaction count is still being verified."), 202
        return jsonify(error="already_done"), 409
    if c.get("status") != "active" or int(c.get("remaining", 0) or 0) < 1:
        return jsonify(error="task_unavailable"), 409
    if is_legacy(c):
        return jsonify(error="task_unavailable"), 409
    if c.get("owner") == uid:
        return jsonify(error="own_task"), 403
    if int(u.get("strikes", 0) or 0) >= STRIKE_LIMIT:
        return jsonify(error="account_restricted"), 403
    if campaign_needs_admin(c):
        if c.get("admin_paused"):
            return jsonify(error="task_paused"), 409
        admin_status = bot_admin_status(c.get("chat_id"))
        if admin_status is None:
            return jsonify(error="admin_check_unavailable"), 503
        if not admin_status:
            pause_for_admin_loss(c)
            return jsonify(error="task_paused"), 409

    session_id = f"{uid}:{cid}"
    ses = db.sessions.find_one({"_id": session_id})
    if not ses:
        return jsonify(error="open_task_first"), 409

    is_count = c.get("type") == "react" and c.get("mode") == "count"
    if c.get("type") == "join":
        check = tg("getChatMember", chat_id=c["chat_id"], user_id=uid)
        if not check.get("ok") or not isinstance(check.get("result"), dict):
            return jsonify(error="membership_check_unavailable"), 503
        if not member_ok(check["result"]):
            return jsonify(error="not_member"), 409
    elif c.get("type") == "react" and c.get("mode") == "auto":
        reaction = db.reacts.find_one({"_id": f"{c['chat_id']}:{c['mid']}:{uid}"})
        if not (reaction and reaction.get("on")):
            return jsonify(error="not_reacted"), 409
    elif is_count:
        now = time.time()
        window_min = float(c.get("window_min", 5))
        started = float(ses.get("task_started", float(ses.get("t", now)) - window_min * 60))
        deadline = float(ses.get("task_deadline", now))
        if now > deadline:
            return jsonify(error="reaction_window_expired"), 409
        if ses.get("baseline_total") is None or not ses.get("post_key"):
            return jsonify(error="reaction_data_unavailable"), 409
        extra = {"post_key": ses["post_key"], "baseline_total": int(ses["baseline_total"]),
                 "baseline_at": float(ses.get("baseline_at", 0)), "task_started": started,
                 "task_deadline": now + CLAIM_WAIT_SEC, "claim_expires": now + CLAIM_WAIT_SEC,
                 "day_key": f"d:{uid}:{day()}"}
        code, comp = grant(uid, c, "count_pending", extra=extra)
        if code != "ok":
            return jsonify(error=code, message=claim_alert(lang, code, uid)), 409
        if consume_credit_for_claim(comp):
            fresh = db.users.find_one({"_id": uid}) or u
            payload = miniapp_dashboard_data(fresh)
            return jsonify(ok=True, status="paid", reward=int(c.get("reward", 0) or 0), **payload)
        return jsonify(ok=True, status="pending", waitSec=CLAIM_WAIT_SEC,
                       message=("در انتظار تأیید افزایش واکنش‌ها" if lang == "fa" else "Waiting for reaction-count verification.")), 202

    code, comp = grant(uid, c, "pending")
    if code != "ok":
        return jsonify(error=code, message=claim_alert(lang, code, uid)), 409
    settle_instantly(comp, **({"verified_at": time.time(), "due": time.time()} if c.get("type") == "view" else {}))
    fresh = db.users.find_one({"_id": uid}) or u
    payload = miniapp_dashboard_data(fresh)
    return jsonify(ok=True, status="paid", reward=int(c.get("reward", 0) or 0), **payload)


@app.get("/api/miniapp/tasks/<cid_s>/claim-status")
def miniapp_claim_status(cid_s):
    """Result of a count-based claim: pending | paid | failed (a failed claim is closed here at its deadline)."""
    u, err = miniapp_identity()
    if err:
        return err
    uid = int(u["_id"])
    try:
        cid = ObjectId(cid_s)
    except (InvalidId, TypeError):
        return jsonify(error="invalid_id"), 400
    comp = db.completions.find_one({"uid": uid, "cid": cid})
    if comp and comp.get("status") == "count_pending" and time.time() >= float(comp.get("claim_expires", 0) or 0):
        fail_count_claim(comp, "r_no_increase")                         # atomic; if it was just paid this does nothing
        comp = db.completions.find_one({"uid": uid, "cid": cid})
    if not comp:
        return jsonify(ok=True, status="failed")
    if comp.get("status") == "count_pending":
        return jsonify(ok=True, status="pending", left=max(0.0, float(comp.get("claim_expires", 0) or 0) - time.time()))
    fresh = db.users.find_one({"_id": uid}) or u
    return jsonify(ok=True, status="paid", reward=int(comp.get("reward", 0) or 0), **miniapp_dashboard_data(fresh))


@app.get("/api/miniapp/campaigns")
def miniapp_campaigns():
    u, err = miniapp_identity()
    if err:
        return err
    uid, lang = int(u["_id"]), lang_of(u)
    cs = list(db.campaigns.find({"owner": uid}, sort=[("created", -1)], limit=30))
    expire_drafts()
    drafts = []
    for dr in db.campaign_drafts.find({"owner": uid, "$or": [{"status": {"$in": ["waiting", "activating"]}},
                                                              {"status": {"$in": ["failed", "expired"]}, "finished": {"$gt": time.time() - 86400}}]},
                                      sort=[("created", -1)], limit=10):
        waiting = dr["status"] in ("waiting", "activating")
        drafts.append({"id": "d-" + str(dr["_id"]), "title": dr.get("title") or dr.get("uname") or "", "type": "react",
                       "typeLabel": miniapp_type_name("react", lang), "target": int(dr["quantity"]), "remaining": int(dr["quantity"]),
                       "done": 0, "progress": 0, "reward": TYPES["react"]["reward"], "cost": TYPES["react"]["cost"],
                       "status": "preparing" if waiting else "failed", "reason": dr.get("error", ""), "pending": 0,
                       "created": int(dr.get("created", 0)), "postUrl": "", "targetUrl": dr.get("link", ""), "canStop": waiting})
    return jsonify(ok=True, campaigns=drafts + [miniapp_campaign_payload(c, uid, lang, True) for c in cs])


@app.post("/api/miniapp/campaigns")
def miniapp_create_campaign():
    u, err = miniapp_identity()
    if err:
        return err
    return make_campaign(u, request.get_json(silent=True) or {})


def make_campaign(u, body, activating=False):
    """Validate, charge and publish a campaign. Channel-reaction orders whose post counter is not fresh yet become a
    'preparing' draft (nothing is charged) that activates by itself when Telegram delivers the count."""
    uid, lang = int(u["_id"]), lang_of(u)
    typ = str(body.get("type", "")).lower().strip()
    link = str(body.get("link", "")).strip()
    raw_qty = body.get("quantity", 0)
    try:
        if isinstance(raw_qty, bool) or (isinstance(raw_qty, float) and not raw_qty.is_integer()):
            raise ValueError("quantity must be an integer")
        qty = int(raw_qty)
    except (TypeError, ValueError, OverflowError):
        return jsonify(error="quantity", message="Enter a valid whole-number quantity."), 400
    if typ not in TYPES:
        return jsonify(error="type", message="Choose a supported task type."), 400
    if len(link) > 2048 or not link:
        return jsonify(error="link", message="Enter a valid Telegram link."), 400
    if db.campaigns.count_documents({"owner": uid, "status": "active"}) >= MAX_ACTIVE:
        return jsonify(error="max_active", message=f"You can have up to {MAX_ACTIVE} active campaigns."), 409
    if u.get("strikes", 0) >= STRIKE_LIMIT:
        return jsonify(error="restricted", message="Your account cannot create campaigns right now."), 403
    fresh_user = db.users.find_one({"_id": uid}) or {}
    max_qty = min(MAX_QTY, int(fresh_user.get("points", 0) or 0) // TYPES[typ]["cost"])
    if qty < 1 or qty > max_qty:
        return jsonify(error="quantity_range", message=f"Quantity must be between 1 and {max_qty}."), 400

    if typ == "join":
        m = CHAN_RE.match(link)
        uname, post_id = (m[1], None) if m else (None, None)
    else:
        m = POST_RE.search(link)
        uname, post_id = (m[1], int(m[2])) if m else (None, None)
    if not uname:
        return jsonify(error="link_format", message=("For membership, enter a channel link. For reactions/views, enter a specific post link.")), 400
    ch = resolve_chat(uname)
    if not ch:
        return jsonify(error="chat_not_found", message="Telegram could not resolve this channel or post."), 400
    d = {"type": typ, "uname": ch.get("username") or uname, "chat_id": ch["id"],
         "title": (ch.get("title") or uname)[:60], "mid": post_id, "mode": None}
    snap = None
    if typ == "join":
        if not bot_is_admin(ch["id"]):
            return jsonify(error="bot_admin_required", message="The bot must be an administrator in the destination channel."), 409
    elif typ == "react":
        if ch["type"] in ("group", "supergroup") and bot_is_admin(ch["id"]):
            d["mode"] = "auto"
        elif ch["type"] == "channel":
            if not bot_is_admin(ch["id"]):
                return jsonify(error="bot_admin_required", message="The bot must be an administrator in the destination channel."), 409
            d["mode"] = "count"
            key = post_key(d["chat_id"], d["mid"])
            db.reaction_watch.update_one({"_id": key}, {
                "$set": {"chat_id": d["chat_id"], "mid": d["mid"], "uname": d["uname"],
                         "title": d["title"], "owner": uid, "registered_at": time.time()},
                "$addToSet": {"owners": uid}}, upsert=True)
            snap = fresh_reaction_snapshot(d["chat_id"], d["mid"])
            if not snap:
                if activating:
                    return jsonify(error="baseline_pending", message="The reaction counter is not ready yet."), 409
                nudge_reaction(d["chat_id"], d["mid"])          # makes Telegram send a fresh count within seconds
                return queue_reaction_draft(uid, link, qty, body, d, key)
        else:
            return jsonify(error="reaction_destination", message="Use a group or channel post that the bot can inspect."), 400
    total_cost = qty * TYPES[typ]["cost"]
    admin_required = needs_admin_mode(typ, d.get("mode"))
    if admin_required:
        status = bot_admin_status(d["chat_id"])
        if status is None:
            return jsonify(error="admin_check_unavailable", message="Could not verify bot permissions. Try again shortly."), 503
        if not status:
            return jsonify(error="bot_admin_required", message="The bot must be an administrator in the destination channel."), 409
    if not spend(uid, total_cost, "campaign", d["uname"]):
        return jsonify(error="insufficient_points", message="Your point balance changed. Refresh and try again."), 409

    campaign = {"owner": uid, "type": typ, "chat_id": d["chat_id"], "uname": d["uname"], "title": d["title"],
                "mid": d.get("mid"), "mode": d.get("mode"), "target": qty, "remaining": qty,
                "cost": TYPES[typ]["cost"], "reward": TYPES[typ]["reward"], "status": "active",
                "created": time.time(), "admin_required": admin_required, "admin_paused": False,
                "admin_checked_at": time.time() if admin_required else None, "desc": clean_desc(body.get("desc"))}
    if typ == "react" and d.get("mode") == "count":
        try:
            requested_window = float(body.get("windowMin", 1))
        except (TypeError, ValueError):
            requested_window = 1.0
        window_min = requested_window if requested_window in (0.25, 1.0) else 1.0
        campaign.update(window_min=window_min,
                        base_count=int(snap.get("total", 0)),
                        base_updated_at=float(snap.get("updated_at", time.time())),
                        post_key=post_key(d["chat_id"], d["mid"]))
    campaign["_id"] = db.campaigns.insert_one(campaign).inserted_id
    if not publish_campaign(campaign):
        db.campaigns.update_one({"_id": campaign["_id"], "status": "active"}, {"$set": {"status": "cancelled"}})
        add_points(uid, total_cost, "refund", campaign["_id"])
        return jsonify(error="publish_failed", message="The campaign could not be published. The points were refunded."), 503
    if typ == "join":
        db.users.update_one({"_id": uid}, {"$set": {"last_join": d["uname"]}})
    db.users.update_one({"_id": uid}, {"$inc": {"campaigns_made": 1}})
    try:
        check_achievements(uid)
    except Exception:
        log.exception("Mini App campaign achievement update")
    return jsonify(ok=True, campaign=miniapp_campaign_payload(db.campaigns.find_one({"_id": campaign["_id"]}), uid, lang, True)), 201


@app.post("/api/miniapp/campaigns/<cid_s>/stop")
def miniapp_stop_campaign(cid_s):
    u, err = miniapp_identity()
    if err:
        return err
    uid = int(u["_id"])
    if cid_s.startswith("d-"):
        try:
            did = ObjectId(cid_s[2:])
        except (InvalidId, TypeError):
            return jsonify(error="invalid_id"), 400
        if not db.campaign_drafts.find_one_and_update({"_id": did, "owner": uid, "status": "waiting"},
                                                      {"$set": {"status": "cancelled", "finished": time.time()}}):
            return jsonify(error="not_active"), 409
        return jsonify(ok=True, refunded=0)
    try:
        cid = ObjectId(cid_s)
    except (InvalidId, TypeError):
        return jsonify(error="invalid_id", message="Invalid campaign ID."), 400
    c = db.campaigns.find_one_and_update({"_id": cid, "owner": uid, "status": "active"},
                                         {"$set": {"status": "cancelled"}})
    if not c:
        return jsonify(error="not_active", message="This campaign is not active."), 409
    refund = int(c.get("remaining", 0) or 0) * int(c.get("cost", 0) or 0)
    if refund:
        add_points(uid, refund, "refund", cid)
    refresh_campaign_listing(cid)
    return jsonify(ok=True, refunded=refund, message="Campaign stopped and unused points refunded.")


@app.patch("/api/miniapp/profile")
def miniapp_update_profile():
    u, err = miniapp_identity()
    if err:
        return err
    uid = int(u["_id"])
    body = request.get_json(silent=True) or {}
    update = {}
    lang = body.get("language")
    if lang is not None:
        if lang not in ("en", "fa"):
            return jsonify(error="language", message="Language must be en or fa."), 400
        update["lang"] = lang
    if "remindersOff" in body:
        update["remind_off"] = bool(body.get("remindersOff"))
    if not update:
        return jsonify(error="empty", message="No valid profile updates were supplied."), 400
    db.users.update_one({"_id": uid}, {"$set": update})
    fresh = db.users.find_one({"_id": uid}) or u
    return jsonify(ok=True, **miniapp_dashboard_data(fresh))