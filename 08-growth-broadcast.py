# -*- coding: utf-8 -*-
"""برادکست مدیریتی: سگمنت‌ها، صف ارسال، پمپ تدریجی و آمار رشد برای پنل ادمین.
پمپ در worker اجرا می‌شود؛ نرخ ارسال تغییر نکند.
Admin broadcast: segments, queue, gentle pump and growth analytics."""

import html
import time
from bot_core_db import day, db, release_lock, take_lock
from bot_core_tg import B, send, view
from bot_text_i18n import H, _rtl, admin_text
from bot_users_accounts import set_state


# ───────────────────────── admin: broadcast queue & analytics ─────────────────────────
def seg_query(seg):
    now = time.time()
    q = {"banned": {"$ne": True}, "blocked": {"$ne": True}}
    if seg == "active":
        q["last_seen"] = {"$gte": now - 7 * 86400}
    elif seg == "inactive":
        q["last_seen"] = {"$lt": now - 7 * 86400}
    elif seg == "new":
        q["joined"] = {"$gte": now - 3 * 86400}
    return q


SEG_LABEL = {"all": ("👥 Everyone", "👥 همه"), "active": ("🟢 Active (7d)", "🟢 فعال (7 روز)"),
             "inactive": ("😴 Inactive (7d+)", "😴 غیرفعال (بیش از 7 روز)"), "new": ("🆕 New (3d)", "🆕 جدید (3 روز)")}


def admin_bc_home(chat, lang, mid=None):
    fa = lang == "fa"
    kb = [[B(f"{SEG_LABEL[s][1 if fa else 0]} · {db.users.count_documents(seg_query(s))}", f"ad:bcs:{s}")] for s in SEG_LABEL]
    last = list(db.broadcasts.find({}).sort("created", -1).limit(3))
    hist = "\n".join(f"• <code>{b.get('seg')}</code> — {b.get('status')} · {b.get('sent', 0)}/{b.get('total', 0)} (✖ {b.get('failed', 0)})" for b in last)
    msg = ("<b>📢 همه‌پیامی</b>\nگروه مخاطب را انتخاب کنید. پیام با سرعت ایمن و صف‌بندی‌شده ارسال می‌شود؛ کاربرانی که ربات را بلاک کرده‌اند خودکار حذف می‌شوند."
           if fa else "<b>📢 Broadcast</b>\nChoose the audience. Messages are sent through a rate-limited queue; users who blocked the bot are skipped automatically.")
    if hist:
        msg += "\n\n<b>" + ("آخرین ارسال‌ها" if fa else "Recent broadcasts") + "</b>\n" + hist
    kb.append([B("↩️ پنل" if fa else "↩️ Panel", "ad:home")])
    return view(chat, mid, H(_rtl(msg) if fa else msg), kb)


def admin_bc_callback(chat, lang, mid, uid, parts):
    fa, action = lang == "fa", parts[1]
    if action == "bc":
        db.states.delete_one({"_id": uid})
        return admin_bc_home(chat, lang, mid)
    if action == "bcs" and len(parts) > 2 and parts[2] in SEG_LABEL:
        set_state(uid, "admin_bc", {"seg": parts[2]})
        prompt = ("متن پیام را ارسال کنید (تگ‌های HTML تلگرام مجاز است: <code>&lt;b&gt;</code>، <code>&lt;i&gt;</code>، <code>&lt;a href&gt;</code>)."
                  if fa else "Send the message text (Telegram HTML is allowed: <code>&lt;b&gt;</code>, <code>&lt;i&gt;</code>, <code>&lt;a href&gt;</code>).")
        return view(chat, mid, H(_rtl(prompt) if fa else prompt), [[B("لغو" if fa else "Cancel", "ad:bc")]])
    if action == "bcgo":
        st = db.states.find_one({"_id": uid}) or {}
        if st.get("step") != "admin_bc_confirm":
            return admin_bc_home(chat, lang, mid)
        d = st["d"]
        db.states.delete_one({"_id": uid})
        db.broadcasts.insert_one({"seg": d["seg"], "text": d["text"], "status": "queued", "created": time.time(), "by": uid,
                                  "cursor": 0, "sent": 0, "failed": 0, "total": db.users.count_documents(seg_query(d["seg"]))})
        return view(chat, mid, admin_text(lang, "✅ Broadcast queued. You will get a report when it finishes.",
                                          "✅ همه‌پیامی در صف قرار گرفت. پس از پایان، گزارش برایتان ارسال می‌شود."),
                    [[B("↩️ پنل" if fa else "↩️ Panel", "ad:home")]])
    return admin_bc_home(chat, lang, mid)


def admin_bc_text(uid, chat, lang, text, st):
    fa, seg = lang == "fa", (st.get("d") or {}).get("seg", "all")
    r = send(chat, H(text))                                    # preview; also validates the HTML
    if not r.get("ok"):
        return send(chat, admin_text(lang, f"Invalid HTML: {html.escape(str(r.get('description')))}\nFix the text and send it again.",
                                     f"HTML نامعتبر است: {html.escape(str(r.get('description')))}\nمتن را اصلاح و دوباره ارسال کنید."),
                    [[B("لغو" if fa else "Cancel", "ad:bc")]])
    set_state(uid, "admin_bc_confirm", {"seg": seg, "text": text})
    n = db.users.count_documents(seg_query(seg))
    return send(chat, admin_text(lang, f"Send this message to <b>{n}</b> users ({SEG_LABEL[seg][0]})?",
                                 f"این پیام برای <b>{n}</b> کاربر ({SEG_LABEL[seg][1]}) ارسال شود؟"),
                [[B("✅ ارسال" if fa else "✅ Send", "ad:bcgo", "success")], [B("لغو" if fa else "Cancel", "ad:bc", "danger")]])


