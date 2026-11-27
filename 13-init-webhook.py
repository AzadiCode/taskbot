# -*- coding: utf-8 -*-
"""webhook تلگرام (/hook با HOOK_SECRET)، route «/»، ست‌آپ دستورها و _req (زمان رسیدن آپدیت).
setup از 14-userbot-reader بعد از ساخته‌شدن UB صدا زده می‌شود.
Telegram webhook (/hook), index route, command setup, and _req timing local. setup() is called from part 14."""

from flask import request
import hashlib
import threading
import time
from bot_core_config import BASE_URL, BRAND, BRAND_FA, MENU_BUTTON, SECRET_KEY, TASKS_CHANNEL, VERSION
from bot_core_app import app, log
from bot_core_tg import bot_id, miniapp_url, tg
from bot_tasks_reactions import on_reaction, on_reaction_count
from bot_growth_jobs import worker
from bot_handlers_message import on_message
from bot_handlers_callback import on_callback

HOOK_SECRET = hashlib.sha256(("hook" + SECRET_KEY).encode()).hexdigest()[:32]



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



@app.get("/")
def index():
    return "ok"


def setup():
    from bot_userbot_reader import UB    # late binding: defined in a later part
    bot_id()
    r = tg("setWebhook", url=f"{BASE_URL}/hook", secret_token=HOOK_SECRET,
           allowed_updates=["message", "callback_query", "message_reaction", "message_reaction_count"])
    commands = {
        "en": [("start", "Main menu"), ("app", f"Open the {BRAND} App"), ("gift", "Collect your daily gift"), ("top", "Weekly leaderboard"),
               ("invite", "Invite friends and earn"), ("language", "Change language"), ("help", "Help")],
        "fa": [("start", "منوی اصلی"), ("app", f"باز کردن اپ {BRAND_FA}"), ("gift", "دریافت هدیه‌ی روزانه"), ("top", "برترین‌های هفته"),
               ("invite", "دعوت از دوستان و دریافت پاداش"), ("language", "تغییر زبان"), ("help", "راهنما")],
    }
    as_json = lambda items: [{"command": c, "description": d} for c, d in items]
    tg("setMyCommands", commands=as_json(commands["en"]))                       # default (English)
    tg("setMyCommands", commands=as_json(commands["fa"]), language_code="fa")   # Persian clients
    # Telegram allows ONE menu button: either the web app or the "/" commands list. Default keeps the commands list
    # visible; the Mini App is reachable from the 🚀 button in the main menu and from /app.
    if MENU_BUTTON == "webapp":
        menu_btn = {"type": "web_app", "text": f"🚀 {BRAND}", "web_app": {"url": miniapp_url()}}
    else:
        menu_btn = {"type": "commands"}
    menu_result = tg("setChatMenuButton", menu_button=menu_btn)
    if not menu_result.get("ok"):
        log.warning("setChatMenuButton failed: %s", menu_result.get("description"))
    log.info("webhook: %s | version %s", r, VERSION)
    if TASKS_CHANNEL:
        log.info("TASKS_CHANNEL configured: %s", TASKS_CHANNEL)
    else:
        log.warning("TASKS_CHANNEL is not set; automatic publishing to the showcase channel is disabled")
    threading.Thread(target=worker, daemon=True).start()
    UB.start()