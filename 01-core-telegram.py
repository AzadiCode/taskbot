# -*- coding: utf-8 -*-
"""لایه‌ی تلگرام: tg() و سازنده‌های دکمه‌ی شیشه‌ای B/U/W، send/view/ans، بررسی عضویت و ادمین، resolve_chat،
دیپ‌لینک‌ها و _me. اگر ارسال/دکمه/لینک خراب شد این‌جا را ببینید. callback_dataها فقط همین‌جا و در فایل‌های UI ساخته می‌شوند.
Telegram API layer: tg(), inline button builders (B/U/W), send/view/ans, membership & admin checks, deep links, _me cache."""

import re
import requests
from bot_core_config import BASE_URL, BOT_TOKEN, TASKS_CHANNEL, TASKS_CHANNEL_URL
from bot_core_app import log

_me = {}


# ═════════════════════════════ Telegram API helpers ═════════════════════════════
def tg(method, **data):
    try:
        r = requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/{method}", json=data, timeout=20)
        return r.json()
    except Exception as e:
        log.warning("tg %s failed: %s", method, e)
        return {"ok": False, "description": str(e)}


def bot_id():
    if not _me.get("id"):
        r = tg("getMe")
        if r.get("ok"):
            _me.update(id=r["result"]["id"], username=r["result"].get("username", ""))
    return _me.get("id")


def B(text, data, style=None):
    """Callback button. style: primary | success | danger | None (neutral)."""
    out = {"text": str(text), "callback_data": data}
    if style in ("primary", "success", "danger"):
        out["style"] = style
    return out


def U(text, url, style=None):
    """URL button."""
    out = {"text": str(text), "url": url}
    if style in ("primary", "success", "danger"):
        out["style"] = style
    return out


def W(text, url, style=None):
    """Mini App (web_app) inline button. Works in private chats."""
    out = {"text": str(text), "web_app": {"url": url}}
    if style in ("primary", "success", "danger"):
        out["style"] = style
    return out


def miniapp_url():
    return f"{BASE_URL}/miniapp"


def send(chat, text, kb=None):
    p = {"chat_id": chat, "text": str(text), "parse_mode": "HTML", "disable_web_page_preview": True}
    if kb:
        p["reply_markup"] = {"inline_keyboard": kb}
    return tg("sendMessage", **p)


def view(chat, mid, text, kb=None):
    """Edit the previous message in place (keeps menus tidy); fall back to a new message."""
    if mid:
        r = tg("editMessageText", chat_id=chat, message_id=mid, text=str(text), parse_mode="HTML",
               disable_web_page_preview=True, reply_markup={"inline_keyboard": kb or []})
        if r.get("ok") or "not modified" in str(r.get("description", "")).lower():
            return r
    return send(chat, text, kb)


def ans(cq, text=None, alert=False, url=None):
    p = {"callback_query_id": cq["id"]}
    if text:
        p.update(text=str(text)[:200], show_alert=alert)
    if url:
        p["url"] = url
    return tg("answerCallbackQuery", **p)


def member_ok(r):
    return r.get("status") in ("creator", "administrator", "member") or (r.get("status") == "restricted" and r.get("is_member"))


def bot_admin_status(chat_id):
    """True/False for a valid Telegram answer; None for a temporary API error."""
    r = tg("getChatMember", chat_id=chat_id, user_id=bot_id())
    if not r.get("ok") or not isinstance(r.get("result"), dict):
        return None
    return r["result"].get("status") in ("administrator", "creator")


def bot_is_admin(chat_id):
    return bot_admin_status(chat_id) is True


def resolve_chat(uname):
    r = tg("getChat", chat_id="@" + uname)
    if r.get("ok") and r["result"].get("type") in ("channel", "group", "supergroup"):
        return r["result"]
    return None


def tasks_channel_url():
    if TASKS_CHANNEL_URL:
        return TASKS_CHANNEL_URL
    name = TASKS_CHANNEL.lstrip("@")
    if name and not name.startswith("-") and re.fullmatch(r"[A-Za-z0-9_]{5,32}", name):
        return f"https://t.me/{name}"
    return ""


def bot_deep_link(cid):
    username = _me.get("username") or ""
    return f"https://t.me/{username}?start=task_{cid}" if username else ""


def order_deep_link():
    username = _me.get("username") or ""
    return f"https://t.me/{username}?start=order" if username else ""


def ref_link(uid):
    username = _me.get("username") or ""
    return f"https://t.me/{username}?start=ref_{uid}" if username else ""


def link_of(c):
    return f"https://t.me/{c['uname']}" + (f"/{c['mid']}" if c.get("mid") else "")


def post_key(chat_id, message_id):
    return f"{chat_id}:{message_id}"
