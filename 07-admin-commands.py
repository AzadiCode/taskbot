# -*- coding: utf-8 -*-
# 07-admin-commands.py — دستورهای ادمین: /stats /give /stop ...
# ویرایش این فایل وقتی: دستور ادمین جدید
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

# ═════════════════════════════ Admin commands ═════════════════════════════
def reactcheck(chat, lang, link):
    """Admin diagnostic: /reactcheck https://t.me/channel/123 - why does a reaction order not move?"""
    m = POST_RE.search(link or "")
    if not m:
        return send(chat, admin_text(lang, "Usage: /reactcheck https://t.me/channel/123", "فرمت: /reactcheck https://t.me/channel/123"))
    ch = resolve_chat(m[1])
    if not ch:
        return send(chat, admin_text(lang, "❌ Chat not found (must be public).", "❌ کانال پیدا نشد (باید عمومی باشد)."))
    mid, cid = int(m[2]), ch["id"]
    esc = lambda v: html.escape(str(v), quote=False)
    st = bot_admin_status(cid)
    ar = ch.get("available_reactions")
    ar_txt = "all" if ar is None else json.dumps(ar, ensure_ascii=False)[:150]
    ok, detail = nudge_once(cid, mid)
    w = db.reaction_watch.find_one({"_id": post_key(cid, mid)}) or {}
    age = int(time.time() - w["updated_at"]) if w.get("updated_at") else None
    lines = [
        f"🔎 <b>{esc(ch.get('title') or m[1])}</b> · {esc(ch.get('type'))} · post {mid}",
        f"{'✅' if st else '❌'} bot admin: {esc(st)}",
        f"{'✅' if ar != [] else '⚠️'} allowed reactions (raw from Telegram): {esc(ar_txt)}",
        f"{'✅' if ok else '❌'} bot reaction test: {'ok' if ok else esc(detail)}",
        f"{'✅' if age is not None and age < 900 else '⚠️'} last count update: " + (f"{age // 60}m {age % 60}s ago · total {w.get('total')}" if age is not None else "never received"),
        f"{'✅' if m[1] and w.get('chat_id') else '⚠️'} registered in watch list: {'yes' if w.get('chat_id') else 'no'}",
        f"🤖 helper account: {'ON' if UB.enabled_cached() else 'off'}"
        + (f" · last read {int(time.time() - w['ub_at'])}s ago" if w.get("ub_at") else "")
        + (f" · ⚠️ {esc(str(w.get('ub_err')))}" if w.get("ub_err") else ""),
        "",
        "Wait ~1 minute, then send the same command again: a fresh 'last count update' means Telegram delivers counts.",
        "If it stays 'never received' while admin and reaction test are ✅, Telegram is not sending counts for this post.",
    ]
    return send(chat, "\n".join(lines))


def admin_cmd(uid, chat, cmd, args, lang):
    if uid not in ADMINS:
        return send(chat, admin_text(lang, "Access denied.", "دسترسی مجاز نیست."))
    if cmd in ("admin", "panel"):
        return admin_home(chat, lang)
    if cmd == "reactwatch":
        return send(chat, reaction_watch_text(uid, lang, all_admin=True))
    if cmd == "reactcheck":
        return reactcheck(chat, lang, " ".join(args))
    if cmd in ("broadcast", "bc"):
        return admin_bc_home(chat, lang)
    if cmd == "stats":
        by = {s: db.completions.count_documents({"status": s}) for s in ("pending", "paid", "reversed")}
        return send(chat, t(lang, "ad_stats", users=db.users.count_documents({}),
                            active=db.campaigns.count_documents({"status": "active"}),
                            pending=by["pending"], paid=by["paid"], rev=by["reversed"],
                            refs=db.users.count_documents({"referred_by": {"$exists": True}}),
                            refs_active=db.users.count_documents({"ref_active": True})))
    if cmd in ("users", "user"):
        if cmd == "user" and args:
            return admin_user_detail(chat, lang, args[0])
        return admin_users_screen(chat, lang)
    if cmd in ("events", "activity"):
        return admin_events_screen(chat, lang)
    if cmd == "give" and len(args) == 2 and args[0].isdigit() and args[1].lstrip("+-").isdigit():
        delta = int(args[1])
        target_uid = int(args[0])
        ok = db.users.find_one({"_id": target_uid}, {"_id": 1}) is not None and admin_apply_point_delta(uid, target_uid, delta)
        return send(chat, admin_text(lang, "Point balance updated." if ok else "Invalid amount or insufficient balance.",
                                     "موجودی امتیاز به‌روزرسانی شد." if ok else "مقدار نامعتبر یا موجودی ناکافی است."))
    if cmd == "unban" and args and args[0].isdigit():
        db.users.update_one({"_id": int(args[0])}, {"$set": {"strikes": 0, "banned": False}, "$unset": {"ban_reason": ""}})
        return send(chat, t(lang, "ad_unbanned"))
    if cmd == "ban" and args and args[0].isdigit():
        target = int(args[0])
        if target in ADMINS:
            return send(chat, admin_text(lang, "Admin accounts cannot be banned from this panel.", "از داخل پنل نمی‌توان حساب مدیر را مسدود کرد."))
        db.users.update_one({"_id": target}, {"$set": {"banned": True, "ban_reason": f"admin:{uid}", "banned_at": time.time()}})
        return send(chat, admin_text(lang, "User blocked.", "کاربر مسدود شد."))
    if cmd == "stop" and args:
        try:
            r = db.campaigns.find_one_and_update({"_id": ObjectId(args[0]), "status": "active"}, {"$set": {"status": "cancelled"}})
        except InvalidId:
            r = None
        if r:
            add_points(r["owner"], r["remaining"] * r["cost"], "refund", r["_id"])
            refresh_campaign_listing(r["_id"])
        return send(chat, t(lang, "ad_stopped" if r else "ad_not_found"))
    return send(chat, admin_text(lang,
        "<b>Admin panel</b>\n\n<code>/admin</code> · open panel\n<code>/stats</code> · statistics\n<code>/users</code> · user list\n<code>/user ID</code> · user profile\n<code>/events</code> · recent interactions\n<code>/give ID +/-N</code> · adjust points\n<code>/ban ID</code> · block user\n<code>/unban ID</code> · unblock/reset strikes\n<code>/stop ORDER_ID</code> · stop order\n<code>/reactwatch</code> · reaction diagnostics",
        "<b>پنل مدیریت</b>\n\n<code>/admin</code> · پنل\n<code>/stats</code> · آمار\n<code>/users</code> · فهرست کاربران\n<code>/user ID</code> · مشخصات کاربر\n<code>/events</code> · تعاملات اخیر\n<code>/give ID +/-N</code> · تغییر امتیاز\n<code>/ban ID</code> · مسدودسازی\n<code>/unban ID</code> · رفع مسدودی/صفرکردن اخطار\n<code>/stop ORDER_ID</code> · توقف سفارش\n<code>/reactwatch</code> · عیب‌یابی واکنش‌ها"))
