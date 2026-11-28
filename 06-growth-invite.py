# -*- coding: utf-8 -*-
# 06-growth-invite.py — بنر و پیام دعوت (قابل تنظیم توسط ادمین)
# ویرایش این فایل وقتی: ظاهر بنر دعوت
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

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
            return send(chat, "ارسال عکس با کپشن /inviteimage، ریپلای روی عکس، یا /inviteimage https://… ؛ برای حذف: /inviteimage off" if fa else
                        "Send a photo with the caption /inviteimage, reply to a photo, use /inviteimage https://… or /inviteimage off to remove it.")
        invite_send_banner(uid, lang)
        return send(chat, "✅ تصویر بنر ذخیره شد." if fa else "✅ Banner image saved.")
    if cmd == "invitetext":
        if len(parts) < 3 or parts[1].lower() not in ("fa", "en"):
            return send(chat, "فرمت: /invitetext fa متن … (خط اول عنوان است)" if fa else "Usage: /invitetext en your text … (first line is the headline)")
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
