# -*- coding: utf-8 -*-
"""موتور ترجمه: t/tb/tn، _rtl/_arg، کلاس‌های H/K، lang_of/ulang، notify، admin_text، LANG_PICK و رجیستری S.
کلیدهای S اینجا تعریف نمی‌شوند؛ در فایل‌های 02-text-str-* ثبت می‌شوند (register_strings) و همه در یک S واحد ادغام می‌شوند.
i18n engine: t/tb/tn, RTL helpers, H/K wrappers, language helpers, notify, and the single S registry."""

import html
from bot_core_db import db
from bot_core_tg import send

# ═════════════════════════════ i18n engine ═════════════════════════════
RLM = "\u200f"          # right-to-left mark: keeps Persian lines RTL even when they contain English words/digits
HR = "─" * 14


class H(str):
    """Trusted HTML fragment (never escaped again)."""


class K(str):
    """Reference to a plain-text translation key, resolved in the recipient's language."""


def _rtl(text):
    return "\n".join(ln if (not ln.strip() or ln.startswith(RLM)) else RLM + ln for ln in text.split("\n"))


def _arg(lang, v):
    if callable(v):
        v = v(lang)
    if isinstance(v, K):
        return tb(lang, str(v))
    if isinstance(v, H) or not isinstance(v, str):
        return v
    return html.escape(v, quote=False)


def t(lang, key, **kw):
    """Translate an HTML message. Dynamic strings are escaped automatically; wrap trusted HTML in H()."""
    pair = S[key]
    s = pair[1] if lang == "fa" else pair[0]
    if kw:
        s = s.format(**{k: _arg(lang, v) for k, v in kw.items()})
    return H(_rtl(s) if lang == "fa" else s)


def tb(lang, key, **kw):
    """Translate plain text (button labels, callback alerts)."""
    pair = S[key]
    s = pair[1] if lang == "fa" else pair[0]
    return s.format(**kw) if kw else s


def bi_btn(key):
    """Public (channel) button label: Persian only.
    پست کانال فارسی‌زبان است؛ برچسب دوزبانه («فارسی · انگلیسی») مفهوم دکمه را خراب می‌کرد.
    کاربر انگلیسی‌زبان دستورالعمل را در بلوک انگلیسیِ همان پست می‌خواند."""
    return tb("fa", key)


def tn(lang, typ):
    return tb(lang, "tn_" + typ)


def lang_of(u):
    return (u or {}).get("lang") or (u or {}).get("lang_hint") or "en"


def ulang(uid):
    return lang_of(db.users.find_one({"_id": uid}, {"lang": 1, "lang_hint": 1}))


def notify(uid, key, kb=None, **kw):
    """Send a localized notification to a user (language resolved from their profile)."""
    lang = ulang(uid)
    if callable(kb):
        kb = kb(lang)
    return send(uid, t(lang, key, **kw), kb)


def short(s, n=30):
    return str(s or "").strip()[:n]




# Shown to every new user, before a language is chosen: Persian first, then English.
LANG_PICK = (RLM + "🌐 زبان را انتخاب کنید:\n" + RLM + "یکی از دکمه‌های زیر را بزنید؛ هر وقت خواستید از «حساب کاربری» عوضش کنید.\n\n"
             "🌐 Choose your language:\nTap a button below — you can change it anytime from Account.")



def admin_text(lang, en, fa):
    return H(_rtl(fa) if lang == "fa" else en)


# ─── Single S registry: every 02-text-str-*.py merges into this dict at import time ───
S = {}


def register_strings(part):
    """Merge one part of the strings into the single S dict (called from 02-text-str-*.py)."""
    S.update(part)
