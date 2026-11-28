# -*- coding: utf-8 -*-
# 07-admin-screens.py — صفحه‌های مدیریت: آمار، کاربران، سفارش‌ها، رویدادها
# ویرایش این فایل وقتی: پنل ادمین داخل ربات
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

def admin_home_keyboard(lang):
    fa = lang == "fa"
    return [
        [B("📊 آمار کلی" if fa else "📊 Overview", "ad:stats", "primary")],
        [B("👥 کاربران" if fa else "👥 Users", "ad:users:0"), B("🔎 جست‌وجو" if fa else "🔎 Search", "ad:search")],
        [B("📣 سفارش‌ها" if fa else "📣 Orders", "ad:campaigns:0"), B("📢 همه‌پیامی" if fa else "📢 Broadcast", "ad:bc")],
        [B("🧾 تعاملات اخیر" if fa else "🧾 Recent activity", "ad:recent:0"), B("♻️ بازنشر تسک‌ها" if fa else "♻️ Re-post tasks", "ad:rp")],
        [B("🤖 حساب کمکی ریکشن" if fa else "🤖 Reaction helper account", "ad:ub", "primary")],
    ] + ([[U("🖥 پنل وب" if fa else "🖥 Web panel", f"{BASE_URL}/panel", "primary")]] if ADMIN_PANEL_KEY else []) + [
        [B("↩️ بازگشت به منو" if fa else "↩️ Main menu", "home")],
    ]


def admin_home(chat, lang, mid=None):
    if lang == "fa":
        msg = "<b>🛡 پنل مدیریت</b>\n\nاز این بخش می‌توانید آمار، کاربران، گردش امتیازها، تعاملات و سفارش‌ها را مدیریت کنید. این پنل فقط برای شناسه‌های تنظیم‌شده در <code>ADMIN_IDS</code> فعال است."
    else:
        msg = "<b>🛡 Admin panel</b>\n\nManage statistics, users, point history, interactions and orders here. Access is restricted to IDs configured in <code>ADMIN_IDS</code>."
    return view(chat, mid, H(_rtl(msg) if lang == "fa" else msg), admin_home_keyboard(lang))


def admin_stats_text(lang):
    now = time.time()
    users = db.users.count_documents({})
    new_24h = db.users.count_documents({"joined": {"$gte": now - 86400}})
    active_24h = db.users.count_documents({"last_seen": {"$gte": now - 86400}})
    online_now = db.users.count_documents({"last_seen": {"$gte": now - ONLINE_WINDOW_SEC}})
    banned = db.users.count_documents({"banned": True})
    active_c = db.campaigns.count_documents({"status": "active"})
    all_c = db.campaigns.count_documents({})
    pending = db.completions.count_documents({"status": "pending"})
    paid = db.completions.count_documents({"status": "paid"})
    reversed_n = db.completions.count_documents({"status": "reversed"})
    interactions = db.user_events.count_documents({})
    if lang == "fa":
        msg = ("<b>📊 آمار کلی</b>\n<blockquote>"
               f"🟢 آنلاین الان: <code>{online_now}</code>\nکل کاربران: <code>{users}</code>\nکاربران جدید در ۲۴ ساعت: <code>{new_24h}</code>\n"
               f"فعال در ۲۴ ساعت: <code>{active_24h}</code>\nمسدودشده‌ها: <code>{banned}</code>\n"
               f"سفارش فعال / کل: <code>{active_c} / {all_c}</code>\n"
               f"تسک‌های در انتظار: <code>{pending}</code>\nتسک‌های پرداخت‌شده: <code>{paid}</code>\n"
               f"تسک‌های برگشتی: <code>{reversed_n}</code>\nرویدادهای ثبت‌شده: <code>{interactions}</code></blockquote>")
    else:
        msg = ("<b>📊 Overview</b>\n<blockquote>"
               f"🟢 Online now: <code>{online_now}</code>\nTotal users: <code>{users}</code>\nNew users (24h): <code>{new_24h}</code>\n"
               f"Active (24h): <code>{active_24h}</code>\nBanned: <code>{banned}</code>\n"
               f"Active / total orders: <code>{active_c} / {all_c}</code>\n"
               f"Pending tasks: <code>{pending}</code>\nPaid tasks: <code>{paid}</code>\n"
               f"Reversed tasks: <code>{reversed_n}</code>\nRecorded events: <code>{interactions}</code></blockquote>")
    return H(_rtl(msg) if lang == "fa" else msg)


