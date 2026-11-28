# -*- coding: utf-8 -*-
# 04-tasks-reaction-count.py — تأیید واکنش کانال بر اساس شمارش
# ویرایش این فایل وقتی: تأیید شمارشی ریکشن کانال
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

# ═════════════════════════════ Channel reaction verification (count-based) ═════════════════════════════
def accept_count_claim(comp):
    """Assign one unit of count increase to one claim inside its time window and pay immediately."""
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


def window_kb(lang):
    return [[B(tb(lang, "b_win2"), "rw:15", "primary"), B(tb(lang, "b_win5"), "rw:60", "primary")],
            [B(tb(lang, "b_cancel"), "home", "danger")]]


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
