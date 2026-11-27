# -*- coding: utf-8 -*-
"""انجام تسک از سمت کاربر: بازکردن تسک لینک‌دار، صفحه‌ی ادعا، grant، ادعای فوری عضویت/بازدید/واکنش گروهی
و ادعای شمارشی کانال با نوار پیشرفت. اقتصاد (hold، سقف روزانه، strike) تغییر نکند.
User-side task claiming: linked task opener, claim page, grant, instant & count-based channel claims."""

from pymongo.errors import DuplicateKeyError
from bson.errors import InvalidId
from bson import ObjectId
import re
import threading
import time
from bot_core_config import CHANNEL_WAIT_SEC, DAILY_TASKS, HOLD_HOURS, REACTION_BASELINE_MAX_AGE, REACTION_UPDATE_GRACE, STRIKE_LIMIT, TASKS_CHANNEL, TASKS_CHANNEL_URL, claim_deadline, fmt_secs, fmt_win
from bot_core_app import log
from bot_core_db import counter_take, day, db
from bot_core_tg import B, U, ans, bot_admin_status, link_of, member_ok, post_key, send, tasks_channel_url, tg, view
from bot_text_i18n import H, K, _rtl, lang_of, notify, t, tb
from bot_ui_keyboards import main_kb
from bot_ui_screens import bar, ctitle
from bot_campaigns_listing import campaign_needs_admin, is_legacy, pause_for_admin_loss, refresh_campaign_listing


# ═════════════════════════════ Tasks: earn / grant / claim ═════════════════════════════
def fresh_reaction_snapshot(chat_id, message_id, max_age=REACTION_BASELINE_MAX_AGE):
    w = db.reaction_watch.find_one({"_id": post_key(chat_id, message_id)})
    if not w or w.get("total") is None or not w.get("updated_at"):
        return None
    if time.time() - float(w["updated_at"]) > max_age:
        return None
    return w


def required_channel_member(uid):
    """Check membership in the configured task/showcase channel. None means the check failed."""
    if not TASKS_CHANNEL:
        return None
    r = tg("getChatMember", chat_id=TASKS_CHANNEL, user_id=uid)
    if not r.get("ok") or not isinstance(r.get("result"), dict):
        return None
    return member_ok(r["result"])


def show_join_required(lang, chat, mid=None):
    """Prompt the user to join the task channel, then verify membership on demand."""
    url = tasks_channel_url()
    if lang == "fa":
        msg = "<b>🔒 عضویت اجباری</b>\n\nبرای استفاده از بخش «کسب استارز رایگان»، ابتدا باید عضو کانال تاسک‌ها شوید. پس از عضویت روی «بررسی عضویت» بزنید."
        join_label, check_label = "📢 عضویت در کانال تاسک‌ها", "✅ بررسی عضویت"
    else:
        msg = "<b>🔒 Required membership</b>\n\nTo use Earn Stars, please join the task channel first. After joining, tap “Check membership”."
        join_label, check_label = "📢 Join task channel", "✅ Check membership"
    kb = []
    if url:
        kb.append([U(join_label, url, "primary")])
    kb.append([B(check_label, "earn_check", "success")])
    kb.append([B(tb(lang, "b_menu"), "home")])
    return view(chat, mid, H(_rtl(msg) if lang == "fa" else msg), kb)


def show_task(lang, chat, mid=None):
    """Earning always starts from the showcase channel, after the membership gate."""
    url = tasks_channel_url()
    if not url:
        return view(chat, mid, t(lang, "earn_unset"), [[B(tb(lang, "b_back"), "home")]])
    return view(chat, mid, t(lang, "earn"),
                [[U(tb(lang, "b_showcase"), url, "primary")], [B(tb(lang, "b_back"), "home")]])


