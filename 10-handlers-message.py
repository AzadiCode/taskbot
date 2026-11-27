# -*- coding: utf-8 -*-
"""روتر پیام‌های خصوصی: /start و دیپ‌لینک‌ها، دستورها، وضعیت‌های ویزارد و مسیریابی به admin_cmd.
فقط مسیریابی است؛ منطق در فایل‌های مربوط. callback_data و state stepها عیناً حفظ شوند.
Private-message router: /start deep links, commands, wizard states, admin command routing. Routing only."""

import re
from bot_core_config import ADMINS, BRAND, BRAND_FA
from bot_core_db import db, track_user_event
from bot_core_tg import B, W, miniapp_url, send
from bot_text_i18n import LANG_PICK, admin_text, lang_of, t, tb
from bot_ui_keyboards import cancel_kb, home_kb, lang_kb, main_kb
from bot_ui_screens import help_text, menu_text, ref_text
from bot_users_accounts import ensure_user
from bot_users_referral import invite_admin_cmd, invite_send_banner, ref_kb, ref_register
from bot_tasks_claims import bot_count_claim, open_linked_task
from bot_order_flow import on_state_text, send_order_screen
from bot_growth_fun import gift_claim
from bot_growth_leaderboard import lb_screen
from bot_growth_broadcast import admin_bc_text
from bot_admin_screens import admin_apply_point_delta, admin_cmd, admin_search_results, admin_user_detail, admin_users_screen, ub_admin_text


# ═════════════════════════════ Update routing ═════════════════════════════
def on_message(msg):
    if msg["chat"]["type"] != "private" or "from" not in msg:
        return
    uid, chat = msg["from"]["id"], msg["chat"]["id"]
    existed = db.users.find_one({"_id": uid}, {"_id": 1}) is not None
    u = ensure_user(msg["from"])
    lang = lang_of(u)
    text = (msg.get("text") or "").strip()
    event_action = "command" if text.startswith("/") else ("text" if text else "message")
    event_detail = text.split()[0][:40] if text.startswith("/") else (db.states.find_one({"_id": uid}) or {}).get("step", "message")
    track_user_event(uid, event_action, event_detail)
    if u.get("banned") and uid not in ADMINS:
        return send(chat, admin_text(lang, "⛔ Your access to this bot has been disabled.\nThink it's a mistake? Please contact the bot admin.",
                                     "⛔ دسترسی شما به این ربات غیرفعال شده است.\nاگر فکر می‌کنید اشتباهی رخ داده، با مدیر ربات در تماس باش."))

    if not text and uid in ADMINS and msg.get("photo") and (msg.get("caption") or "").lower().startswith("/inviteimage"):
        return invite_admin_cmd(msg, uid, chat, lang)
    if text.startswith("/"):
        parts = text[1:].split()
        cmd, args = (parts[0].split("@")[0].lower() if parts else ""), parts[1:]
        if cmd in ("start", "menu"):
            db.states.delete_one({"_id": uid})
            if cmd == "start" and args and args[0].startswith("task_"):
                return open_linked_task(uid, chat, args[0][5:])
            if cmd == "start" and args and args[0].startswith("claim_"):
                return bot_count_claim(uid, chat, args[0][6:])
            if cmd == "start" and args and args[0] == "order":
                return send_order_screen(chat, lang)
            if cmd == "start" and args and args[0].startswith("ref_") and not existed:
                ref_register(uid, args[0][4:], msg["from"].get("first_name"))
            if cmd == "start" and not existed:
                return send(chat, LANG_PICK, lang_kb())          # first contact: English first, then Persian
            return send(chat, menu_text(u), main_kb(lang, uid))
        if cmd in ("app", "miniapp", "open"):
            return send(chat, t(lang, "app_open", brand=(BRAND_FA if lang == "fa" else BRAND)), [[W(tb(lang, "b_app"), miniapp_url(), "primary")], [B(tb(lang, "b_menu"), "home")]])
        if cmd == "help":
            return send(chat, help_text(lang), home_kb(lang))
        if cmd in ("invite", "ref"):
            return send(chat, ref_text(u), ref_kb(uid, lang))
        if cmd == "banner":
            invite_send_banner(uid, lang)
            return None
        if uid in ADMINS and cmd in ("inviteimage", "invitetext", "invitereset"):
            return invite_admin_cmd(msg, uid, chat, lang)
        if cmd in ("language", "lang"):
            return send(chat, LANG_PICK, lang_kb())
        if cmd == "gift":
            text_, kb_, _ = gift_claim(uid, lang)
            return send(chat, text_, kb_)
        if cmd in ("top", "leaderboard"):
            text_, kb_ = lb_screen(uid, lang)
            return send(chat, text_, kb_)
        if uid in ADMINS:
            return admin_cmd(uid, chat, cmd, args, lang)
        return send(chat, menu_text(u), main_kb(lang, uid))

    st = db.states.find_one({"_id": uid})
    if st and st.get("step") in ("ub_phone", "ub_code", "ub_pw", "ub_qrpw") and uid in ADMINS and text:
        return ub_admin_text(uid, chat, text, st, msg.get("message_id"))
    if st and st.get("step") == "admin_bc" and uid in ADMINS and text:
        return admin_bc_text(uid, chat, lang, text, st)
    if st and st.get("step") in ("admin_search", "admin_points") and uid in ADMINS and text:
        step = st.get("step")
        db.states.delete_one({"_id": uid})
        if step == "admin_search":
            matches = admin_search_results(text)
            return admin_users_screen(chat, lang, 0, search_results=matches)
        target = int((st.get("d") or {}).get("target", 0))
        if not re.fullmatch(r"[+-]?\d+", text):
            return send(chat, admin_text(lang, "Invalid number. Open the user profile and retry.", "عدد نامعتبر است. پروفایل کاربر را باز کنید و دوباره تلاش کنید."),
                        [[B("↩️ پروفایل" if lang == "fa" else "↩️ Profile", f"ad:user:{target}")]])
        delta = int(text)
        ok = admin_apply_point_delta(uid, target, delta)
        track_user_event(target, "admin_points", f"admin={uid}, delta={delta}, ok={ok}")
        if ok:
            return admin_user_detail(chat, lang, target)
        return send(chat, admin_text(lang, "Adjustment failed. Check the amount and user's current balance.", "تغییر انجام نشد؛ مقدار و موجودی فعلی کاربر را بررسی کنید."),
                    [[B("↩️ پروفایل" if lang == "fa" else "↩️ Profile", f"ad:user:{target}")]])
    if st and st.get("step") == "link" and msg.get("forward_origin"):
        origin = msg.get("forward_origin") or {}
        if origin.get("type") == "channel":
            source = origin.get("chat") or {}
            if source.get("username") and origin.get("message_id"):
                # The post link is built from the forward metadata, so the user need not copy it.
                return on_state_text(uid, chat, f"https://t.me/{source['username']}/{origin['message_id']}", st, lang)
            return send(chat, t(lang, "err_forward_noid"), cancel_kb(lang))
        if origin.get("type") == "chat":
            return send(chat, t(lang, "err_forward_group"), cancel_kb(lang))
        return send(chat, t(lang, "err_forward_other"), cancel_kb(lang))
    if st and text:
        return on_state_text(uid, chat, text, st, lang)
    if st:
        return send(chat, t(lang, "e_answer_prev"), cancel_kb(lang))
    send(chat, menu_text(u), main_kb(lang, uid))