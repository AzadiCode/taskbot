# -*- coding: utf-8 -*-
"""دعوت دو مرحله‌ای: ref_register/ref_on_task_paid + بنر دعوت (متن/عکس/اشتراک‌گذاری) و ref_kb.
پاداش‌ها از env می‌آیند (REF_*)؛ منطق پاداش تغییر نکند.
Two-stage referrals: registration & activation rewards + admin-configurable invite banner + referral keyboard."""

from urllib.parse import quote
import html
import os
import re
import time
from bot_core_config import BRAND, BRAND_FA, REF_ACTIVE_BONUS, REF_ACTIVE_TASKS, REF_DAILY_CAP, REF_JOIN_BONUS
from bot_core_app import log
from bot_core_db import counter_take, day, db
from bot_core_tg import B, U, ref_link, send, tg
from bot_text_i18n import K, notify, short, tb
from bot_users_accounts import add_points


# ═════════════════════════════ Invite banner (admin-configurable) ═════════════════════════════
INVITE_DEFAULT = {
    "text_en": BRAND + "\nFree growth for your channel: do quick tasks, earn Stars and spend them on real members, reactions and views. No payment, no catch.",
    "text_fa": BRAND_FA + "\nرشد رایگان کانالت: تسک‌های ساده انجام بده، استارز بگیر و با آن عضو، ریکشن و ویو واقعی سفارش بده. بدون پرداخت و بدون شرط.",
    "photo": os.environ.get("INVITE_BANNER", "").strip(),     # https image URL, or a Telegram file_id set via /inviteimage
}


def invite_cfg():
    cfg = dict(INVITE_DEFAULT)
    try:
        cfg.update({k: v for k, v in (db.settings.find_one({"_id": "invite"}) or {}).items() if k in INVITE_DEFAULT and isinstance(v, str)})
        for k in ("text_en", "text_fa"):          # texts saved under the old brand fall back to the new default
            if re.search(r"grameeting|taskplus|گرامیتینگ|تاسک‌?پلاس", cfg.get(k, ""), re.I):
                cfg[k] = INVITE_DEFAULT[k]
    except Exception:
        log.exception("invite_cfg")
    return cfg


def invite_set(**kw):
    db.settings.update_one({"_id": "invite"}, {"$set": kw}, upsert=True)


def invite_plain(lang):
    cfg = invite_cfg()
    return (cfg["text_fa"] if lang == "fa" else cfg["text_en"]).strip()


def invite_parts(lang):
    """(title, body) - first line is the headline."""
    lines = invite_plain(lang).split("\n", 1)
    return lines[0].strip(), (lines[1].strip() if len(lines) > 1 else "")


def invite_caption(lang, uid):
    title, body = invite_parts(lang)
    link = ref_link(uid)
    out = f"<b>{html.escape(title)}</b>"
    if body:
        out += "\n" + html.escape(body)
    if link:
        out += "\n\n" + html.escape(link)
    return out[:1020]


def invite_share_text(lang):
    title, body = invite_parts(lang)
    return (title + ("\n" + body if body else ""))[:600]


def invite_send_banner(uid, lang):
    link = ref_link(uid)
    if not link:
        return False
    label = "ورود به ربات" if lang == "fa" else "Open the bot"
    kb = [[U(label, link, "primary")]]
    cfg, cap = invite_cfg(), invite_caption(lang, uid)
    if cfg["photo"]:
        r = tg("sendPhoto", chat_id=uid, photo=cfg["photo"], caption=cap, parse_mode="HTML", reply_markup={"inline_keyboard": kb})
        if r.get("ok"):
            return True
    return bool(send(uid, cap, kb).get("ok"))


def invite_admin_cmd(msg, uid, chat, lang):
    """/inviteimage (photo caption, reply to a photo, URL argument or 'off'), /invitetext fa|en <text>, /invitereset. Admin only."""
    raw = (msg.get("text") or msg.get("caption") or "").strip()
    parts = raw.split(None, 2)
    cmd = parts[0][1:].split("@")[0].lower() if parts else ""
    fa = lang == "fa"
    if cmd == "inviteimage":
        photos = msg.get("photo") or (msg.get("reply_to_message") or {}).get("photo") or []
        arg = parts[1].strip() if len(parts) > 1 else ""
        if photos:
            invite_set(photo=photos[-1]["file_id"])
        elif arg.lower() in ("off", "none", "-"):
            invite_set(photo="")
        elif arg.lower().startswith("https://"):
            invite_set(photo=arg)
        else:
            return send(chat, "🖼 برای تنظیم بنر: عکس را با کپشن /inviteimage بفرست، روی عکس ریپلای کن یا /inviteimage https://… ؛ برای حذف: /inviteimage off" if fa else
                        "Send a photo with the caption /inviteimage, reply to a photo, use /inviteimage https://… or /inviteimage off to remove it.")
        invite_send_banner(uid, lang)
        return send(chat, "✅ تصویر بنر ذخیره شد." if fa else "✅ Banner image saved.")
    if cmd == "invitetext":
        if len(parts) < 3 or parts[1].lower() not in ("fa", "en"):
            return send(chat, "✏️ فرمت: /invitetext fa متن … (خط اول عنوان می‌شود)" if fa else "✏️ Usage: /invitetext en your text … (first line becomes the headline)")
        invite_set(**{"text_" + parts[1].lower(): parts[2].strip()[:600]})
        invite_send_banner(uid, lang)
        return send(chat, "✅ متن بنر ذخیره شد." if fa else "✅ Banner text saved.")
    if cmd == "invitereset":
        db.settings.delete_one({"_id": "invite"})
        return send(chat, "✅ بنر به حالت پیش‌فرض برگشت." if fa else "✅ Banner reset to defaults.")
    return None


