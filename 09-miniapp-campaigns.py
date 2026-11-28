# -*- coding: utf-8 -*-
# 09-miniapp-campaigns.py — API مینی‌اپ: سفارش‌ها
# ویرایش این فایل وقتی: سفارش‌ها در مینی‌اپ
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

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
