# -*- coding: utf-8 -*-
# 08-router-growth.py — روتر دکمه‌های بخش رشد (هدیه، گردونه، جدول، ...)
# ویرایش این فایل وقتی: دکمه‌ی جدید بخش رشد
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

# ───────────────────────── callback router for the new screens ─────────────────────────
def growth_callback(cq, uid, u, lang, chat, mid, data):
    """Returns True when the callback belongs to the growth engine."""
    if data == "gift":
        text, kb, toast = gift_claim(uid, lang)
        ans(cq, toast)
        view(chat, mid, text, kb)
        return True
    if data == "wheel":
        ans(cq)
        text, kb = wheel_screen(uid, lang)
        view(chat, mid, text, kb)
        return True
    if data == "spin":
        wheel_spin(cq, uid, lang, chat, mid)
        return True
    if data == "top" or data in ("lb:e", "lb:r"):
        ans(cq)
        text, kb = lb_screen(uid, lang, "r" if data == "lb:r" else "e")
        view(chat, mid, text, kb)
        return True
    if data == "ach":
        ans(cq)
        text, kb = ach_screen(uid, lang)
        view(chat, mid, text, kb)
        return True
    if data in ("rm", "rm:off"):
        off = True if data == "rm:off" else not u.get("remind_off")
        db.users.update_one({"_id": uid}, {"$set": {"remind_off": off}})
        u["remind_off"] = off
        ans(cq)
        if data == "rm:off":
            view(chat, mid, t(lang, "g_rm_off"), [[B(tb(lang, "b_menu"), "home")]])
        else:
            view(chat, mid, acc_text(u), acc_kb(lang, uid))
        return True
    if data == "rep":
        last = u.get("last_join")
        if not last:
            ans(cq)
            return True
        if db.campaigns.count_documents({"owner": uid, "status": "active"}) >= MAX_ACTIVE:
            ans(cq, tb(lang, "a_max_active", n=MAX_ACTIVE), True)
            return True
        ans(cq)
        set_state(uid, "link", {"type": "join"})
        on_state_text(uid, chat, "@" + last, db.states.find_one({"_id": uid}), lang)
        return True
    if data.startswith("q:"):
        st = db.states.find_one({"_id": uid})
        if not st or st.get("step") != "qty":
            ans(cq, tb(lang, "a_step_expired"), True)
            return True
        ans(cq)
        on_state_text(uid, chat, data[2:], st, lang)
        return True
    return False
