# -*- coding: utf-8 -*-
"""متن‌ساز صفحه‌ها: bar (نوار پیشرفت)، پاک‌سازی توضیح کاربر (بدون لینک)، menu_text/help_text/acc_text/ref_text.
اگر صفحه‌ی اصلی یا حساب متن تازه می‌خواهد این‌جا + کلیدهای 02-text-str-screens.
Screen builders: progress bar, description sanitizer, menu/help/account/referral screens."""

import html
import re
from bot_core_config import BRAND, BRAND_FA, HOLD_HOURS, MAX_ACTIVE, REF_ACTIVE_BONUS, REF_ACTIVE_TASKS, REF_DAILY_CAP, REF_JOIN_BONUS, STRIKE_LIMIT, TYPES
from bot_core_db import counter_get, day, db
from bot_core_tg import ref_link
from bot_text_i18n import H, lang_of, short, t, tb


def bar(done, total, width=10):
    total = max(int(total), 1)
    done = min(max(int(done), 0), total)
    n = round(width * done / total)
    return "▰" * n + "▱" * (width - n)



DESC_MAX = 100
_URL_RE = re.compile(r"(?:https?://|www\.|t\.me/|telegram\.me/)\S+|@\w{3,}", re.I)


def clean_desc(text):
    """Owner's short task description: max 2 short lines, {DESC_MAX} chars, links and @mentions removed."""
    lines = [re.sub(r"[ \t]+", " ", _URL_RE.sub("", ln)).strip() for ln in str(text or "").replace("\r", "").split("\n")]
    out = "\n".join([ln for ln in lines if ln][:2]).strip()
    return out[:DESC_MAX].strip()


def desc_html(c):
    d = clean_desc(c.get("desc"))
    return H("\n<i>" + html.escape(d, quote=False) + "</i>") if d else H("")


def menu_text(u):
    from bot_growth_hooks import growth_menu_extra    # late binding: defined in a later part
    lang = lang_of(u)
    hold = t(lang, "hold_line", hold=u["hold"]) if u.get("hold") else H("")
    name = short(u.get("name"), 30) or tb(lang, "friend")
    return H(str(t(lang, "menu", name=name, points=u.get("points", 0), hold=hold, brand=(BRAND_FA if lang == "fa" else BRAND))) + growth_menu_extra(u, lang))


def help_text(lang):
    return t(lang, "help", r_join=TYPES["join"]["reward"], r_react=TYPES["react"]["reward"], r_view=TYPES["view"]["reward"],
             ref_join=REF_JOIN_BONUS, ref_active=REF_ACTIVE_BONUS, ref_tasks=REF_ACTIVE_TASKS,
             hold_h=f"{HOLD_HOURS:g}", strike_limit=STRIKE_LIMIT, brand=(BRAND_FA if lang == "fa" else BRAND))


def acc_text(u):
    from bot_growth_hooks import growth_acc_extra    # late binding: defined in a later part
    lang = lang_of(u)
    active = db.campaigns.count_documents({"owner": u["_id"], "status": "active"})
    hold = t(lang, "hold_line", hold=u["hold"]) if u.get("hold") else H("")
    base = t(lang, "account", points=u.get("points", 0), hold=hold, earned=u.get("earned", 0),
             refs=u.get("ref_count", 0), ref_active=u.get("ref_active_count", 0), active=active,
             max_active=MAX_ACTIVE, strikes=u.get("strikes", 0), strike_limit=STRIKE_LIMIT)
    return H(str(base) + "\n" + growth_acc_extra(u, lang))




def ref_text(u):
    from bot_growth_levels import ladder_text    # late binding: defined in a later part
    uid, lang = u["_id"], lang_of(u)
    link = ref_link(uid)
    friends_html = H("")
    friends = list(db.users.find({"referred_by": uid}, sort=[("joined", -1)], limit=5))
    if friends:
        rows = []
        for f in friends:
            if f.get("ref_active"):
                state = tb(lang, "ref_state_active")
            else:
                state = tb(lang, "ref_state_progress", n=min(int(f.get("ref_tasks", 0)), REF_ACTIVE_TASKS), total=REF_ACTIVE_TASKS)
            rows.append(str(t(lang, "ref_row", name=short(f.get("name"), 18) or tb(lang, "user_fallback"), state=state)))
        friends_html = t(lang, "ref_friends", rows=H("\n".join(rows)))
    cap = t(lang, "ref_cap") if counter_get(f"refd:{uid}:{day()}") >= REF_DAILY_CAP else H("")
    link_html = H(f"<code>{html.escape(link)}</code>") if link else t(lang, "ref_link_missing")
    base = t(lang, "ref", join=REF_JOIN_BONUS, tasks=REF_ACTIVE_TASKS, active=REF_ACTIVE_BONUS,
             total=REF_JOIN_BONUS + REF_ACTIVE_BONUS, count=int(u.get("ref_count", 0)),
             active_count=int(u.get("ref_active_count", 0)), earned=int(u.get("ref_earned", 0)),
             friends=friends_html, capnote=cap, link=link_html)
    return H(str(base) + str(ladder_text(u, lang)))



def ctitle(c):
    return short(c.get("title") or c.get("uname") or "", 60)