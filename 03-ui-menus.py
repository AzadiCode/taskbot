# -*- coding: utf-8 -*-
# 03-ui-menus.py — ساخت کیبوردها (منوی اصلی، حساب، سفارش‌ها) و متن منو/راهنما/حساب
# ویرایش این فایل وقتی: چیدمان دکمه‌های منو، شکل صفحه‌های اصلی
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

# ═════════════════════════════ UI builders ═════════════════════════════
def gift_ready(uid):
    """True when this user has not collected today's daily gift yet."""
    if uid is None:
        return False
    return (db.users.find_one({"_id": int(uid)}, {"daily_last": 1}) or {}).get("daily_last") != day()


def main_kb(lang, uid=None):
    # Layout: mini app / earn + grow / leaderboard + account / (admin). A dot on Account = daily gift is ready.
    acc_key = "b_acc_dot" if gift_ready(uid) else "b_acc"
    rows = [[W(tb(lang, "b_app"), miniapp_url(), "primary")],
            [B(tb(lang, "b_earn"), "earn", "success"), B(tb(lang, "b_my"), "campaigns", "primary")],
            [B(tb(lang, "b_top"), "top"), B(tb(lang, acc_key), "acc")]]
    if uid is not None and int(uid) in ADMINS:
        rows.append([B("✦ پنل مدیریت" if lang == "fa" else "✦ Admin panel", "ad:home", "danger")])
    return rows


def account_kb(lang, uid=None):
    off = bool((db.users.find_one({"_id": int(uid)}, {"remind_off": 1}) or {}).get("remind_off")) if uid is not None else False
    ready = gift_ready(uid)
    return [[B(tb(lang, "b_gift_ready" if ready else "b_gift"), "gift", "success" if ready else None)],
            [B(tb(lang, "b_ref"), "ref", "primary"), B(tb(lang, "b_ach"), "ach")],
            [B(tb(lang, "b_rm_off" if off else "b_rm_on"), "rm")],
            [B(tb(lang, "b_help"), "help"), B(tb(lang, "b_lang"), "lang")],
            [B(tb(lang, "b_menu"), "home")]]


def campaigns_kb(lang, uid=None):
    rows = [[B(tb(lang, "b_new"), "new", "primary")]]
    last = (db.users.find_one({"_id": int(uid)}, {"last_join": 1}) or {}).get("last_join") if uid is not None else None
    if last:
        rows.append([B(tb(lang, "b_repeat", name=last), "rep", "success")])      # one-tap repeat of the last join campaign
    return rows + [[B(tb(lang, "b_mine"), "my")], [B(tb(lang, "b_menu"), "home")]]


def home_kb(lang):
    # Help/account-related screens should return to Account, not reset to the main menu.
    return [[B(tb(lang, "b_back"), "acc")]]


def cancel_kb(lang):
    # Campaign creation flow: cancel/back returns to Campaign management.
    return [[B(tb(lang, "b_cancel"), "campaigns", "danger")]]


def lang_kb():
    return [[B("English🇺🇸", "lg:en"), B("فارسی🇮🇷", "lg:fa")]]


def bar(done, total, width=10):
    total = max(int(total), 1)
    done = min(max(int(done), 0), total)
    n = round(width * done / total)
    return "▰" * n + "▱" * (width - n)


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


def order_button_row():
    """'Place order' button shown on every channel task card (active and completed)."""
    link = order_deep_link()
    return [U(bi_btn("b_order"), link, "primary")] if link else []


def ref_link(uid):
    username = _me.get("username") or ""
    return f"https://t.me/{username}?start=ref_{uid}" if username else ""


def link_of(c):
    return f"https://t.me/{c['uname']}" + (f"/{c['mid']}" if c.get("mid") else "")


def post_key(chat_id, message_id):
    return f"{chat_id}:{message_id}"


def ctitle(c):
    return short(c.get("title") or c.get("uname") or "", 60)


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
    lang = lang_of(u)
    hold = t(lang, "hold_line", hold=u["hold"]) if u.get("hold") else H("")
    name = short(u.get("name"), 30) or tb(lang, "friend")
    return H(str(t(lang, "menu", name=name, points=u.get("points", 0), hold=hold)) + growth_menu_extra(u, lang))


def help_text(lang):
    return t(lang, "help", r_join=TYPES["join"]["reward"], r_react=TYPES["react"]["reward"], r_view=TYPES["view"]["reward"],
             ref_join=REF_JOIN_BONUS, ref_active=REF_ACTIVE_BONUS, ref_tasks=REF_ACTIVE_TASKS,
             hold_h=f"{HOLD_HOURS:g}", strike_limit=STRIKE_LIMIT)


def acc_text(u):
    lang = lang_of(u)
    active = db.campaigns.count_documents({"owner": u["_id"], "status": "active"})
    hold = t(lang, "hold_line", hold=u["hold"]) if u.get("hold") else H("")
    base = t(lang, "account", points=u.get("points", 0), hold=hold, earned=u.get("earned", 0),
             refs=u.get("ref_count", 0), ref_active=u.get("ref_active_count", 0), active=active,
             max_active=MAX_ACTIVE, strikes=u.get("strikes", 0), strike_limit=STRIKE_LIMIT)
    gift = t(lang, "g_acc_gift") if u.get("daily_last") != day() else H("")
    return H(str(base) + "\n" + str(gift) + growth_acc_extra(u, lang))


def acc_kb(lang, uid=None):
    return account_kb(lang, uid)


def ref_text(u):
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
