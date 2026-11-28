# -*- coding: utf-8 -*-
# 09-miniapp-auth.py — احراز هویت مینی‌اپ (initData)
# ویرایش این فایل وقتی: امنیت مینی‌اپ
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

# ═════════════════════════════ Telegram Mini App API ═════════════════════════════
# The Mini App is an additional client over the same business logic and MongoDB.
# It never writes balances or completion records directly from JavaScript.
WEBAPP_INITDATA_MAX_AGE = int(os.environ.get("WEBAPP_INITDATA_MAX_AGE", "86400"))


def validate_webapp_init_data(raw):
    """Validate Telegram WebApp initData using the bot-token HMAC scheme."""
    if not raw or len(raw) > 16384:
        return None
    try:
        pairs = parse_qsl(raw, keep_blank_values=True, strict_parsing=True)
        data = dict(pairs)
        supplied_hash = data.pop("hash", "")
        if not supplied_hash or not re.fullmatch(r"[a-fA-F0-9]{64}", supplied_hash):
            return None
        data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))
        secret_key = hmac.new(b"WebAppData", BOT_TOKEN.encode("utf-8"), hashlib.sha256).digest()
        expected = hmac.new(secret_key, data_check_string.encode("utf-8"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, supplied_hash.lower()):
            return None
        auth_date = int(data.get("auth_date", "0"))
        now = int(time.time())
        if auth_date <= 0 or auth_date > now + 30 or now - auth_date > WEBAPP_INITDATA_MAX_AGE:
            return None
        user = json.loads(data.get("user", "{}"))
        if not isinstance(user, dict) or not isinstance(user.get("id"), int):
            return None
        return user
    except (ValueError, TypeError, json.JSONDecodeError):
        return None


def miniapp_identity():
    """Return the verified and upserted user document, or a JSON error response."""
    raw = request.headers.get("X-Telegram-Init-Data", "")
    tg_user = validate_webapp_init_data(raw)
    if not tg_user:
        return None, (jsonify(error="auth_required", message="Open this Mini App inside Telegram to authenticate."), 401)
    user = ensure_user(tg_user)
    if user.get("banned") and int(user.get("_id", 0)) not in ADMINS:
        return None, (jsonify(error="forbidden", message="This account is disabled."), 403)
    try:                                              # mini-app activity counts as "online" (write at most every 20s)
        nowt = time.time()
        if nowt - float(user.get("last_seen", 0) or 0) > 20:
            db.users.update_one({"_id": int(user["_id"])}, {"$set": {"last_seen": nowt, "last_action": "miniapp"}})
    except Exception:
        log.exception("miniapp last_seen")
    return user, None


def miniapp_type_name(typ, lang):
    try:
        return tn(lang, typ)
    except Exception:
        return {"join": "Membership" if lang != "fa" else "عضویت",
                "react": "Reaction" if lang != "fa" else "واکنش",
                "view": "View" if lang != "fa" else "بازدید"}.get(typ, str(typ))
