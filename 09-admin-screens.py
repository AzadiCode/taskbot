# -*- coding: utf-8 -*-
"""پنل ادمین داخل ربات: صفحه‌های آمار/کاربران/سفارش‌ها/رویدادها + حساب کمکی (ub_*) و admin_cmd.
دسترسی‌ها با ADMINS چک می‌شوند؛ UB (حساب کمکی) lazy از 14-userbot-reader می‌آید.
In-bot admin panel: stats/users/campaigns/events screens, helper-account (userbot) screens, /admin command router."""

from bson.errors import InvalidId
from bson import ObjectId
import html
import re
import requests
import threading
import time
from bot_core_config import ADMINS, ADMIN_PANEL_KEY, BASE_URL, BOT_TOKEN, ONLINE_WINDOW_SEC
from bot_core_app import log
from bot_core_db import db
from bot_core_tg import B, U, send, tg, view
from bot_text_i18n import H, _rtl, admin_text, t
from bot_users_accounts import add_points, set_state, spend
from bot_campaigns_listing import refresh_campaign_listing
from bot_tasks_reactions import reaction_watch_text
from bot_order_flow import reactcheck
from bot_growth_broadcast import admin_bc_home


# ═════════════════════════════ Helper account: simple admin screens inside the bot ═════════════════════════════
def ub_wait(first, tries=70):
    """Slow helper-account steps run as background jobs; wait for the result (always called from a thread)."""
    from bot_userbot_reader import UB    # late binding: defined in a later part
    if not isinstance(first, dict) or not first.get("job"):
        return first
    for _ in range(tries):
        time.sleep(1)
        r = UB.op("job", {"id": first["job"]})
        if not r.get("running"):
            return r
    return {"ok": False, "error": "مهلت تمام شد"}


def ub_status_text():
    from bot_userbot_reader import UB    # late binding: defined in a later part
    sx = UB.status()
    ck = UB.checks()
    ok = lambda v: "✅" if v else "❌"
    checklist = ("\n\n<b>پیش‌نیازها</b>\n"
                 f"{ok(ck['TG_API_ID'])} <code>TG_API_ID</code> (عدد)\n"
                 f"{ok(ck['TG_API_HASH'])} <code>TG_API_HASH</code> (۳۲ کاراکتر)\n"
                 f"{ok(ck['telethon'])} telethon {ck['telethon'] or '— نصب نیست'}\n"
                 f"{ok(ck['cryptography'])} cryptography {ck['cryptography'] or '— نصب نیست'}\n"
                 f"{ok(ck['segno'])} segno (برای QR) {ck['segno'] or '— نصب نیست'}")
    if not sx["configured"] or not sx["libs"]:
        return ("🤖 <b>حساب کمکی ریکشن</b>\n\n❌ تنظیم کامل نیست. متغیرها را در سرویس بگذارید، requirements را نصب کنید و سرویس را دوباره اجرا کنید." + checklist)
    if not sx["logged_in"]:
        state = "وارد نشده"
    elif sx["invalid"]:
        state = "⚠️ نشست نامعتبر؛ دوباره وارد شوید"
    elif sx["enabled"]:
        state = "🟢 فعال و سالم" if sx["healthy"] else "🟡 فعال، در حال اتصال"
    else:
        state = "⚪ وارد شده، خاموش"
    lines = ["🤖 <b>حساب کمکی ریکشن</b>", "", f"وضعیت: {state}"]
    if sx.get("user"):
        u = sx["user"]
        lines.append("حساب: " + html.escape(str(u.get("name") or "")) + (f" @{html.escape(str(u['username']))}" if u.get("username") else ""))
    if sx["enabled"] and sx.get("last_ok"):
        lines.append(f"آخرین خواندن: {int(time.time() - float(sx['last_ok']))} ثانیه پیش · پست‌های خوانده‌شده: {sx['polled']}")
    if sx.get("floods_1h"):
        lines.append(f"⚠️ محدودیت تلگرام در ساعت اخیر: {sx['floods_1h']}")
    if sx.get("last_error"):
        lines.append("آخرین خطا: <code>" + html.escape(str(sx["last_error"])[:160]) + "</code>")
    return "\n".join(lines) + (checklist if not (sx["logged_in"] and not sx["invalid"]) else "")


