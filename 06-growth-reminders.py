# -*- coding: utf-8 -*-
# 06-growth-reminders.py — یادآوری هوشمند برای کاربران
# ویرایش این فایل وقتی: متن/زمان یادآوری
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

# ───────────────────────── smart reminders ─────────────────────────
def send_reminders(limit=25):
    if not REMIND_ON or not in_window(REMIND_WINDOW):
        return
    now, today = time.time(), day()
    q = {"remind_off": {"$ne": True}, "blocked": {"$ne": True}, "banned": {"$ne": True}, "last_remind_day": {"$ne": today},
         "daily_last": {"$ne": today}, "last_seen": {"$lt": now - 20 * 3600, "$gt": now - 14 * 86400},
         "$or": [{"remind_miss": {"$exists": False}}, {"remind_miss": {"$lt": 3}}]}
    open_n = db.campaigns.count_documents({"status": "active", "remaining": {"$gt": 0}, "admin_paused": {"$ne": True}})
    yesterday = utc_date(-1)
    for u in list(db.users.find(q).sort("last_seen", -1).limit(limit)):
        uid, lang = u["_id"], lang_of(u)
        db.users.update_one({"_id": uid}, {"$set": {"last_remind_day": today}, "$inc": {"remind_miss": 1}})
        streak = int(u.get("streak", 0))
        at_risk = u.get("daily_last") == yesterday and streak >= 2
        reward, _ = gift_reward(streak + 1 if at_risk else 1, u)
        text = t(lang, "g_rm_risk", streak=streak, reward=reward) if at_risk else t(lang, "g_rm_gift", reward=reward, open=open_n)
        r = send(uid, text, [[B(tb(lang, "b_collect"), "gift", "success")], [B(tb(lang, "b_rm_stop"), "rm:off")]])
        if not r.get("ok") and r.get("error_code") == 403:
            db.users.update_one({"_id": uid}, {"$set": {"blocked": True}})
        time.sleep(0.05)