def grant(uid, c, status, extra=None):
    """Take one spot from a campaign and record the completion. Returns (code, comp); code: ok | full | dup | limit."""
    from bot_growth_core import daily_cap    # late binding: defined in a later part
    if not counter_take(f"d:{uid}:{day()}", daily_cap(uid)):
        return "limit", None
    r = db.campaigns.find_one_and_update({"_id": c["_id"], "status": "active", "remaining": {"$gt": 0}},
                                         {"$inc": {"remaining": -1}})
    if not r:
        db.counters.update_one({"_id": f"d:{uid}:{day()}"}, {"$inc": {"n": -1}})
        return "full", None
    comp = {"uid": uid, "cid": c["_id"], "owner": c["owner"], "type": c["type"], "reward": c["reward"],
            "status": status, "t": time.time(), "due": time.time() + HOLD_HOURS * 3600}
    if extra:
        comp.update(extra)
    try:
        comp["_id"] = db.completions.insert_one(comp).inserted_id
    except DuplicateKeyError:
        db.campaigns.update_one({"_id": c["_id"]}, {"$inc": {"remaining": 1}})
        db.counters.update_one({"_id": f"d:{uid}:{day()}"}, {"$inc": {"n": -1}})
        return "dup", None
    if status == "pending":
        db.users.update_one({"_id": uid}, {"$inc": {"hold": c["reward"]}})
    refresh_campaign_listing(c["_id"])
    if r["remaining"] == 1 and status != "count_pending":
        notify(c["owner"], "n_full", type=K("tn_" + c["type"]), title=ctitle(c), hold_h=f"{HOLD_HOURS:g}")
    return "ok", comp


def claim_alert(lang, code, uid=None):
    from bot_growth_core import daily_cap    # late binding: defined in a later part
    return {"limit": tb(lang, "a_limit", n=daily_cap(uid) if uid else DAILY_TASKS), "full": tb(lang, "a_full"), "dup": tb(lang, "a_dup")}[code]


def settle_instantly(comp, **extra):
    from bot_tasks_settle import pay    # late binding: defined in a later part
    moved = db.completions.update_one({"_id": comp["_id"], "status": "pending"},
                                      {"$set": dict(status="settling", lock=time.time(), **extra)})
    if moved.modified_count:
        pay(comp, announce=False)


def post_url_of(c):
    """Public link to a campaign's post inside the showcase channel ("" when it cannot be built)."""
    mid = c.get("listing_message_id")
    if not mid:
        return ""
    name = TASKS_CHANNEL.lstrip("@")
    if re.fullmatch(r"[A-Za-z0-9_]{5,32}", name or ""):
        return f"https://t.me/{name}/{mid}"
    m = re.fullmatch(r"https?://t\.me/([A-Za-z0-9_]{5,32})/?", TASKS_CHANNEL_URL or "")
    if m:
        return f"https://t.me/{m.group(1)}/{mid}"
    chat_id = str(c.get("listing_chat_id") or TASKS_CHANNEL)
    if chat_id.startswith("-100"):
        return f"https://t.me/c/{chat_id[4:]}/{mid}"
    return ""


def latest_post_url(uid=None):
    """Link to the newest showcase post this user can still complete; falls back to the channel itself."""
    q = {"status": "active", "remaining": {"$gt": 0}, "admin_paused": {"$ne": True},
         "listing_message_id": {"$exists": True, "$ne": None}}
    for c in db.campaigns.find(q).sort("listed_at", -1).limit(25):
        if is_legacy(c):
            continue
        if uid is not None and (c.get("owner") == uid or db.completions.find_one({"uid": uid, "cid": c["_id"]})):
            continue
        url = post_url_of(c)
        if url:
            return url
    return tasks_channel_url()


def next_kb(lang, uid=None):
    """After a verified task: «Next task» opens the latest open post of the showcase channel."""
    from bot_tasks_claims import latest_post_url    # late binding: defined in a later part
    url = latest_post_url(uid)
    nxt = U(tb(lang, "b_next"), url, "success") if url else B(tb(lang, "b_next"), "earn", "success")
    return [[nxt, B(tb(lang, "b_acc"), "acc")], [B(tb(lang, "b_back"), "earn")]]