def ub_screen(chat, mid=None):
    from bot_userbot_reader import UB    # late binding: defined in a later part
    sx = UB.status()
    if not sx["logged_in"] or sx["invalid"]:
        rows = [[B("📱 ورود با شماره", "ad:ub:phone")], [B("🔳 ورود با QR", "ad:ub:qr")]]
    else:
        rows = [[B("⏹ غیرفعال کردن" if sx["enabled"] else "▶️ فعال کردن", "ad:ub:toggle", "danger" if sx["enabled"] else "success")],
                [B("🚪 خروج از حساب", "ad:ub:logout")]]
    rows += [[B("🔌 تست اتصال به تلگرام", "ad:ub:net")], [B("🔄 بروزرسانی", "ad:ub"), B("↩️ پنل", "ad:home")]]
    return view(chat, mid, ub_status_text(), rows)


def ub_net_test(chat):
    from bot_userbot_reader import UB    # late binding: defined in a later part
    import socket
    out = ["🔌 <b>تست اتصال سرور به سرورهای MTProto تلگرام</b>"]
    good = 0
    for name, ip in (("DC2", "149.154.167.51"), ("DC4", "149.154.167.91"), ("DC1", "149.154.175.53")):
        t0 = time.time()
        try:
            sock = socket.create_connection((ip, 443), timeout=5)
            sock.close()
            good += 1
            out.append(f"✅ {name} {ip}:443 — {int((time.time() - t0) * 1000)}ms")
        except Exception as e:
            out.append(f"❌ {name} {ip}:443 — {html.escape(type(e).__name__)}")
    out.append("")
    out.append("همه‌چیز خوب است؛ ورود باید کار کند." if good else
               "سرور شما به تلگرام (MTProto) وصل نمی‌شود، برای همین کد ارسال نمی‌شود. این مشکل هاست است؛ خروجی TCP پورت 443 به آدرس‌های تلگرام باید باز باشد.")
    send(chat, "\n".join(out), [[B("↩️ حساب کمکی", "ad:ub")]])


def ub_send_qr(chat, url, old_mid=None):
    from bot_userbot_reader import UB    # late binding: defined in a later part
    import io
    import segno
    if old_mid:
        tg("deleteMessage", chat_id=chat, message_id=old_mid)
    buf = io.BytesIO()
    segno.make(url, error="m").save(buf, kind="png", scale=8, border=4)
    r = requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto",
                      data={"chat_id": chat, "caption": "🔳 با گوشی حساب کمکی اسکن کنید:\nتلگرام › Settings › Devices › Link Desktop Device\n(QR هر ~۳۰ ثانیه عوض می‌شود)"},
                      files={"photo": ("qr.png", buf.getvalue(), "image/png")}, timeout=30)
    try:
        return int(r.json()["result"]["message_id"])
    except Exception:
        return None


def ub_qr_thread(uid, chat):
    from bot_userbot_reader import UB    # late binding: defined in a later part
    try:
        send(chat, "⏳ در حال ساخت QR…")
        res = ub_wait(UB.op("qr_start", {}))
        if not res.get("ok"):
            return send(chat, "❌ " + html.escape(str(res.get("error") or "خطا")) + "\n\nابتدا «🔌 تست اتصال» را بزنید.", [[B("↩️ حساب کمکی", "ad:ub")]])
        url, photo = res.get("url"), ub_send_qr(chat, res.get("url"))
        for _ in range(80):
            time.sleep(3)
            r = UB.op("qr_poll", {})
            if r.get("need_password"):
                set_state(uid, "ub_qrpw", {})
                return send(chat, "🔐 رمز تأیید دو مرحله‌ای حساب را بفرستید:")
            if r.get("ok") and r.get("pending"):
                if r.get("url") != url:
                    url, photo = r.get("url"), ub_send_qr(chat, r.get("url"), photo)
                continue
            if photo:
                tg("deleteMessage", chat_id=chat, message_id=photo)
            if r.get("ok"):
                return ub_screen(chat)
            return send(chat, "❌ " + html.escape(str(r.get("error") or "QR منقضی شد")), [[B("↩️ حساب کمکی", "ad:ub")]])
    except Exception as e:
        log.exception("ub_qr_thread")
        send(chat, "❌ ساخت QR ناموفق بود:\n<code>" + html.escape(f"{type(e).__name__}: {str(e)[:200]}") + "</code>")


