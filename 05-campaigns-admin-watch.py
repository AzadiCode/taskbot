# -*- coding: utf-8 -*-
# 05-campaigns-admin-watch.py — پایش ادمین بودن ربات و توقف موقت سفارش
# ویرایش این فایل وقتی: توقف/ازسرگیری خودکار سفارش
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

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