def on_claim(cq, uid, chat, mid, cid_s):
    from bot_tasks_reactions import consume_credit_for_claim    # late binding: defined in a later part
    from bot_growth_levels import progress_line    # late binding: defined in a later part
    lang = lang_of(db.users.find_one({"_id": uid}))
    try:
        cid = ObjectId(cid_s)
    except InvalidId:
        return ans(cq, tb(lang, "a_invalid"), True)
    c = db.campaigns.find_one({"_id": cid})
    u = db.users.find_one({"_id": uid}) or {}
    if not c or c["status"] != "active" or c["remaining"] <= 0:
        ans(cq, tb(lang, "a_no_capacity"), True)
        return show_task(lang, chat, mid)
    if is_legacy(c):
        return ans(cq, tb(lang, "a_legacy"), True)
    if campaign_needs_admin(c):
        if c.get("admin_paused"):
            return ans(cq, tb(lang, "a_paused"), True)
        status = bot_admin_status(c.get("chat_id"))
        if status is None:
            return ans(cq, tb(lang, "a_admin_unavail"), True)
        if not status:
            pause_for_admin_loss(c)
            return ans(cq, tb(lang, "a_paused_now"), True)
    if u.get("strikes", 0) >= STRIKE_LIMIT or c["owner"] == uid:
        return ans(cq, tb(lang, "a_cant"), True)
    if db.completions.find_one({"uid": uid, "cid": cid}):
        ans(cq, tb(lang, "a_dup"), True)
        return show_task(lang, chat, mid)
    ses = db.sessions.find_one({"_id": f"{uid}:{cid}"})
    if not ses:
        ans(cq, tb(lang, "a_open_first"), True)
        return show_task(lang, chat, mid)
    is_count = c.get("type") == "react" and c.get("mode") == "count"

    if c["type"] == "join":
        r = tg("getChatMember", chat_id=c["chat_id"], user_id=uid)
        if not r.get("ok"):
            return ans(cq, tb(lang, "a_check_unavail"), True)
        if not member_ok(r["result"]):
            return ans(cq, tb(lang, "a_not_member"), True)
    elif c["type"] == "react" and c.get("mode") == "auto":
        d = db.reacts.find_one({"_id": f"{c['chat_id']}:{c['mid']}:{uid}"})
        if not (d and d.get("on")):
            return ans(cq, tb(lang, "a_no_react"), True)
    elif is_count:
        now = time.time()
        window_min = float(c.get("window_min", 5))
        started = float(ses.get("task_started", float(ses.get("t", now)) - window_min * 60))
        deadline = float(ses.get("task_deadline", now))
        if now > deadline:
            return ans(cq, tb(lang, "a_window_over", window=fmt_win(lang, window_min)), True)
        if ses.get("baseline_total") is None or not ses.get("post_key"):
            return ans(cq, tb(lang, "a_no_baseline"), True)
        extra = {"post_key": ses["post_key"], "baseline_total": int(ses["baseline_total"]),
                 "baseline_at": float(ses.get("baseline_at", 0)), "task_started": started,
                 "task_deadline": deadline, "claim_expires": deadline, "day_key": f"d:{uid}:{day()}"}
        code, comp = grant(uid, c, "count_pending", extra=extra)
        if code != "ok":
            ans(cq, claim_alert(lang, code, uid), True)
            return show_task(lang, chat, mid)
        ans(cq, tb(lang, "a_count_pending"))
        if consume_credit_for_claim(comp):
            return view(chat, mid, H(str(t(lang, "count_ok")) + progress_line(uid, lang)), next_kb(lang, uid))
        return view(chat, mid, t(lang, "count_pending", reward=c["reward"], window=fmt_win(lang, window_min),
                                 grace=fmt_secs(lang, REACTION_UPDATE_GRACE)),
                    [[U(tb(lang, "b_back_target"), link_of(c), "primary")], [B(tb(lang, "b_back"), "earn")]])

    # Join / group-reaction are verified right now, and views after the waiting time: pay immediately.
    code, comp = grant(uid, c, "pending")
    if code != "ok":
        ans(cq, claim_alert(lang, code, uid), True)
        return show_task(lang, chat, mid)
    settle_instantly(comp, **({"verified_at": time.time(), "due": time.time()} if c["type"] == "view" else {}))
    ans(cq, tb(lang, "a_paid"))
    return view(chat, mid, H(str(t(lang, "task_paid", reward=c["reward"])) + progress_line(uid, lang)), next_kb(lang, uid))