def ref_kb(uid, lang):
    link = ref_link(uid)
    rows = []
    if link:
        rows.append([U(tb(lang, "b_share"),
                       f"https://t.me/share/url?url={quote(link, safe='')}&text={quote(invite_share_text(lang))}", "primary")])
    rows.append([B(tb(lang, "b_back"), "acc")])
    return rows



# ═════════════════════════════ Referrals (two-stage reward) ═════════════════════════════
def ref_register(uid, ref_s, name=""):
    """Register the referral for a brand-new user and pay the inviter the small join bonus (daily cap applies)."""
    from bot_growth_core import REF_HOURLY_MAX, REF_WELCOME_BONUS    # late binding: defined in a later part
    try:
        ref = int(ref_s)
    except (TypeError, ValueError):
        return
    if ref == uid or not db.users.find_one({"_id": ref}, {"_id": 1}):
        return
    got = db.users.update_one({"_id": uid, "referred_by": {"$exists": False}},
                              {"$set": {"referred_by": ref, "ref_tasks": 0}})
    if not got.modified_count:
        return
    db.users.update_one({"_id": ref}, {"$inc": {"ref_count": 1}})
    if REF_WELCOME_BONUS:                          # two-sided reward: the invited friend also gets a welcome bonus
        add_points(uid, REF_WELCOME_BONUS, "ref_welcome", ref)
        db.users.update_one({"_id": uid}, {"$set": {"ref_welcome": REF_WELCOME_BONUS}})
    if db.users.count_documents({"referred_by": ref, "joined": {"$gte": time.time() - 3600}}) > REF_HOURLY_MAX:
        db.users.update_one({"_id": uid}, {"$set": {"ref_suspect": True}})    # burst of joins from one link: no join bonus
        return
    if not REF_JOIN_BONUS or not counter_take(f"refd:{ref}:{day()}", REF_DAILY_CAP):
        return
    add_points(ref, REF_JOIN_BONUS, "ref_join", uid)
    db.users.update_one({"_id": ref}, {"$inc": {"ref_earned": REF_JOIN_BONUS}})
    notify(ref, "n_ref_join", kb=lambda lang: [[B(tb(lang, "b_ref"), "ref")]],
           name=short(name, 18) or K("user_fallback"), bonus=REF_JOIN_BONUS,
           active_bonus=REF_ACTIVE_BONUS, tasks=REF_ACTIVE_TASKS)


def ref_on_task_paid(uid, typ):
    """Each paid join/reaction task moves an invited user one step closer to 'active' (views do not count)."""
    from bot_growth_levels import check_achievements    # late binding: defined in a later part
    from bot_growth_core import wk_add    # late binding: defined in a later part
    if typ not in ("join", "react"):
        return
    r = db.users.update_one({"_id": uid, "referred_by": {"$exists": True}, "ref_active": {"$ne": True}},
                            {"$inc": {"ref_tasks": 1}})
    if not r.modified_count:
        return
    u = db.users.find_one({"_id": uid}) or {}
    if int(u.get("ref_tasks", 0)) < REF_ACTIVE_TASKS:
        return
    won = db.users.update_one({"_id": uid, "ref_active": {"$ne": True}},
                              {"$set": {"ref_active": True, "ref_active_at": time.time()}})
    if not won.modified_count:      # a concurrent worker already activated it; never pay twice
        return
    ref = u.get("referred_by")
    if not ref or not REF_ACTIVE_BONUS:
        return
    db.users.update_one({"_id": ref}, {"$inc": {"ref_active_count": 1, "ref_earned": REF_ACTIVE_BONUS}})
    add_points(ref, REF_ACTIVE_BONUS, "ref_active", uid)
    try:
        wk_add(ref, refs=1)
        check_achievements(ref)
    except Exception:
        log.exception("ref growth hooks")
    notify(ref, "n_ref_active", kb=lambda lang: [[B(tb(lang, "b_ref"), "ref")]],
           name=short(u.get("name"), 18) or K("user_fallback"), tasks=REF_ACTIVE_TASKS, bonus=REF_ACTIVE_BONUS)