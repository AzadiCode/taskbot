# -*- coding: utf-8 -*-
# 04-tasks-reaction-live.py — پایش زنده‌ی ریکشن پست‌ها، nudge، پیش‌نویس‌ها
# ویرایش این فایل وقتی: ریکشن بدون انتظار، پایش
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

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
