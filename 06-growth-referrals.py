# -*- coding: utf-8 -*-
# 06-growth-referrals.py — ثبت دعوت و پاداش دومرحله‌ای
# ویرایش این فایل وقتی: پاداش دعوت
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

# ═════════════════════════════ Referrals (two-stage reward) ═════════════════════════════
def ref_register(uid, ref_s, name=""):
    """Register the referral for a brand-new user and pay the inviter the small join bonus (daily cap applies)."""
    try:
        ref = int(ref_s)
    except (TypeError, ValueError):
        return
    if ref == uid or not db.users.find_one({"_id": ref}, {"_id": 1}):
        return
    got = db.users.update_one({"_id": uid, "referred_by": {"$exists": False}},
                              {"$set": {"referred_by": ref, "ref_tasks": 0}})
    if not got.modified_count:
        return
    db.users.update_one({"_id": ref}, {"$inc": {"ref_count": 1}})
    if REF_WELCOME_BONUS:                          # two-sided reward: the invited friend also gets a welcome bonus
        add_points(uid, REF_WELCOME_BONUS, "ref_welcome", ref)
        db.users.update_one({"_id": uid}, {"$set": {"ref_welcome": REF_WELCOME_BONUS}})
    if db.users.count_documents({"referred_by": ref, "joined": {"$gte": time.time() - 3600}}) > REF_HOURLY_MAX:
        db.users.update_one({"_id": uid}, {"$set": {"ref_suspect": True}})    # burst of joins from one link: no join bonus
        return
    if not REF_JOIN_BONUS or not counter_take(f"refd:{ref}:{day()}", REF_DAILY_CAP):
        return
    add_points(ref, REF_JOIN_BONUS, "ref_join", uid)
    db.users.update_one({"_id": ref}, {"$inc": {"ref_earned": REF_JOIN_BONUS}})
    notify(ref, "n_ref_join", kb=lambda lang: [[B(tb(lang, "b_ref"), "ref")]],
           name=short(name, 18) or K("user_fallback"), bonus=REF_JOIN_BONUS,
           active_bonus=REF_ACTIVE_BONUS, tasks=REF_ACTIVE_TASKS)


def ref_on_task_paid(uid, typ):
    """Each paid join/reaction task moves an invited user one step closer to 'active' (views do not count)."""
    if typ not in ("join", "react"):
        return
    r = db.users.update_one({"_id": uid, "referred_by": {"$exists": True}, "ref_active": {"$ne": True}},
                            {"$inc": {"ref_tasks": 1}})
    if not r.modified_count:
        return
    u = db.users.find_one({"_id": uid}) or {}
    if int(u.get("ref_tasks", 0)) < REF_ACTIVE_TASKS:
        return
    won = db.users.update_one({"_id": uid, "ref_active": {"$ne": True}},
                              {"$set": {"ref_active": True, "ref_active_at": time.time()}})
    if not won.modified_count:      # a concurrent worker already activated it; never pay twice
        return
    ref = u.get("referred_by")
    if not ref or not REF_ACTIVE_BONUS:
        return
    db.users.update_one({"_id": ref}, {"$inc": {"ref_active_count": 1, "ref_earned": REF_ACTIVE_BONUS}})
    add_points(ref, REF_ACTIVE_BONUS, "ref_active", uid)
    try:
        wk_add(ref, refs=1)
        check_achievements(ref)
    except Exception:
        log.exception("ref growth hooks")
    notify(ref, "n_ref_active", kb=lambda lang: [[B(tb(lang, "b_ref"), "ref")]],
           name=short(u.get("name"), 18) or K("user_fallback"), tasks=REF_ACTIVE_TASKS, bonus=REF_ACTIVE_BONUS)