def _channel_wait_result(cq, comp, lang, reward, until, c=None, inbot=False):
    """Waits (in a thread) for the claim to resolve. The channel button gets its result in a pop-up box (answered
    first, the moment the result is known); the progress bar runs in the bot chat in the background."""
    from bot_tasks_reactions import fail_count_claim    # late binding: defined in a later part
    dm = None
    ok = False
    try:
        r = send(comp["uid"], tb(lang, "claim_progress", bar=bar(0, 100), pct=0))   # needs a started bot; else skipped
        if r.get("ok"):
            dm = (comp["uid"], r["result"]["message_id"])
        start = time.time()
        span = max(until - start, 1.0)
        last = -1
        while time.time() < until:
            time.sleep(0.5)
            cur = db.completions.find_one({"_id": comp["_id"]})
            if not cur or cur.get("status") != "count_pending":
                break
            pct = min(95, int(100 * (time.time() - start) / span))
            if dm and pct // 20 != last and time.time() < until - 1:
                last = pct // 20
                tg("editMessageText", chat_id=dm[0], message_id=dm[1], parse_mode="HTML",
                   text=str(tb(lang, "claim_progress", bar=bar(pct, 100), pct=pct)))
        cur = db.completions.find_one({"_id": comp["_id"]})
        if cur and cur.get("status") == "count_pending":
            fail_count_claim(cur, "r_no_increase")                       # atomic: loses the race if it was just paid
            cur = db.completions.find_one({"_id": comp["_id"]})
        ok = bool(cur and cur.get("status") in ("settling", "paid", "pending"))   # a failed claim is deleted
    except Exception:
        log.exception("channel claim result")
    try:
        if cq:                                                            # answer FIRST: Telegram drops late answers
            res = ans(cq, tb(lang, "a_claim_ok", reward=reward) if ok else tb(lang, "a_claim_fail"), True)
            if not res.get("ok"):
                log.warning("claim result pop-up not delivered: %s", res.get("description"))
        if dm:
            tg("editMessageText", chat_id=dm[0], message_id=dm[1], parse_mode="HTML",
               text=str(tb(lang, "claim_progress_ok", bar=bar(100, 100), reward=reward)) if ok
               else str(tb(lang, "claim_progress_fail")))
    except Exception:
        log.exception("channel claim answer")

def channel_count_claim(cq, uid, lang, c, inbot=False):
    """Count-based reaction claim from the channel button. The button shows 'Checking…' while it works, the result
    arrives in a pop-up box, and (if the bot can message the user) a live progress bar runs in the bot chat without
    pulling the user out of the channel. inbot=True is the same check started from a bot link (no pop-up)."""
    from bot_tasks_reactions import consume_credit_for_claim, nudge_reaction, touch_post_active    # late binding: defined in a later part
    from bot_init_webhook import _req    # late binding: defined in a later part
    t0 = min(time.time(), getattr(_req, "t0", None) or time.time())   # the callback clock starts when the update arrived

    def say(text, alert=True):
        return send(uid, text) if inbot else ans(cq, text, alert)
    u = db.users.find_one({"_id": uid}) or {}
    if u.get("strikes", 0) >= STRIKE_LIMIT or c["owner"] == uid:
        return say(tb(lang, "a_cant"))
    if campaign_needs_admin(c):
        if c.get("admin_paused"):
            return say(tb(lang, "a_paused"))
        status = bot_admin_status(c.get("chat_id"))
        if status is None:
            return say(tb(lang, "a_admin_unavail"))
        if not status:
            pause_for_admin_loss(c)
            return say(tb(lang, "a_paused_now"))
    prior = db.completions.find_one({"uid": uid, "cid": c["_id"]})
    if prior:
        return say(tb(lang, "a_claim_wait" if prior.get("status") == "count_pending" else "a_dup"))
    snap = fresh_reaction_snapshot(c.get("chat_id"), c.get("mid"))
    if not snap:
        nudge_reaction(c.get("chat_id"), c.get("mid"))
        return say(tb(lang, "a_count_stale"))
    now = t0                                                              # the callback clock starts at the press
    wait = min(CHANNEL_WAIT_SEC, 7)                                       # failed checks need ~2 s more to wrap up; stay well inside Telegram's limit
    window_min = float(c.get("window_min", 5))
    extra = {"post_key": post_key(c["chat_id"], c["mid"]),
             "baseline_total": int(c.get("base_count", snap.get("total", 0))),
             "baseline_at": float(c.get("base_updated_at", snap.get("updated_at", now))),
             "task_started": now - window_min * 60, "task_deadline": now + wait,
             "claim_expires": now + wait, "day_key": f"d:{uid}:{day()}"}
    code, comp = grant(uid, c, "count_pending", extra=extra)
    if code != "ok":
        return say(claim_alert(lang, code, uid))
    if consume_credit_for_claim(comp):                                    # the increase was already recorded
        return say(tb(lang, "a_claim_ok", reward=c["reward"]), True) if not inbot else \
            send(uid, str(tb(lang, "claim_progress_ok", bar=bar(100, 100), reward=c["reward"])))
    touch_post_active(c.get("chat_id"), c.get("mid"), kick=True, min_gap=0)   # helper account reads this post right now
    threading.Thread(target=_channel_wait_result, args=(None if inbot else cq, comp, lang, c["reward"],
                                                         now + wait, c, inbot), daemon=True).start()