def admin_users_screen(chat, lang, offset=0, mid=None, search_results=None):
    offset = max(0, int(offset))
    rows = []
    kb = []
    if search_results is None:
        docs = list(db.users.find({}).sort([("last_seen", -1), ("joined", -1)]).skip(offset).limit(8))
        total = db.users.count_documents({})
        title = ("<b>👥 کاربران</b>\n" if lang == "fa" else "<b>👥 Users</b>\n")
        title += (f"صفحه از مجموع {total} کاربر\n\n" if lang == "fa" else f"Showing users · total {total}\n\n")
    else:
        docs = search_results[:10]
        title = "<b>🔎 نتایج جست‌وجو</b>\n\n" if lang == "fa" else "<b>🔎 Search results</b>\n\n"
        total = len(docs)
    for u in docs:
        uid = int(u.get("_id", 0))
        name = html.escape(str(u.get("name") or "بدون نام"), quote=False)[:35]
        uname = ("@" + html.escape(str(u.get("username")), quote=False)) if u.get("username") else "—"
        status = ("⛔ " if u.get("banned") else "")
        rows.append(f"{status}<b>{name}</b> · {uname} · <code>{uid}</code> · ⭐ {int(u.get('points', 0))}")
        kb.append([B(f"{name[:24]} · {uid}", f"ad:user:{uid}")])
    if not docs:
        rows.append("کاربری پیدا نشد." if lang == "fa" else "No users found.")
    if search_results is None:
        nav = []
        if offset > 0:
            nav.append(B("⬅️ قبلی" if lang == "fa" else "⬅️ Prev", f"ad:users:{max(0, offset-8)}"))
        if offset + 8 < total:
            nav.append(B("بعدی ➡️" if lang == "fa" else "Next ➡️", f"ad:users:{offset+8}"))
        if nav:
            kb.append(nav)
    kb.extend([[B("🔎 جست‌وجو" if lang == "fa" else "🔎 Search", "ad:search")],
               [B("↩️ پنل" if lang == "fa" else "↩️ Panel", "ad:home")]])
    body = title + "\n".join(rows)
    return view(chat, mid, H(_rtl(body) if lang == "fa" else body), kb)


