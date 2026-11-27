# -*- coding: utf-8 -*-
"""ویترین عمومی: ساخت متن/کیبورد پست کانال، publish/refresh، توقف ادمین‌خورده و پایش دوره‌ای دسترسی ربات.
پست‌ها دوزبانه‌اند (فارسی اول، انگلیسی در نقل‌قول جمع‌شونده) و دکمه‌هایشان فقط فارسی با callback_data ثابت است.
Public showcase: listing text/keyboard, publish/refresh, admin-loss pause + periodic bot-access monitor."""

import time
from bot_core_config import ADMIN_MONITOR_INTERVAL, TASKS_CHANNEL, TYPES, fmt_win
from bot_core_app import log
from bot_core_db import db
from bot_core_tg import B, U, bot_admin_status, bot_deep_link, link_of, tg
from bot_text_i18n import H, K, bi_btn, notify, t, tb, tn
from bot_ui_keyboards import order_button_row
from bot_ui_screens import bar, ctitle, desc_html

_last_admin_check = 0.0    # shared state lives here (rebound via global in monitor_campaign_admins)



# ═════════════════════════════ Showcase (public, bilingual) ═════════════════════════════
def campaign_needs_admin(c):
    if not c:
        return False
    required = c.get("admin_required")
    if required is None:
        required = c.get("type") == "join" or (c.get("type") == "react" and c.get("mode") == "auto")
    return bool(required and (c.get("type") == "join" or (c.get("type") == "react" and c.get("mode") == "auto")))


def is_legacy(c):
    return c.get("type") == "react" and c.get("mode") not in ("auto", "count")


def campaign_state_key(c):
    remaining = max(0, int(c.get("remaining", 0)))
    if c.get("status") == "cancelled":
        return "st_cancelled"
    if is_legacy(c):
        return "st_legacy"
    if c.get("admin_paused") and campaign_needs_admin(c):
        return "st_admin_paused"
    if c.get("status") == "active" and remaining:
        return "st_active"
    return "st_full"


def campaign_listing_text(c):
    """Public post: bilingual — Persian card first, English translation in a collapsed (expandable) quote."""
    typ = c.get("type")
    remaining = max(0, int(c.get("remaining", 0)))
    if typ == "react" and c.get("mode") == "count":
        ins = "ins_count"
    elif typ == "react" and c.get("mode") == "auto":
        ins = "ins_react"
    elif typ == "join":
        ins = "ins_join"
    elif typ == "view":
        ins = "ins_view"
    else:
        ins = "ins_other"
    state_key = campaign_state_key(c)
    if state_key == "st_full":
        ins = "ins_done"
    total = max(int(c.get("target") or 0), remaining, 1)
    done = total - remaining
    pct = round(100 * done / total)
    progress = H(f"{done}/{total} ({pct}%)")
    reposted = bool(c.get("reposted"))
    tag = (lambda lg: H(" · ♻️ <i>" + tb(lg, "tag_repost") + "</i>")) if reposted else H("")
    state = (lambda lg: tb(lg, state_key) + (" ♻️" if reposted and state_key == "st_active" else ""))
    ty = lambda lg: tn(lg, typ) if typ in TYPES else tb(lg, "campaign_fallback")
    common = dict(target=ctitle(c), desc=desc_html(c), reward=c.get("reward", 0), remaining=remaining, progress=progress, tag=tag, state=state)

    def block(key, lang):
        return str(t(lang, key, type=ty(lang), instruction=t(lang, ins, window=fmt_win(lang, c.get("window_min", 5))), **common))
    # Persian first (channel audience is Persian); the English translation sits inside a collapsed quote
    return block("listing", "fa") + "\n<blockquote expandable>🌐 " + block("listing_q", "en") + "</blockquote>"