def channel_instant_claim(cq, uid, lang, c):
    """Join / group-reaction tasks are checked on the spot, so the claim button can verify them right in the channel
    and show the result in a pop-up (no trip to the bot)."""
    u = db.users.find_one({"_id": uid}) or {}
    if is_legacy(c):
        return ans(cq, tb(lang, "a_legacy"), True)
    if campaign_needs_admin(c):
        if c.get("admin_paused"):
            return ans(cq, tb(lang, "a_paused"), True)
        status = bot_admin_status(c.get("chat_id"))
        if status is None:
            return ans(cq, tb(lang, "a_admin_unavail"), True)
        if not status:
            pause_for_admin_loss(c)
            return ans(cq, tb(lang, "a_paused_now"), True)
    if u.get("strikes", 0) >= STRIKE_LIMIT or c["owner"] == uid:
        return ans(cq, tb(lang, "a_cant"), True)
    if db.completions.find_one({"uid": uid, "cid": c["_id"]}):
        return ans(cq, tb(lang, "a_dup"), True)
    is_view = c["type"] == "view"
    if c["type"] == "join":
        r = tg("getChatMember", chat_id=c["chat_id"], user_id=uid)
        if not r.get("ok"):
            return ans(cq, tb(lang, "a_check_unavail"), True)
        if not member_ok(r["result"]):
            return ans(cq, tb(lang, "a_not_member"), True)
    elif is_view:                                                     # the Mission button (bot link) must have been pressed
        ses = db.sessions.find_one({"_id": f"{uid}:{c['_id']}"})
        if not ses or time.time() - float(ses.get("t", 0) or 0) > 86400:
            return ans(cq, tb(lang, "a_mission_first"), True)
    else:
        d = db.reacts.find_one({"_id": f"{c['chat_id']}:{c['mid']}:{uid}"})
        if not (d and d.get("on")):
            return ans(cq, tb(lang, "a_no_react"), True)
    code, comp = grant(uid, c, "pending")
    if code != "ok":
        return ans(cq, claim_alert(lang, code, uid), True)
    settle_instantly(comp, **({"verified_at": time.time(), "due": time.time()} if is_view else {}))
    res = ans(cq, tb(lang, "a_paid"), True)                           # pop-up first, then the receipt in the bot chat
    try:
        send(uid, H(str(tb(lang, "claim_progress_ok", bar=bar(100, 100), reward=c["reward"]))))
    except Exception:
        log.exception("instant claim receipt")
    return res


