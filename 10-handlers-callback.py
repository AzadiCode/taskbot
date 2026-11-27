# -*- coding: utf-8 -*-
"""روتر کال‌بک‌های شیشه‌ای (data == / startswith الگوها): منو، تسک، سفارش، ادمین و رشد.
الگوی callback_dataها هرگز تغییر نکند — پیام‌های قدیمی چت‌ها به همین الگو وابسته‌اند.
Inline-callback router (data == / startswith patterns): menu, tasks, orders, admin, growth. Callback patterns are frozen."""

from bson.errors import InvalidId
from bson import ObjectId
import html
import time
from bot_core_config import ADMINS, TASKS_CHANNEL
from bot_core_db import db, track_user_event
from bot_core_tg import B, U, ans, bot_deep_link, tasks_channel_url, view
from bot_text_i18n import H, LANG_PICK, _rtl, admin_text, lang_of, t, tb
from bot_ui_keyboards import acc_kb, campaigns_kb, home_kb, lang_kb, main_kb
from bot_ui_screens import acc_text, help_text, menu_text, ref_text
from bot_users_accounts import add_points, ensure_user, set_state
from bot_users_referral import ref_kb
from bot_campaigns_listing import refresh_campaign_listing
from bot_tasks_claims import channel_count_claim, channel_instant_claim, on_claim, required_channel_member, show_join_required
from bot_tasks_reactions import reaction_watch_text
from bot_order_flow import after_admin_step, cancel_campaign, choose_reaction_window, confirm_new, pick_type, render_my, skip_desc, start_new
from bot_growth_broadcast import admin_bc_callback, growth_stats_text
from bot_growth_repost import admin_repost_callback
from bot_growth_jobs import growth_callback
from bot_admin_screens import admin_campaigns_screen, admin_events_screen, admin_home, admin_stats_text, admin_user_detail, admin_user_ledger, admin_users_screen, ub_admin_callback