def campaign_listing_keyboard(c):
    order_row = order_button_row()
    if is_legacy(c):
        return [[B(bi_btn("b_legacy"), "noop")]] + ([order_row] if order_row else [])
    available = (c.get("status") == "active" and int(c.get("remaining", 0)) > 0
                 and not (c.get("admin_paused") and campaign_needs_admin(c)))
    if not available:
        return [[B(bi_btn("b_full"), "noop", "danger")]] + ([order_row] if order_row else [])
    mission_url = link_of(c)
    if c.get("type") == "view" and bot_deep_link(c.get("_id")):         # view tasks: the press must be recorded by the bot
        mission_url = bot_deep_link(c["_id"])
    # action-specific label so the button states what to do (JFJ style: «● ویو ● ری اکت»)
    if c.get("type") == "join":
        go_label = tb("fa", "b_join_channel")            # «📢 عضویت در کانال»
    elif c.get("type") == "view":
        go_label = tb("fa", "b_view")                     # «👁️ دیدن پست»
    elif typ in TYPES:
        go_label = tn("fa", typ)                          # e.g. «❤️‍🔥 واکنش» for react
    else:
        go_label = tb("fa", "b_target")
    rows = [U(go_label, mission_url, "primary")]
    if bot_deep_link(c.get("_id")):
        rows.append(B(bi_btn("b_claim"), f"rp:{c['_id']}", "success"))
    return [rows] + ([order_row] if order_row else [])


def publish_campaign(c):
    """Publish to the public showcase channel; a task that is not listed cannot be completed."""
    if not TASKS_CHANNEL:
        log.warning("TASKS_CHANNEL is not set; campaign %s was not published", c.get("_id"))
        return False
    r = tg("sendMessage", chat_id=TASKS_CHANNEL, text=campaign_listing_text(c), parse_mode="HTML",
           disable_web_page_preview=True, reply_markup={"inline_keyboard": campaign_listing_keyboard(c)})
    if not r.get("ok"):
        log.error("publish_campaign failed for %s: %s", c.get("_id"), r.get("description"))
        return False
    res = r.get("result", {})
    db.campaigns.update_one({"_id": c["_id"]}, {"$set": {"listing_chat_id": res.get("chat", {}).get("id"),
                                                          "listing_message_id": res.get("message_id"),
                                                          "listed_at": time.time()}})
    return True


def refresh_campaign_listing(cid):
    c = db.campaigns.find_one({"_id": cid})
    if not c or not c.get("listing_chat_id") or not c.get("listing_message_id"):
        return
    r = tg("editMessageText", chat_id=c["listing_chat_id"], message_id=c["listing_message_id"],
           text=campaign_listing_text(c), parse_mode="HTML", disable_web_page_preview=True,
           reply_markup={"inline_keyboard": campaign_listing_keyboard(c)})
    if not r.get("ok") and "not modified" not in str(r.get("description", "")).lower():
        log.warning("refresh_campaign_listing failed cid=%s: %s", cid, r.get("description"))


# ═════════════════════════════ Admin-access monitoring ═════════════════════════════
def pause_for_admin_loss(c):
    db.campaigns.update_one({"_id": c["_id"], "status": "active"},
                            {"$set": {"admin_paused": True, "admin_lost_at": time.time()}})
    refresh_campaign_listing(c["_id"])
    notify(c.get("owner"), "n_admin_lost", title=ctitle(c) or K("campaign_fallback"))


def monitor_campaign_admins(now=None):
    """Periodic admin check for join and group-reaction campaigns; an API error never changes state."""
    global _last_admin_check
    now = time.time() if now is None else now
    if now - _last_admin_check < max(15, ADMIN_MONITOR_INTERVAL):
        return
    _last_admin_check = now
    query = {"status": "active", "$and": [
        {"$or": [{"admin_required": True}, {"admin_required": {"$exists": False}}]},
        {"$or": [{"type": "join"}, {"type": "react", "mode": "auto"}]}]}
    for c in db.campaigns.find(query).sort([("admin_checked_at", 1)]).limit(100):
        state = bot_admin_status(c.get("chat_id"))
        if state is None:
            continue
        paused = bool(c.get("admin_paused"))
        if state and paused:
            db.campaigns.update_one({"_id": c["_id"], "status": "active"},
                                    {"$set": {"admin_paused": False, "admin_checked_at": now, "admin_restored_at": now},
                                     "$unset": {"admin_lost_at": ""}})
            refresh_campaign_listing(c["_id"])
            notify(c.get("owner"), "n_admin_restored", title=ctitle(c) or K("campaign_fallback"))
        elif not state and not paused:
            db.campaigns.update_one({"_id": c["_id"], "status": "active"},
                                    {"$set": {"admin_paused": True, "admin_checked_at": now, "admin_lost_at": now}})
            refresh_campaign_listing(c["_id"])
            notify(c.get("owner"), "n_admin_lost", title=ctitle(c) or K("campaign_fallback"))
        else:
            db.campaigns.update_one({"_id": c["_id"], "status": "active"}, {"$set": {"admin_checked_at": now}})