def bot_count_claim(uid, chat, cid_s):
    """Deep link from the channel button of a count-based reaction task: verify right here with a progress bar."""
    u = db.users.find_one({"_id": uid}) or {}
    lang = lang_of(u)
    try:
        c = db.campaigns.find_one({"_id": ObjectId(cid_s)})
    except (InvalidId, TypeError):
        c = None
    if not c or c.get("status") != "active" or int(c.get("remaining", 0)) <= 0:
        return send(chat, t(lang, "e_no_capacity"), main_kb(lang, uid))
    if not (c.get("type") == "react" and c.get("mode") == "count"):
        return open_linked_task(uid, chat, cid_s)
    prior = db.completions.find_one({"uid": uid, "cid": c["_id"]})
    if prior and (prior.get("status") == "count_pending" or time.time() - float(prior.get("t", 0) or 0) < 180):
        return None          # the channel button just started this claim: its progress message is already in this chat
    return channel_count_claim(None, uid, lang, c, inbot=True)


def open_linked_task(uid, chat, cid_s):
    from bot_tasks_reactions import touch_post_active    # late binding: defined in a later part
    u = db.users.find_one({"_id": uid}) or {}
    lang = lang_of(u)
    try:
        cid = ObjectId(cid_s)
    except (InvalidId, TypeError):
        return send(chat, t(lang, "e_link_invalid"), main_kb(lang, uid))
    c = db.campaigns.find_one({"_id": cid})
    if not c or c.get("status") != "active" or int(c.get("remaining", 0)) <= 0:
        return send(chat, t(lang, "e_no_capacity"), main_kb(lang, uid))
    if is_legacy(c):
        return send(chat, t(lang, "e_legacy"), main_kb(lang, uid))
    showcase = [[U(tb(lang, "b_back_showcase"), tasks_channel_url(), "primary")]] if tasks_channel_url() else main_kb(lang, uid)
    if campaign_needs_admin(c):
        if c.get("admin_paused"):
            return send(chat, t(lang, "e_paused"), showcase)
        status = bot_admin_status(c.get("chat_id"))
        if status is None:
            return send(chat, t(lang, "e_admin_unavail"), main_kb(lang, uid))
        if not status:
            pause_for_admin_loss(c)
            return send(chat, t(lang, "e_paused_now"), main_kb(lang, uid))
    if c.get("owner") == uid:
        return send(chat, t(lang, "e_own"), main_kb(lang, uid))
    if db.completions.find_one({"uid": uid, "cid": cid}):
        return send(chat, t(lang, "e_done_before"), showcase)
    if u.get("strikes", 0) >= STRIKE_LIMIT:
        return send(chat, t(lang, "e_strikes"), main_kb(lang, uid))
    if c.get("type") == "react" and c.get("mode") == "count":
        touch_post_active(c.get("chat_id"), c.get("mid"), kick=True, min_gap=20)
        snap = fresh_reaction_snapshot(c.get("chat_id"), c.get("mid"))
        if not snap:
            return send(chat, t(lang, "e_count_stale"), main_kb(lang, uid))
        now = time.time()
        window_min = float(c.get("window_min", 5))
        ses = {"t": now, "task_started": now - window_min * 60, "task_deadline": claim_deadline(window_min, now),
               "baseline_total": int(c.get("base_count", snap.get("total", 0))),
               "baseline_at": float(c.get("base_updated_at", snap.get("updated_at", now))),
               "post_key": post_key(c["chat_id"], c["mid"])}
    else:
        ses = {"t": time.time()}
    db.sessions.update_one({"_id": f"{uid}:{cid}"}, {"$set": ses}, upsert=True)
    if c.get("type") == "view":                                   # one button only: go and view, then claim in the channel
        return send(chat, tb(lang, "claim_view_page"), [[U(tb(lang, "b_view"), link_of(c), "primary")]])
    reacted = tb(lang, "claim_reacted") if c.get("type") == "react" else ""
    return send(chat, t(lang, "claim_page", reacted=reacted),
                [[B(tb(lang, "b_done"), f"c:{cid}", "success")],
                 [U(tb(lang, "b_back_target"), link_of(c), "primary")]])