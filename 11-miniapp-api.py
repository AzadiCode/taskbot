# -*- coding: utf-8 -*-
"""اعتبارسنجی initData مینی‌اپ (HMAC)، payload داشبورد/کمپین و routeهای پایه‌ی /api/miniapp/*.
پاسخ JSON عوض نشود — مینی‌اپ به آن وابسته است.
Mini-app initData validation (HMAC), dashboard/campaign payloads and the basic /api/miniapp/* routes."""

from flask import jsonify, request, send_from_directory
from urllib.parse import parse_qsl
import hashlib
import hmac
import json
import os
import re
import time
from bot_core_config import ADMINS, BOT_TOKEN, TASKS_CHANNEL
from bot_core_app import app, log
from bot_core_db import day, db
from bot_core_tg import _me, link_of, tasks_channel_url
from bot_text_i18n import lang_of, short, tn
from bot_ui_screens import clean_desc, ctitle
from bot_users_accounts import ensure_user
from bot_campaigns_listing import campaign_needs_admin, is_legacy
from bot_tasks_claims import fresh_reaction_snapshot, post_url_of, required_channel_member
from bot_tasks_reactions import nudge_reaction, touch_post_active
from bot_growth_core import level_index, utc_date


# ═════════════════════════════ Telegram Mini App API ═════════════════════════════
# The Mini App is an additional client over the same business logic and MongoDB.
# It never writes balances or completion records directly from JavaScript.
WEBAPP_INITDATA_MAX_AGE = int(os.environ.get("WEBAPP_INITDATA_MAX_AGE", "86400"))