def admin_user_detail(chat, lang, target_uid, mid=None):
    try:
        target_uid = int(target_uid)
    except (TypeError, ValueError):
        return view(chat, mid, admin_text(lang, "Invalid user ID.", "شناسه کاربر نامعتبر است."),
                    [[B("↩️ پنل" if lang == "fa" else "↩️ Panel", "ad:users:0")]])
    u = db.users.find_one({"_id": target_uid})
    if not u:
        return view(chat, mid, admin_text(lang, "User not found.", "کاربر پیدا نشد."),
                    [[B("↩️ کاربران" if lang == "fa" else "↩️ Users", "ad:users:0")]])
    comp_counts = {x: db.completions.count_documents({"uid": target_uid, "status": x})
                   for x in ("pending", "paid", "reversed", "count_pending")}
    campaigns = db.campaigns.count_documents({"owner": target_uid})
    active_campaigns = db.campaigns.count_documents({"owner": target_uid, "status": "active"})
    ledger_count = db.ledger.count_documents({"uid": target_uid})
    event_count = db.user_events.count_documents({"uid": target_uid})
    last_seen = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(u["last_seen"])) if u.get("last_seen") else "—"
    joined = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(u["joined"])) if u.get("joined") else "—"
    uname = "@" + str(u.get("username")) if u.get("username") else "—"
    status = "⛔ BANNED" if u.get("banned") else "✅ Active"
    name = html.escape(str(u.get("name") or "—"), quote=False)
    if lang == "fa":
        msg = (f"<b>👤 مشخصات کاربر</b>\n<blockquote>نام: <code>{name}</code>\nشناسه: <code>{target_uid}</code>\n"
               f"نام کاربری: <code>{html.escape(uname)}</code>\nوضعیت: <code>{status}</code>\n"
               f"امتیاز: <code>{u.get('points',0)}</code> · امتیاز معلق: <code>{u.get('hold',0)}</code>\n"
               f"کل کسب‌شده: <code>{u.get('earned',0)}</code> · اخطار: <code>{u.get('strikes',0)}</code>\n"
               f"عضویت: <code>{joined}</code>\nآخرین فعالیت: <code>{last_seen}</code>\n"
               f"سفارش‌ها: <code>{active_campaigns}/{campaigns}</code> (فعال/کل)\n"
               f"تسک‌ها — در انتظار: <code>{comp_counts['pending']+comp_counts['count_pending']}</code>، پرداخت‌شده: <code>{comp_counts['paid']}</code>، برگشتی: <code>{comp_counts['reversed']}</code>\n"
               f"گردش امتیاز: <code>{ledger_count}</code> · تعاملات: <code>{event_count}</code></blockquote>")
    else:
        msg = (f"<b>👤 User profile</b>\n<blockquote>Name: <code>{name}</code>\nID: <code>{target_uid}</code>\n"
               f"Username: <code>{html.escape(uname)}</code>\nStatus: <code>{status}</code>\n"
               f"Balance: <code>{u.get('points',0)}</code> · On hold: <code>{u.get('hold',0)}</code>\n"
               f"Total earned: <code>{u.get('earned',0)}</code> · Strikes: <code>{u.get('strikes',0)}</code>\n"
               f"Joined: <code>{joined}</code>\nLast activity: <code>{last_seen}</code>\n"
               f"Orders: <code>{active_campaigns}/{campaigns}</code> (active/total)\n"
               f"Tasks — pending: <code>{comp_counts['pending']+comp_counts['count_pending']}</code>, paid: <code>{comp_counts['paid']}</code>, reversed: <code>{comp_counts['reversed']}</code>\n"
               f"Point records: <code>{ledger_count}</code> · interactions: <code>{event_count}</code></blockquote>")
    kb = [[B("➕➖ امتیاز" if lang == "fa" else "➕➖ Adjust points", f"ad:points:{target_uid}")],
          [B(("🔓 رفع مسدودی" if lang == "fa" else "🔓 Unban") if u.get("banned") else ("⛔ مسدودکردن" if lang == "fa" else "⛔ Ban"), f"ad:toggle:{target_uid}")],
          [B("🧹 صفرکردن اخطارها" if lang == "fa" else "🧹 Reset strikes", f"ad:strikes:{target_uid}")],
          [B("🧾 گردش امتیاز" if lang == "fa" else "🧾 Point history", f"ad:ledger:{target_uid}"),
           B("🕘 تعاملات" if lang == "fa" else "🕘 Activity", f"ad:events:{target_uid}")],
          [B("↩️ فهرست کاربران" if lang == "fa" else "↩️ Users", "ad:users:0"),
           B("پنل" if lang == "fa" else "Panel", "ad:home")]]
    return view(chat, mid, H(_rtl(msg) if lang == "fa" else msg), kb)


def admin_user_ledger(chat, lang, target_uid, mid=None):
    items = list(db.ledger.find({"uid": int(target_uid)}).sort("t", -1).limit(10))
    lines = ["<b>🧾 گردش امتیاز</b>\n" if lang == "fa" else "<b>🧾 Point history</b>\n"]
    for x in items:
        stamp = time.strftime("%m-%d %H:%M", time.gmtime(x.get("t", 0)))
        lines.append(f"<code>{stamp}</code> · <code>{int(x.get('d',0)):+}</code> · <code>{html.escape(str(x.get('k','')))}</code> · <code>{html.escape(str(x.get('ref',''))[:24])}</code>")
    if not items:
        lines.append("رکوردی نیست." if lang == "fa" else "No records.")
    return view(chat, mid, H(_rtl("\n".join(lines)) if lang == "fa" else "\n".join(lines)),
                [[B("↩️ پروفایل" if lang == "fa" else "↩️ Profile", f"ad:user:{int(target_uid)}")]])


