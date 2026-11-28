# -*- coding: utf-8 -*-
# 05-campaigns-create.py — مراحل ثبت سفارش (کمپین): نوع ← ادمین ← لینک ← تعداد ← تأیید
# ویرایش این فایل وقتی: هر تغییری در جریان ثبت سفارش
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

# ═════════════════════════════ Create campaign (multi-step) ═════════════════════════════
POST_RE = re.compile(r"(?:https?://)?(?:t\.me|telegram\.me)/([A-Za-z][A-Za-z0-9_]{3,31})/(\d+)", re.I)


CHAN_RE = re.compile(r"^(?:https?://)?(?:(?:t\.me|telegram\.me)/)?@?([A-Za-z][A-Za-z0-9_]{3,31})/?$", re.I)


FA_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")   # accept Persian/Arabic digits as input


def needs_admin_mode(typ, mode):
    return typ == "join" or (typ == "react" and mode == "auto")


def start_new(cq, lang, chat, mid):
    ans(cq)
    rows = [[B(tb(lang, "type_btn", name=tn(lang, k), cost=v["cost"]), f"nt:{k}")] for k, v in TYPES.items()]
    view(chat, mid, t(lang, "new"), rows + [[B(tb(lang, "b_back"), "campaigns")]])


def send_order_screen(chat, lang):
    """Deep link from the channel cards: open the order screen (type selection) directly in the bot."""
    rows = [[B(tb(lang, "type_btn", name=tn(lang, k), cost=v["cost"]), f"nt:{k}")] for k, v in TYPES.items()]
    rows.append([W(tb(lang, "b_app"), miniapp_url(), "primary")])
    rows.append([B(tb(lang, "b_menu"), "home")])
    return send(chat, t(lang, "new"), rows)


def pick_type(cq, uid, lang, chat, mid, typ):
    if typ not in TYPES:
        return ans(cq)
    if db.campaigns.count_documents({"owner": uid, "status": "active"}) >= MAX_ACTIVE:
        return ans(cq, tb(lang, "a_max_active", n=MAX_ACTIVE), True)
    ans(cq)
    set_state(uid, "link", {"type": typ})
    bot = _me.get("username", "")
    if needs_admin_mode(typ, "auto"):          # join / react: ONE screen = add-the-bot buttons + "send the link" prompt
        return view(chat, mid, t(lang, "prompt_join" if typ == "join" else "prompt_react", bot=bot), [
            [U(tb(lang, "b_add_channel"), f"https://t.me/{bot}?startchannel=true&admin=invite_users", "primary"),
             U(tb(lang, "b_add_group"), f"https://t.me/{bot}?startgroup=true&admin=invite_users")],
            [B(tb(lang, "b_cancel"), "campaigns", "danger")]])
    view(chat, mid, t(lang, "prompt_post", bot=bot), cancel_kb(lang))


def skip_desc(cq, uid, lang, chat, mid):
    st = db.states.find_one({"_id": uid})
    if not st or st.get("step") != "desc":
        ans(cq, tb(lang, "a_step_expired"), True)
        return view(chat, mid, t(lang, "e_restart"), main_kb(lang, uid))
    d = st.get("d", {})
    d["desc"], d["desc_done"] = "", True
    set_state(uid, "qty", d)
    ans(cq)
    view(chat, mid, t(lang, "ask_desc_skipped"))
    return ask_qty(uid, lang, d, TYPES[d["type"]]["cost"])


def after_admin_step(cq, uid, lang, chat, mid, typ):
    st = db.states.find_one({"_id": uid})
    if typ not in TYPES or not st or st.get("step") != "link" or (st.get("d") or {}).get("type") != typ:
        ans(cq, tb(lang, "a_step_expired"), True)
        return view(chat, mid, t(lang, "e_restart"), main_kb(lang, uid))
    ans(cq)
    view(chat, mid, t(lang, "prompt_join" if typ == "join" else "prompt_react", bot=_me.get("username", "")), cancel_kb(lang))