def on_callback(cq):
    uid, data = cq["from"]["id"], cq.get("data", "")
    m = cq.get("message") or {}
    chat, mid = (m.get("chat") or {}).get("id"), m.get("message_id")
    u = ensure_user(cq["from"])
    track_user_event(uid, "callback", data[:100])
    if not chat:
        return ans(cq)
    if u.get("banned") and uid not in ADMINS:
        return ans(cq, "Access disabled" if lang_of(u) != "fa" else "دسترسی غیرفعال است", True)

    if data.startswith("lg:"):                                   # language selection
        choice = data[3:] if data[3:] in ("en", "fa") else "en"
        db.users.update_one({"_id": uid}, {"$set": {"lang": choice}})
        u["lang"] = choice
        ans(cq)
        db.states.delete_one({"_id": uid})
        if not u.get("onboarded") and time.time() - float(u.get("joined", 0) or 0) < 3600:      # first run: guided welcome
            db.users.update_one({"_id": uid}, {"$set": {"onboarded": True}})
            bonus = t(choice, "g_welcome_bonus", n=u["ref_welcome"]) if u.get("ref_welcome") else H("")
            return view(chat, mid, H(str(menu_text(u)) + str(bonus)), main_kb(choice, uid))
        return view(chat, mid, menu_text(u), main_kb(choice, uid))

    lang = lang_of(u)
    if data == "lang":
        ans(cq)
        return view(chat, mid, LANG_PICK, lang_kb())
    if data == "noop":
        return ans(cq)
    if data == "home":
        ans(cq)
        db.states.delete_one({"_id": uid})
        return view(chat, mid, menu_text(u), main_kb(lang, uid))
    if data == "help":
        ans(cq)
        return view(chat, mid, help_text(lang), home_kb(lang))
    if data == "acc":
        ans(cq)
        return view(chat, mid, acc_text(u), acc_kb(lang, uid))
    if growth_callback(cq, uid, u, lang, chat, mid, data):
        return
    if data == "campaigns":
        ans(cq)
        return view(chat, mid, "<b>🛒 " + ("Orders" if lang == "en" else "سفارش‌ها") + "</b>\n\n" +
                    ("Start a new order or check the status of the ones you already have." if lang == "en" else "سفارش جدید ثبت کن یا وضعیت سفارش‌های قبلی را ببین."),
                    campaigns_kb(lang, uid))
    if data in ("earn", "earn_check"):
        if not TASKS_CHANNEL or not tasks_channel_url():
            ans(cq)
            return view(chat, mid, t(lang, "earn_unset"), [[B(tb(lang, "b_menu"), "home")]])
        member = required_channel_member(uid)
        if member is None:
            ans(cq)
            msg = ("⚠️ بررسی عضویت این لحظه ممکن نیست. مطمئن شو ربات در کانال تسک‌ها ادمین است، بعد دوباره تلاش کن."
                   if lang == "fa" else "⚠️ Membership could not be checked right now. Make sure the bot is an administrator in the task channel, then try again.")
            return view(chat, mid, H(_rtl(msg) if lang == "fa" else msg),
                        [[B("🔄 بررسی دوباره" if lang == "fa" else "🔄 Try again", "earn_check")],
                         [B(tb(lang, "b_menu"), "home")]])
        if not member:
            ans(cq)
            return show_join_required(lang, chat, mid)
        # Member: no intermediate message is rendered. Telegram clients may only open arbitrary
        # callback URLs when the bot's custom-URL feature is enabled; keep a URL-button fallback.
        opened = ans(cq, url=tasks_channel_url())
        if not opened.get("ok"):
            return view(chat, mid, t(lang, "earn"),
                        [[U(tb(lang, "b_showcase"), tasks_channel_url(), "primary")],
                         [B(tb(lang, "b_back"), "home")]])
        return
    if data.startswith("ad:"):
        if uid not in ADMINS:
            return ans(cq, "Access denied" if lang != "fa" else "دسترسی مجاز نیست", True)
        parts = data.split(":")
        action = parts[1] if len(parts) > 1 else "home"
        ans(cq)
        if action == "home":
            db.states.delete_one({"_id": uid})
            return admin_home(chat, lang, mid)
        if action == "ub":
            if len(parts) == 2:
                db.states.delete_one({"_id": uid})
            return ub_admin_callback(uid, chat, mid, parts[2:])
        if action == "stats":
            return view(chat, mid, H(str(admin_stats_text(lang)) + str(growth_stats_text(lang))), [[B("↩️ پنل" if lang == "fa" else "↩️ Panel", "ad:home")]])
        if action == "users":
            off = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 0
            return admin_users_screen(chat, lang, off, mid)
        if action == "search":
            set_state(uid, "admin_search", {})
            prompt = ("🔎 شناسه عددی، نام کاربری یا بخشی از نام کاربر را بفرستید:" if lang == "fa"
                      else "🔎 Send a numeric ID, username, or part of the user's name:")
            return view(chat, mid, admin_text(lang, prompt, prompt),
                        [[B("لغو" if lang == "fa" else "Cancel", "ad:home")]])
        if action == "user" and len(parts) > 2 and parts[2].isdigit():
            return admin_user_detail(chat, lang, int(parts[2]), mid)
        if action == "toggle" and len(parts) > 2 and parts[2].isdigit():
            target = int(parts[2])
            if target in ADMINS:
                return view(chat, mid, admin_text(lang, "Admin accounts cannot be blocked.", "حساب مدیر را نمی‌توان مسدود کرد."),
                            [[B("↩️ پروفایل" if lang == "fa" else "↩️ Profile", f"ad:user:{target}")]])
            target_user = db.users.find_one({"_id": target})
            if not target_user:
                return view(chat, mid, admin_text(lang, "User not found.", "کاربر پیدا نشد."), [[B("↩️ کاربران" if lang == "fa" else "↩️ Users", "ad:users:0")]])
            if target_user.get("banned"):
                db.users.update_one({"_id": target}, {"$set": {"banned": False}, "$unset": {"ban_reason": "", "banned_at": ""}})
                track_user_event(target, "admin_unban", str(uid))
            else:
                db.users.update_one({"_id": target}, {"$set": {"banned": True, "ban_reason": f"admin:{uid}", "banned_at": time.time()}})
                track_user_event(target, "admin_ban", str(uid))
            return admin_user_detail(chat, lang, target, mid)
        if action == "points" and len(parts) > 2 and parts[2].isdigit():
            target = int(parts[2])
            set_state(uid, "admin_points", {"target": target})
            prompt = (f"مقدار امتیاز را با علامت بفرستید؛ مثلاً <code>+50</code> یا <code>-20</code>. کسر امتیاز بیشتر از موجودی مجاز نیست.\n\nکاربر: <code>{target}</code>" if lang == "fa" else
                      f"Send a signed point adjustment, e.g. <code>+50</code> or <code>-20</code>. A deduction cannot exceed the balance.\n\nUser: <code>{target}</code>")
            return view(chat, mid, H(_rtl(prompt) if lang == "fa" else prompt), [[B("لغو" if lang == "fa" else "Cancel", f"ad:user:{target}")]])
        if action == "strikes" and len(parts) > 2 and parts[2].isdigit():
            target = int(parts[2])
            db.users.update_one({"_id": target}, {"$set": {"strikes": 0}})
            track_user_event(target, "admin_reset_strikes", str(uid))
            return admin_user_detail(chat, lang, target, mid)
        if action == "ledger" and len(parts) > 2 and parts[2].isdigit():
            return admin_user_ledger(chat, lang, int(parts[2]), mid)
        if action == "events" and len(parts) > 2 and parts[2].isdigit():
            return admin_events_screen(chat, lang, int(parts[2]), mid=mid)
        if action == "eventspage" and len(parts) > 3 and parts[2].isdigit() and parts[3].isdigit():
            return admin_events_screen(chat, lang, int(parts[2]), offset=int(parts[3]), mid=mid)
        if action == "recent":
            off = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 0
            return admin_events_screen(chat, lang, offset=off, mid=mid)
        if action in ("bc", "bcs", "bcgo"):
            return admin_bc_callback(chat, lang, mid, uid, parts)
        if action in ("rp", "rpt", "rpv", "rprun"):
            return admin_repost_callback(chat, lang, mid, uid, parts)
        if action == "campaigns":
            off = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 0
            return admin_campaigns_screen(chat, lang, off, mid)
        if action == "stop" and len(parts) > 2:
            try:
                cid = ObjectId(parts[2])
            except InvalidId:
                cid = None
            camp = db.campaigns.find_one({"_id": cid, "status": "active"}) if cid else None
            if not camp:
                return view(chat, mid, admin_text(lang, "Active order not found.", "سفارش فعال پیدا نشد."), [[B("↩️ سفارش‌ها" if lang == "fa" else "↩️ Orders", "ad:campaigns:0")]])
            title = html.escape(str(camp.get("title") or camp.get("uname") or camp.get("type") or cid))[:70]
            prompt = (f"<b>توقف سفارش؟</b>\n\n{title}\nشناسه: <code>{cid}</code>\nامتیاز باقی‌مانده به مالک بازگردانده می‌شود." if lang == "fa" else
                      f"<b>Stop this order?</b>\n\n{title}\nID: <code>{cid}</code>\nUnused points will be refunded to its owner.")
            return view(chat, mid, H(_rtl(prompt) if lang == "fa" else prompt),
                        [[B("بله، توقف" if lang == "fa" else "Yes, stop", f"ad:confirmstop:{cid}", "danger")],
                         [B("لغو" if lang == "fa" else "Cancel", "ad:campaigns:0")]])
        if action == "confirmstop" and len(parts) > 2:
            try:
                cid = ObjectId(parts[2])
            except InvalidId:
                cid = None
            camp = db.campaigns.find_one({"_id": cid, "status": "active"}) if cid else None
            if not camp:
                return view(chat, mid, admin_text(lang, "Active order not found.", "سفارش فعال پیدا نشد."), [[B("↩️ سفارش‌ها" if lang == "fa" else "↩️ Orders", "ad:campaigns:0")]])
            changed = db.campaigns.update_one({"_id": cid, "status": "active"}, {"$set": {"status": "cancelled"}})
            if changed.modified_count:
                refund = int(camp.get("remaining", 0)) * int(camp.get("cost", 0))
                if refund:
                    add_points(camp["owner"], refund, "refund", cid)
                track_user_event(camp["owner"], "admin_campaign_stop", f"campaign={cid}, admin={uid}")
                track_user_event(uid, "admin_campaign_stop", str(cid))
                refresh_campaign_listing(cid)
            return admin_campaigns_screen(chat, lang, 0, mid)
        return admin_home(chat, lang, mid)

    if data == "ref":
        ans(cq)
        return view(chat, mid, ref_text(u), ref_kb(uid, lang))

    if data.startswith("rp:"):                                   # "Claim reward" button under a showcase post
        try:
            cid = ObjectId(data[3:])
        except (InvalidId, TypeError):
            return ans(cq, tb(lang, "a_task_id_bad"), True)
        c = db.campaigns.find_one({"_id": cid})
        if not c or c.get("status") != "active" or int(c.get("remaining", 0)) <= 0:
            return ans(cq, tb(lang, "a_inactive"), True)
        if c.get("type") == "react" and c.get("mode") == "count":
            return channel_count_claim(cq, uid, lang, c)             # progress bar goes to the user's chat with the bot, no /start needed
        if c.get("type") in ("join", "view") or (c.get("type") == "react" and c.get("mode") == "auto"):
            return channel_instant_claim(cq, uid, lang, c)            # verified on the spot, result in a pop-up
        deep = bot_deep_link(cid)                                     # view / other tasks need the bot (waiting time)
        if not deep:
            return ans(cq, tb(lang, "a_no_deeplink"), True)
        return ans(cq, url=deep)                                 # opens the bot deep link directly in Telegram

    if data.startswith("c:"):
        return on_claim(cq, uid, chat, mid, data[2:])
    if data == "new":
        return start_new(cq, lang, chat, mid)
    if data.startswith("nt:"):
        return pick_type(cq, uid, lang, chat, mid, data[3:])
    if data == "ds":
        return skip_desc(cq, uid, lang, chat, mid)
    if data.startswith("na:"):
        return after_admin_step(cq, uid, lang, chat, mid, data[3:])
    if data == "ok":
        return confirm_new(cq, uid, lang, chat, mid)
    if data == "my":
        if not db.campaigns.find_one({"owner": uid}, {"_id": 1}):
            return ans(cq, tb(lang, "a_my_empty"), True)
        ans(cq)
        return render_my(uid, lang, chat, mid)
    if data == "rwatch":
        ans(cq)
        return view(chat, mid, reaction_watch_text(uid, lang),
                    [[B(tb(lang, "b_refresh"), "rwatch", "primary")], [B(tb(lang, "b_back"), "my")]])
    if data.startswith("rw:"):
        return choose_reaction_window(cq, uid, lang, chat, mid, data[3:])
    if data.startswith("x:"):
        return cancel_campaign(cq, uid, lang, chat, mid, data[2:], False)
    if data.startswith("xy:"):
        return cancel_campaign(cq, uid, lang, chat, mid, data[3:], True)
    ans(cq)