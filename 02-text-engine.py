# -*- coding: utf-8 -*-
# 02-text-engine.py — موتور متن‌ها: t/tb/tn/K، انتخاب زبان، RTL
# ویرایش این فایل وقتی: نحوه‌ی ساخت متن، قالب‌بندی دو زبانه
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

S = {}   # filled by the 02-text-*.py files (S.update)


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
    """Public (channel) button label: English first, then Persian."""
    return f"{tb('en', key)} · {tb('fa', key)}"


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