def ask_qty(chat, lang, d, cost):
    # (the optional short-description step was removed from the bot flow to keep ordering at 3 steps; the Mini App still has it)
    u = db.users.find_one({"_id": chat}) or {}
    mx = min(MAX_QTY, u.get("points", 0) // cost)
    if mx < 1:
        return send(chat, t(lang, "qty_insufficient", points=u.get("points", 0), cost=cost),
                    [[B(tb(lang, "b_earn"), "earn", "primary")], [B(tb(lang, "b_ref"), "ref", "success")]])
    opts = list(dict.fromkeys([n for n in (10, 25, 50) if n < mx] + [mx]))
    quick = [B(tb(lang, "b_max", n=n) if n == mx else str(n), f"q:{n}", "primary" if n == mx else None) for n in opts]
    send(chat, t(lang, "qty_prompt", max=mx, points=u.get("points", 0), cost=cost), [quick] + cancel_kb(lang))
    return True


def on_state_text(uid, chat, text, st, lang):
    if time.time() - st.get("t", 0) > 3600:
        db.states.delete_one({"_id": uid})
        return send(chat, t(lang, "e_expired"), main_kb(lang, uid))
    step, d = st["step"], st.get("d", {})
    typ = d.get("type")
    cost = TYPES[typ]["cost"] if typ else 0

    if step == "link":
        if typ == "join":
            m = CHAN_RE.match(text.strip())
            uname, post_id = (m[1], None) if m else (None, None)
        else:
            m = POST_RE.search(text)
            uname, post_id = (m[1], int(m[2])) if m else (None, None)
        if not uname:
            return send(chat, t(lang, "err_link_join" if typ == "join" else "err_link_post"), cancel_kb(lang))
        ch = resolve_chat(uname)
        if not ch:
            return send(chat, t(lang, "err_not_found"), cancel_kb(lang))
        d.update(uname=ch.get("username") or uname, chat_id=ch["id"], title=(ch.get("title") or uname)[:60],
                 mid=post_id, mode=None)
        bot_name = _me.get("username", "")
        if typ == "join" and not bot_is_admin(ch["id"]):
            return send(chat, t(lang, "err_not_admin", bot=bot_name, title=d["title"]), cancel_kb(lang))
        if typ == "react":
            if ch["type"] in ("group", "supergroup") and bot_is_admin(ch["id"]):
                d["mode"] = "auto"
            elif ch["type"] == "channel":
                if not bot_is_admin(ch["id"]):
                    return send(chat, t(lang, "err_count_admin", title=d["title"]), cancel_kb(lang))
                d["mode"] = "count"
                key = post_key(d["chat_id"], d["mid"])
                db.reaction_watch.update_one({"_id": key}, {
                    "$set": {"chat_id": d["chat_id"], "mid": d["mid"], "uname": d["uname"], "title": d["title"],
                             "owner": uid, "registered_at": time.time()},
                    "$addToSet": {"owners": uid}}, upsert=True)
                snap = fresh_reaction_snapshot(d["chat_id"], d["mid"])
                if not snap:
                    nudge_reaction(d["chat_id"], d["mid"])
                    db.reaction_watch.update_one({"_id": key}, {"$set": {"calibrating_owner": uid,
                                                                          "calibrating_at": time.time()}})
                    set_state(uid, "count_baseline", d)
                    return send(chat, t(lang, "baseline_wait"), cancel_kb(lang))
                set_state(uid, "window", d)
                return send(chat, t(lang, "window_ready", total=snap.get("total", 0)), window_kb(lang))
            else:
                return send(chat, t(lang, "err_react_dest"), cancel_kb(lang))
        set_state(uid, "qty", d)
        return ask_qty(uid, lang, d, cost)

    if step == "desc":
        d["desc"], d["desc_done"] = clean_desc(text), True
        set_state(uid, "qty", d)
        return ask_qty(uid, lang, d, cost)

    if step == "count_baseline":
        return send(chat, t(lang, "baseline_pending"), cancel_kb(lang))
    if step == "window":
        return send(chat, t(lang, "window_hint"), window_kb(lang))

    if step == "qty":
        try:
            q = int(text.translate(FA_DIGITS).strip())
        except ValueError:
            return send(chat, t(lang, "qty_nan"))
        u = db.users.find_one({"_id": uid}) or {}
        mx = min(MAX_QTY, u.get("points", 0) // cost)
        if not 1 <= q <= mx:
            return send(chat, t(lang, "qty_range", max=mx))
        d["qty"] = q
        set_state(uid, "confirm", d)
        if typ == "join":
            how = tb(lang, "how_join")
        elif typ == "view":
            how = tb(lang, "how_view")
        elif d.get("mode") == "auto":
            how = tb(lang, "how_react_auto")
        else:
            how = tb(lang, "how_react_count", window=fmt_win(lang, d.get("window_min", 1)))
        admin_note = t(lang, "summary_admin") if needs_admin_mode(typ, d.get("mode")) else H("")
        return send(chat, t(lang, "summary", type=K("tn_" + typ), title=d["title"], qty=q, total=q * cost,
                            how=how, admin_note=admin_note),
                    [[B(tb(lang, "b_confirm", cost=q * cost), "ok", "success")],
                     [B(tb(lang, "b_cancel"), "home", "danger")]])
    send(chat, t(lang, "e_continue_menu"), main_kb(lang, uid))


def choose_reaction_window(cq, uid, lang, chat, mid, value):
    st = db.states.find_one({"_id": uid})
    if not st or st.get("step") != "window":
        ans(cq, tb(lang, "a_step_expired"), True)
        return view(chat, mid, t(lang, "e_restart"), main_kb(lang, uid))
    try:
        window_sec = int(value)
    except (TypeError, ValueError):
        return ans(cq, tb(lang, "a_window_bad"), True)
    if window_sec not in (15, 60):
        return ans(cq, tb(lang, "a_window_only"), True)
    window_min = window_sec / 60.0
    d = st.get("d", {})
    if not fresh_reaction_snapshot(d.get("chat_id"), d.get("mid")):
        ans(cq, tb(lang, "a_count_stale"), True)
        return view(chat, mid, t(lang, "baseline_need_action"), cancel_kb(lang))
    d["window_min"] = window_min
    set_state(uid, "qty", d)
    ans(cq, tb(lang, "a_window_set", window=fmt_win(lang, window_min)))
    return ask_qty(uid, lang, d, TYPES[d["type"]]["cost"])


def confirm_new(cq, uid, lang, chat, mid):
    st = db.states.find_one({"_id": uid})
    if not st or st.get("step") != "confirm":
        ans(cq, tb(lang, "a_step_expired"), True)
        return view(chat, mid, t(lang, "e_restart"), main_kb(lang, uid))
    d, typ = st["d"], st["d"]["type"]
    cfg = TYPES[typ]
    snap = None
    if typ == "react" and d.get("mode") == "count":
        snap = fresh_reaction_snapshot(d.get("chat_id"), d.get("mid"))
        if not snap:
            ans(cq, tb(lang, "a_baseline_stale"), True)
            db.states.delete_one({"_id": uid})
            return view(chat, mid, t(lang, "baseline_restart"), main_kb(lang, uid))
    if db.campaigns.count_documents({"owner": uid, "status": "active"}) >= MAX_ACTIVE:
        return ans(cq, tb(lang, "a_max_active", n=MAX_ACTIVE), True)
    # Final access check right before charging; an API error is never treated as approval.
    admin_required = needs_admin_mode(typ, d.get("mode"))
    if admin_required:
        status = bot_admin_status(d.get("chat_id"))
        if status is None:
            return ans(cq, tb(lang, "a_admin_check_pre"), True)
        if not status:
            return ans(cq, tb(lang, "a_admin_needed"), True)
    total_cost = d["qty"] * cfg["cost"]
    if not spend(uid, total_cost, "campaign", d["uname"]):
        return ans(cq, tb(lang, "a_no_funds"), True)
    db.states.delete_one({"_id": uid})
    campaign = {"owner": uid, "type": typ, "chat_id": d["chat_id"], "uname": d["uname"], "title": d["title"],
                "mid": d.get("mid"), "mode": d.get("mode"), "target": d["qty"], "remaining": d["qty"],
                "cost": cfg["cost"], "reward": cfg["reward"], "status": "active", "created": time.time(),
                "admin_required": admin_required, "admin_paused": False,
                "admin_checked_at": time.time() if admin_required else None, "desc": clean_desc(d.get("desc"))}
    if typ == "react" and d.get("mode") == "count":
        campaign.update(window_min=float(d.get("window_min", 1)), base_count=int(snap.get("total", 0)),
                        base_updated_at=float(snap.get("updated_at", time.time())),
                        post_key=post_key(d["chat_id"], d["mid"]))
    campaign["_id"] = db.campaigns.insert_one(campaign).inserted_id
    if not publish_campaign(campaign):
        db.campaigns.update_one({"_id": campaign["_id"], "status": "active"}, {"$set": {"status": "cancelled"}})
        add_points(uid, total_cost, "refund", campaign["_id"])
        ans(cq, tb(lang, "a_showcase_down"), True)
        return view(chat, mid, t(lang, "publish_failed"),
                    [[B(tb(lang, "b_mine"), "my")], [B(tb(lang, "b_back"), "campaigns")]])
    if typ == "join":
        db.users.update_one({"_id": uid}, {"$set": {"last_join": d["uname"]}})
    db.users.update_one({"_id": uid}, {"$inc": {"campaigns_made": 1}})
    try:
        check_achievements(uid)
    except Exception:
        log.exception("check_achievements")
    ans(cq, tb(lang, "a_published"))
    kb = []
    if tasks_channel_url():
        kb.append([U(tb(lang, "b_view_showcase"), tasks_channel_url(), "primary")])
    kb += [[B(tb(lang, "b_mine"), "my")], [B(tb(lang, "b_back"), "campaigns")]]
    view(chat, mid, t(lang, "published"), kb)
