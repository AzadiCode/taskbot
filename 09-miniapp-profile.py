# -*- coding: utf-8 -*-
# 09-miniapp-profile.py — API مینی‌اپ: پروفایل
# ویرایش این فایل وقتی: پروفایل در مینی‌اپ
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

@app.patch("/api/miniapp/profile")
def miniapp_update_profile():
    u, err = miniapp_identity()
    if err:
        return err
    uid = int(u["_id"])
    body = request.get_json(silent=True) or {}
    update = {}
    lang = body.get("language")
    if lang is not None:
        if lang not in ("en", "fa"):
            return jsonify(error="language", message="Language must be en or fa."), 400
        update["lang"] = lang
    if "remindersOff" in body:
        update["remind_off"] = bool(body.get("remindersOff"))
    if not update:
        return jsonify(error="empty", message="No valid profile updates were supplied."), 400
    db.users.update_one({"_id": uid}, {"$set": update})
    fresh = db.users.find_one({"_id": uid}) or u
    return jsonify(ok=True, **miniapp_dashboard_data(fresh))
