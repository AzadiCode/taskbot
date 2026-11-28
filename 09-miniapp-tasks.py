# -*- coding: utf-8 -*-
# 09-miniapp-tasks.py — API مینی‌اپ: داشبورد و تسک‌ها
# ویرایش این فایل وقتی: تسک‌ها در مینی‌اپ
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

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
    return send_from_directory(os.path.dirname(os.path.abspath(__file__)), "miniapp.html")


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