def pump_broadcasts(max_seconds=20):
    """Send queued broadcasts at ~15 messages/second, resumable (cursor = last user id)."""
    bc = db.broadcasts.find_one({"status": {"$in": ["queued", "sending"]}}, sort=[("created", 1)])
    if not bc or not take_lock("bc", max_seconds + 10):
        return False
    started = time.time()
    try:
        db.broadcasts.update_one({"_id": bc["_id"]}, {"$set": {"status": "sending"}})
        q = dict(seg_query(bc["seg"]))
        while time.time() - started < max_seconds:
            q["_id"] = {"$gt": bc.get("cursor", 0)}
            batch = list(db.users.find(q).sort("_id", 1).limit(30))
            if not batch:
                db.broadcasts.update_one({"_id": bc["_id"]}, {"$set": {"status": "done", "finished": time.time()}})
                fin = db.broadcasts.find_one({"_id": bc["_id"]})
                send(bc["by"], H(f"✅ <b>Broadcast finished</b>\nSent: <code>{fin.get('sent', 0)}</code> · Failed: <code>{fin.get('failed', 0)}</code> · "
                                 f"Audience: <code>{fin.get('total', 0)}</code>"))
                return False
            sent = failed = 0
            for u in batch:
                r = send(u["_id"], H(bc["text"]))
                if r.get("ok"):
                    sent += 1
                else:
                    failed += 1
                    if r.get("error_code") == 403:
                        db.users.update_one({"_id": u["_id"]}, {"$set": {"blocked": True}})
                time.sleep(0.065)
                bc["cursor"] = u["_id"]
            db.broadcasts.update_one({"_id": bc["_id"]}, {"$set": {"cursor": bc["cursor"]}, "$inc": {"sent": sent, "failed": failed}})
        return True
    finally:
        release_lock("bc")


def growth_stats_text(lang):
    now = time.time()
    start = now - now % 86400
    cnt = db.users.count_documents
    coins = next(iter(db.users.aggregate([{"$group": {"_id": None, "s": {"$sum": "$points"}}}])), {}).get("s", 0)

    def retention(lo, hi, gap):
        cohort = list(db.users.find({"joined": {"$gte": now - hi, "$lt": now - lo}}, {"joined": 1, "last_seen": 1}).limit(3000))
        if not cohort:
            return "—"
        back = sum(1 for c in cohort if float(c.get("last_seen", 0)) >= float(c["joined"]) + gap)
        return f"{round(100 * back / len(cohort))}% ({len(cohort)})"

    vals = dict(dau=cnt({"last_seen": {"$gte": now - 86400}}), wau=cnt({"last_seen": {"$gte": now - 7 * 86400}}),
                new=cnt({"joined": {"$gte": start}}), gifts=cnt({"daily_last": day()}), streak3=cnt({"streak": {"$gte": 3}}),
                tasks=db.completions.count_documents({"status": "paid", "paid": {"$gte": start}}),
                coins=int(coins or 0), blocked=cnt({"blocked": True}), refs=cnt({"referred_by": {"$exists": True}}),
                refs_active=cnt({"ref_active": True}), d1=retention(86400, 2 * 86400, 86400), d7=retention(7 * 86400, 8 * 86400, 7 * 86400))
    if lang == "fa":
        msg = ("\n<b>📈 رشد و تعامل</b>\n<blockquote>"
               "فعال روزانه / هفتگی: <code>{dau}</code> / <code>{wau}</code>\nکاربران جدید امروز: <code>{new}</code>\n"
               "هدیه‌ی روزانه‌ی دریافت‌شده امروز: <code>{gifts}</code>\nکاربران با استریک 3 روز و بیشتر: <code>{streak3}</code>\n"
               "تسک‌های پرداخت‌شده‌ی امروز: <code>{tasks}</code>\nمجموع استارز در گردش: <code>{coins}</code>\n"
               "بازگشت روز 1: {d1}\nبازگشت روز 7: {d7}\nدعوت‌شده‌ها / فعال: <code>{refs}</code> / <code>{refs_active}</code>\n"
               "بلاک‌کننده‌های ربات: <code>{blocked}</code></blockquote>")
    else:
        msg = ("\n<b>📈 Growth & engagement</b>\n<blockquote>"
               "DAU / WAU: <code>{dau}</code> / <code>{wau}</code>\nNew users today: <code>{new}</code>\n"
               "Daily gifts collected today: <code>{gifts}</code>\nUsers with a 3+ day streak: <code>{streak3}</code>\n"
               "Tasks paid today: <code>{tasks}</code>\nStars in circulation: <code>{coins}</code>\n"
               "Day-1 return: {d1}\nDay-7 return: {d7}\nReferred / active: <code>{refs}</code> / <code>{refs_active}</code>\n"
               "Blocked the bot: <code>{blocked}</code></blockquote>")
    return H(_rtl(msg.format(**vals)) if lang == "fa" else msg.format(**vals))