def validate_webapp_init_data(raw):
    """Validate Telegram WebApp initData using the bot-token HMAC scheme."""
    if not raw or len(raw) > 16384:
        return None
    try:
        pairs = parse_qsl(raw, keep_blank_values=True, strict_parsing=True)
        data = dict(pairs)
        supplied_hash = data.pop("hash", "")
        if not supplied_hash or not re.fullmatch(r"[a-fA-F0-9]{64}", supplied_hash):
            return None
        data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))
        secret_key = hmac.new(b"WebAppData", BOT_TOKEN.encode("utf-8"), hashlib.sha256).digest()
        expected = hmac.new(secret_key, data_check_string.encode("utf-8"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, supplied_hash.lower()):
            return None
        auth_date = int(data.get("auth_date", "0"))
        now = int(time.time())
        if auth_date <= 0 or auth_date > now + 30 or now - auth_date > WEBAPP_INITDATA_MAX_AGE:
            return None
        user = json.loads(data.get("user", "{}"))
        if not isinstance(user, dict) or not isinstance(user.get("id"), int):
            return None
        return user
    except (ValueError, TypeError, json.JSONDecodeError):
        return None


def miniapp_identity():
    """Return the verified and upserted user document, or a JSON error response."""
    raw = request.headers.get("X-Telegram-Init-Data", "")
    tg_user = validate_webapp_init_data(raw)
    if not tg_user:
        return None, (jsonify(error="auth_required", message="Open this Mini App inside Telegram to authenticate."), 401)
    user = ensure_user(tg_user)
    if user.get("banned") and int(user.get("_id", 0)) not in ADMINS:
        return None, (jsonify(error="forbidden", message="This account is disabled."), 403)
    try:                                              # mini-app activity counts as "online" (write at most every 20s)
        nowt = time.time()
        if nowt - float(user.get("last_seen", 0) or 0) > 20:
            db.users.update_one({"_id": int(user["_id"])}, {"$set": {"last_seen": nowt, "last_action": "miniapp"}})
    except Exception:
        log.exception("miniapp last_seen")
    return user, None


def miniapp_type_name(typ, lang):
    try:
        return tn(lang, typ)
    except Exception:
        return {"join": "Membership" if lang != "fa" else "عضویت",
                "react": "Reaction" if lang != "fa" else "واکنش",
                "view": "View" if lang != "fa" else "بازدید"}.get(typ, str(typ))



def miniapp_campaign_payload(c, uid, lang, include_actions=False):
    target = max(1, int(c.get("target", 1) or 1))
    remaining = max(0, int(c.get("remaining", 0) or 0))
    if c.get("type") == "react" and c.get("mode") == "count":
        done = db.completions.count_documents({"cid": c["_id"], "status": "paid"})
        pending = db.completions.count_documents({"cid": c["_id"], "status": "count_pending"})
    else:
        done = max(0, target - remaining)
        pending = db.completions.count_documents({"cid": c["_id"], "status": {"$in": ["pending", "settling"]}}) if include_actions else 0
    state = "active" if c.get("status") == "active" and remaining > 0 else ("cancelled" if c.get("status") == "cancelled" else "completed")
    if c.get("admin_paused") and campaign_needs_admin(c):
        state = "paused"
    out = {
        "id": str(c.get("_id")), "title": ctitle(c), "desc": clean_desc(c.get("desc")), "type": c.get("type"),
        "typeLabel": miniapp_type_name(c.get("type"), lang), "target": target,
        "remaining": remaining, "done": min(done, target), "progress": min(100, round(done * 100 / target)),
        "reward": int(c.get("reward", 0) or 0), "cost": int(c.get("cost", 0) or 0),
        "status": state, "pending": pending, "created": int(c.get("created", 0) or 0),
        "postUrl": post_url_of(c), "targetUrl": link_of(c),
    }
    if include_actions:
        out["canStop"] = c.get("status") == "active" and remaining > 0
    return out


def miniapp_dashboard_data(u):
    uid = int(u["_id"])
    lang = lang_of(u)
    active_campaigns = db.campaigns.count_documents({"owner": uid, "status": "active"})
    completed_tasks = db.completions.count_documents({"uid": uid, "status": "paid"})
    available = 0
    q = {"status": "active", "remaining": {"$gt": 0}, "admin_paused": {"$ne": True},
         "listing_message_id": {"$exists": True, "$ne": None}}
    for c in db.campaigns.find(q).sort("listed_at", -1).limit(100):
        if is_legacy(c) or c.get("owner") == uid:
            continue
        if campaign_needs_admin(c) and c.get("admin_paused"):
            continue
        if not db.completions.find_one({"uid": uid, "cid": c["_id"]}):
            available += 1
    return {
        "user": {"id": uid, "name": short(u.get("name") or "", 40), "username": u.get("username") or "",
                  "language": lang, "points": int(u.get("points", 0) or 0), "hold": int(u.get("hold", 0) or 0),
                  "earned": int(u.get("earned", 0) or 0), "strikes": int(u.get("strikes", 0) or 0),
                  "referrals": int(u.get("ref_count", 0) or 0), "remindersOff": bool(u.get("remind_off")),
                  "doneTasks": int(u.get("done_tasks", completed_tasks) or 0), "level": level_index(u.get("done_tasks", completed_tasks)),
                  "streak": int(u.get("streak", 0) or 0) if u.get("daily_last") in (day(), utc_date(-1)) else 0,
                  "giftReady": u.get("daily_last") != day()},
        "stats": {"availableTasks": available, "activeCampaigns": active_campaigns,
                  "completedTasks": completed_tasks},
        "tasksChannelUrl": tasks_channel_url(),
        "botUsername": _me.get("username", ""),
    }


@app.get("/miniapp")
def miniapp_index():
    # Keep the HTML beside taskbot.py in the same Render service.
    return send_from_directory(os.path.dirname(os.path.abspath(__file__)), "11-web-miniapp.html")


@app.post("/api/miniapp/auth")
def miniapp_auth():
    u, err = miniapp_identity()
    if err:
        return err
    return jsonify(ok=True, **miniapp_dashboard_data(u))


@app.get("/api/miniapp/dashboard")
def miniapp_dashboard():
    u, err = miniapp_identity()
    if err:
        return err
    return jsonify(ok=True, **miniapp_dashboard_data(u))


@app.get("/api/miniapp/tasks")
def miniapp_tasks():
    u, err = miniapp_identity()
    if err:
        return err
    uid, lang = int(u["_id"]), lang_of(u)
    # Preserve the existing task-channel membership gate before exposing actionable tasks.
    if TASKS_CHANNEL:
        member = required_channel_member(uid)
        if member is None:
            return jsonify(ok=True, tasks=[], membershipCheckUnavailable=True, channelRequired=False)
        if not member:
            return jsonify(ok=True, tasks=[], membershipCheckUnavailable=False, channelRequired=True)
    q = {"status": "active", "remaining": {"$gt": 0}, "admin_paused": {"$ne": True},
         "listing_message_id": {"$exists": True, "$ne": None}}
    out = []
    for c in db.campaigns.find(q).sort("listed_at", -1).limit(100):
        if is_legacy(c) or c.get("owner") == uid:
            continue
        if campaign_needs_admin(c) and c.get("admin_paused"):
            continue
        completion = db.completions.find_one({"uid": uid, "cid": c["_id"]})
        if completion and completion.get("status") == "paid":
            continue
        # The task card opens the actual destination directly. It never deep-links to /start.
        target_url = link_of(c)
        if not target_url:
            continue
        status = completion.get("status") if completion else ""
        is_count = c.get("type") == "react" and c.get("mode") == "count"
        ses = db.sessions.find_one({"_id": f"{uid}:{c['_id']}"})
        deadline = float(ses.get("task_deadline", 0) or 0) if (ses and is_count) else 0.0
        live = bool(ses) and (not is_count or time.time() <= deadline)
        # A count-based reaction task can only start while the post counter is fresh (same rule as the bot).
        ready = True if (live or status) or not is_count else bool(fresh_reaction_snapshot(c.get("chat_id"), c.get("mid")))
        if is_count and not ready:
            nudge_reaction(c.get("chat_id"), c.get("mid"))          # refresh the counter so the task becomes available
        if is_count:
            touch_post_active(c.get("chat_id"), c.get("mid"))       # someone is looking at this task: keep its counter fresh
        out.append({"id": str(c["_id"]), "title": ctitle(c), "desc": clean_desc(c.get("desc")), "type": c.get("type"),
                    "typeLabel": miniapp_type_name(c.get("type"), lang), "reward": int(c.get("reward", 0) or 0),
                    "remaining": int(c.get("remaining", 0) or 0), "targetUrl": target_url,
                    "postUrl": post_url_of(c), "started": live,
                    "completionStatus": status, "mode": c.get("mode") or "",
                    "windowMin": float(c.get("window_min", 0) or 0),
                    "deadline": deadline if live else 0, "ready": ready})
        if len(out) >= 60:
            break
    # Keep count-based reactions visible while their aggregate reaction increment is still pending.
    known_ids = {item["id"] for item in out}
    for comp in db.completions.find({"uid": uid, "status": "count_pending"}).sort("t", -1).limit(20):
        cid = comp.get("cid")
        if not cid or str(cid) in known_ids:
            continue
        c = db.campaigns.find_one({"_id": cid})
        if not c or is_legacy(c) or c.get("owner") == uid:
            continue
        target_url = link_of(c)
        if not target_url:
            continue
        out.insert(0, {"id": str(cid), "title": ctitle(c), "desc": clean_desc(c.get("desc")), "type": c.get("type"),
                       "typeLabel": miniapp_type_name(c.get("type"), lang),
                       "reward": int(comp.get("reward", c.get("reward", 0)) or 0),
                       "remaining": max(0, int(c.get("remaining", 0) or 0)), "targetUrl": target_url,
                       "postUrl": post_url_of(c), "started": True, "completionStatus": "count_pending",
                       "mode": c.get("mode") or "", "windowMin": float(c.get("window_min", 0) or 0),
                       "deadline": 0, "ready": True})
        known_ids.add(str(cid))
    return jsonify(ok=True, tasks=out[:60], now=time.time())