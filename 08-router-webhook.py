# -*- coding: utf-8 -*-
# 08-router-webhook.py — دریافت وب‌هوک تلگرام (/hook)
# ویرایش این فایل وقتی: ورودی آپدیت‌ها
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

_req = threading.local()


@app.post("/hook")
def hook():
    if request.headers.get("X-Telegram-Bot-Api-Secret-Token") != HOOK_SECRET:
        return "forbidden", 403
    _req.t0 = time.time()                                    # when this update reached us (callback answers are time-limited)
    upd = request.get_json(silent=True) or {}
    try:
        if "callback_query" in upd:
            on_callback(upd["callback_query"])
        elif "message_reaction" in upd:
            on_reaction(upd["message_reaction"])
        elif "message_reaction_count" in upd:
            on_reaction_count(upd["message_reaction_count"], upd.get("update_id"))
        elif "message" in upd:
            on_message(upd["message"])
    except Exception:
        log.exception("update error")
    return "ok"