def admin_events_screen(chat, lang, target_uid=None, offset=0, mid=None):
    """Paginated interaction audit log; callers must pass through the admin callback guard."""
    offset = max(0, int(offset))
    query = {"uid": int(target_uid)} if target_uid is not None else {}
    total = db.user_events.count_documents(query)
    items = list(db.user_events.find(query).sort("t", -1).skip(offset).limit(12))
    if target_uid is not None:
        title = "<b>🕘 تعاملات کاربر</b>\n" if lang == "fa" else "<b>🕘 User activity</b>\n"
    else:
        title = "<b>🧾 تعاملات اخیر</b>\n" if lang == "fa" else "<b>🧾 Recent activity</b>\n"
    page = (offset // 12) + 1
    pages = max(1, (total + 11) // 12)
    title += (f"صفحه {page}/{pages} · مجموع {total} رویداد\n\n" if lang == "fa" else
              f"Page {page}/{pages} · {total} events total\n\n")
    lines = [title]
    for x in items:
        u = db.users.find_one({"_id": x.get("uid")}, {"name": 1, "username": 1}) or {}
        who = html.escape(str(("@" + u["username"]) if u.get("username") else (u.get("name") or x.get("uid"))))[:32]
        stamp = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(x.get("t", 0)))
        action = html.escape(str(x.get("action", "")))[:40]
        detail = html.escape(str(x.get("detail", "")))[:70]
        lines.append(f"<code>{stamp}</code> · <b>{who}</b> (<code>{x.get('uid')}</code>) · <code>{action}</code> {detail}")
    if not items:
        lines.append("تعامل ثبت‌شده‌ای وجود ندارد." if lang == "fa" else "No recorded interactions.")

    kb = []
    nav = []
    if offset > 0:
        nav.append(B("⬅️ قبلی" if lang == "fa" else "⬅️ Prev",
                     f"ad:eventspage:{target_uid}:{max(0, offset-12)}" if target_uid is not None else f"ad:recent:{max(0, offset-12)}"))
    if offset + 12 < total:
        nav.append(B("بعدی ➡️" if lang == "fa" else "Next ➡️",
                     f"ad:eventspage:{target_uid}:{offset+12}" if target_uid is not None else f"ad:recent:{offset+12}"))
    if nav:
        kb.append(nav)
    if target_uid is not None:
        kb.append([B("↩️ پروفایل" if lang == "fa" else "↩️ Profile", f"ad:user:{int(target_uid)}")])
    else:
        kb.append([B("↩️ پنل" if lang == "fa" else "↩️ Panel", "ad:home")])
    body = "\n".join(lines)
    return view(chat, mid, H(_rtl(body) if lang == "fa" else body), kb)


def admin_campaigns_screen(chat, lang, offset=0, mid=None):
    offset = max(0, int(offset))
    docs = list(db.campaigns.find({}).sort("created", -1).skip(offset).limit(8))
    total = db.campaigns.count_documents({})
    lines = ["<b>📣 سفارش‌ها</b>\n\n" if lang == "fa" else "<b>📣 Orders</b>\n\n"]
    kb = []
    for c in docs:
        owner = db.users.find_one({"_id": c.get("owner")}, {"name": 1}) or {}
        title = html.escape(str(c.get("title") or c.get("uname") or c.get("type") or "campaign"))[:35]
        cid = str(c.get("_id"))
        status = str(c.get("status", "?"))
        lines.append(f"• <b>{title}</b> · <code>{status}</code> · owner <code>{c.get('owner')}</code> · left <code>{c.get('remaining',0)}</code> · <code>{cid}</code>")
        if status == "active":
            kb.append([B(f"⛔ توقف {title[:22]}" if lang == "fa" else f"⛔ Stop {title[:22]}", f"ad:stop:{cid}")])
    nav = []
    if offset > 0:
        nav.append(B("⬅️ قبلی" if lang == "fa" else "⬅️ Prev", f"ad:campaigns:{max(0,offset-8)}"))
    if offset + 8 < total:
        nav.append(B("بعدی ➡️" if lang == "fa" else "Next ➡️", f"ad:campaigns:{offset+8}"))
    if nav:
        kb.append(nav)
    kb.append([B("↩️ پنل" if lang == "fa" else "↩️ Panel", "ad:home")])
    return view(chat, mid, H(_rtl("\n".join(lines)) if lang == "fa" else "\n".join(lines)), kb)


def admin_search_results(query):
    query = str(query or "").strip()
    if not query:
        return []
    if query.isdigit():
        u = db.users.find_one({"_id": int(query)})
        return [u] if u else []
    uname = query.lstrip("@")
    found = list(db.users.find({"username": {"$regex": "^" + re.escape(uname) + "$", "$options": "i"}}).limit(10))
    if found:
        return found
    return list(db.users.find({"name": {"$regex": re.escape(query), "$options": "i"}}).limit(10))


def admin_apply_point_delta(admin_uid, target_uid, delta):
    delta = int(delta)
    if delta == 0 or abs(delta) > 1000000:
        return False
    if delta > 0:
        add_points(int(target_uid), delta, "admin_adjust", f"admin:{admin_uid}")
        return True
    return spend(int(target_uid), abs(delta), "admin_adjust", f"admin:{admin_uid}")
