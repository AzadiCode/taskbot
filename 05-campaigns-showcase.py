# -*- coding: utf-8 -*-
# 05-campaigns-showcase.py — کارت‌های ویترین کانال: ساخت، انتشار، به‌روزرسانی
# ویرایش این فایل وقتی: ظاهر پست ویترین
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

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
    """Public post: concise Persian block first, then English translation."""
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
    progress = H(f"<code>{bar(done, total, 12)}</code> <b>{pct}%</b> · <code>{done}/{total}</code>")
    reposted = bool(c.get("reposted"))
    tag = (lambda lg: H(" · ♻️ <i>" + tb(lg, "tag_repost") + "</i>")) if reposted else H("")
    state = (lambda lg: tb(lg, state_key) + (" ♻️" if reposted and state_key == "st_active" else ""))
    ty = lambda lg: tn(lg, typ) if typ in TYPES else tb(lg, "campaign_fallback")
    common = dict(target=ctitle(c), desc=desc_html(c), reward=c.get("reward", 0), remaining=remaining, progress=progress, tag=tag, state=state)

    def block(key, lang):
        return str(t(lang, key, type=ty(lang), instruction=t(lang, ins, window=fmt_win(lang, c.get("window_min", 5))), **common))
    # Persian first; the English translation sits inside a collapsed (expandable) quote
    return block("listing", "fa") + "\n<blockquote expandable>" + block("listing_q", "en") + "</blockquote>"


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
    rows = [U(bi_btn("b_target"), mission_url, "primary")]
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