def ub_text_thread(uid, chat, step, text, msg_id):
    from bot_userbot_reader import UB    # late binding: defined in a later part
    from bot_userbot_reader import _userbot_mod    # late binding: defined in a later part
    try:
        if step == "ub_phone":
            res = ub_wait(UB.op("send_code", {"phone": text}))
            if res.get("ok"):
                set_state(uid, "ub_code", {})
                return send(chat, "✅ کد به تلگرام همان حساب ارسال شد.\n\nکد را بفرستید، <b>ولی بین رقم‌ها خط یا فاصله بگذارید</b> "
                                  "(مثلاً <code>1-2-3-4-5</code>)؛ اگر کد را یکجا بفرستید تلگرام آن را باطل می‌کند.")
            db.states.delete_one({"_id": uid})
            return send(chat, "❌ " + html.escape(str(res.get("error") or "خطا")) + "\n\nاگر مشکل اتصال است «🔌 تست اتصال» را بزنید.",
                        [[B("🔌 تست اتصال", "ad:ub:net")], [B("↩️ حساب کمکی", "ad:ub")]])
        if step == "ub_code":
            tg("deleteMessage", chat_id=chat, message_id=msg_id)
            res = ub_wait(UB.op("sign_in", {"code": re.sub(r"\D", "", _userbot_mod.ascii_digits(text)), "password": ""}))
        elif step == "ub_pw":
            tg("deleteMessage", chat_id=chat, message_id=msg_id)
            res = ub_wait(UB.op("sign_in", {"code": "", "password": text}))
        else:                                                       # ub_qrpw
            tg("deleteMessage", chat_id=chat, message_id=msg_id)
            res = UB.op("qr_poll", {"password": text})
        if res.get("need_password"):
            set_state(uid, "ub_pw", {})
            return send(chat, (html.escape(str(res["error"])) + "\n\n" if res.get("error") else "") + "🔐 رمز تأیید دو مرحله‌ای حساب را بفرستید:")
        if res.get("ok"):
            db.states.delete_one({"_id": uid})
            return ub_screen(chat)
        send(chat, "❌ " + html.escape(str(res.get("error") or "خطا")) + "\nدوباره بفرستید یا از «حساب کمکی» شروع کنید.", [[B("↩️ حساب کمکی", "ad:ub")]])
    except Exception as e:
        log.exception("ub_text_thread")
        send(chat, "❌ خطا:\n<code>" + html.escape(f"{type(e).__name__}: {str(e)[:200]}") + "</code>")


def ub_admin_text(uid, chat, text, st, msg_id):
    from bot_userbot_reader import UB    # late binding: defined in a later part
    step = st.get("step")
    threading.Thread(target=ub_text_thread, args=(uid, chat, step, text.strip(), msg_id), daemon=True).start()
    if step == "ub_phone":
        send(chat, "⏳ در حال درخواست کد از تلگرام… (حداکثر ۴۰ ثانیه)")


def ub_admin_callback(uid, chat, mid, parts):
    from bot_userbot_reader import UB    # late binding: defined in a later part
    act = parts[0] if parts else ""
    if act == "phone":
        set_state(uid, "ub_phone", {})
        return view(chat, mid, "📱 شماره‌ی حساب کمکی را با کد کشور بفرستید (مثل <code>+98912xxxxxxx</code>).\n"
                               "حتماً یک حساب جدا و فقط برای این کار باشد.", [[B("↩️ انصراف", "ad:ub")]])
    if act == "qr":
        db.states.delete_one({"_id": uid})
        threading.Thread(target=ub_qr_thread, args=(uid, chat), daemon=True).start()
        return
    if act == "net":
        threading.Thread(target=ub_net_test, args=(chat,), daemon=True).start()
        return
    if act == "toggle":
        UB.op("toggle", {"enabled": not UB.status()["enabled"]})
    elif act == "logout":
        threading.Thread(target=lambda: (ub_wait(UB.op("logout", {})), ub_screen(chat)), daemon=True).start()
        return
    return ub_screen(chat, mid)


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
        "<b>🛡 Admin commands</b>\n\n<code>/admin</code> · open this panel\n<code>/stats</code> · statistics\n<code>/users</code> · user list\n<code>/user ID</code> · user profile\n<code>/events</code> · recent activity\n<code>/give ID +/-N</code> · adjust points\n<code>/ban ID</code> · block user\n<code>/unban ID</code> · unblock / reset warnings\n<code>/stop ORDER_ID</code> · stop order\n<code>/reactwatch</code> · reaction diagnostics",
        "<b>🛡 دستورهای مدیر</b>\n\n<code>/admin</code> · باز کردن این پنل\n<code>/stats</code> · آمار\n<code>/users</code> · فهرست کاربران\n<code>/user ID</code> · پروفایل کاربر\n<code>/events</code> · فعالیت اخیر\n<code>/give ID +/-N</code> · تغییر امتیاز\n<code>/ban ID</code> · مسدودسازی\n<code>/unban ID</code> · رفع مسدودی / صفرکردن اخطار\n<code>/stop ORDER_ID</code> · توقف سفارش\n<code>/reactwatch</code> · عیب‌یابی واکنش‌ها"))