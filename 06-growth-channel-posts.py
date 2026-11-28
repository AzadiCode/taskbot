# -*- coding: utf-8 -*-
# 06-growth-channel-posts.py — پست‌های خودکار کانال: گزارش روزانه، ساعت طلایی
# ویرایش این فایل وقتی: پست‌های خودکار
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

# ───────────────────────── channel posts ─────────────────────────
def post_to_channel(text, kb=None):
    if not TASKS_CHANNEL:
        return
    p = {"chat_id": TASKS_CHANNEL, "text": text, "parse_mode": "HTML", "disable_web_page_preview": True}
    if kb:
        p["reply_markup"] = {"inline_keyboard": kb}
    r = tg("sendMessage", **p)
    if not r.get("ok"):
        log.warning("post_to_channel failed: %s", r.get("description"))


def once(key):
    try:
        db.meta.insert_one({"_id": key, "t": time.time()})
        return True
    except DuplicateKeyError:
        return False


def daily_report():
    now = time.time()
    if time.gmtime().tm_hour < REPORT_HOUR or not TASKS_CHANNEL or not once(f"report:{day()}"):
        return
    start = now - now % 86400
    tasks = db.completions.count_documents({"status": "paid", "paid": {"$gte": start}})
    if tasks < 1:
        return
    new = db.users.count_documents({"joined": {"$gte": start}})
    live = db.campaigns.count_documents({"status": "active", "remaining": {"$gt": 0}})
    en = (f"<b>📊 Today on Memberland</b>\n<blockquote>✅ Tasks completed: <code>{tasks}</code>\n👥 New members: <code>{new}</code>\n"
          f"📣 Live orders: <code>{live}</code></blockquote>\nOpen tasks are waiting in this channel 👆")
    fa = _rtl(f"<b>📊 امروز در ممبرلند</b>\n<blockquote>✅ تسک‌های انجام‌شده: <code>{tasks}</code>\n👥 اعضای جدید: <code>{new}</code>\n"
              f"📣 سفارش‌های فعال: <code>{live}</code></blockquote>\nتسک‌های باز در همین کانال منتظر شما هستند 👆")
    post_to_channel(fa + "\n────────\n" + en)


def golden_announce():
    if not golden_active() or not TASKS_CHANNEL or not once(f"golden:{day()}"):
        return
    en = (f"⚡ <b>Golden hour is LIVE!</b>\nEvery task reward is <b>x{GOLDEN_MULT}</b> until {GOLDEN_WINDOW[1]}:00 UTC. "
          "Grab the open tasks now 👇")
    fa = _rtl(f"⚡ <b>ساعت طلایی شروع شد!</b>\nپاداش تمام تسک‌ها تا ساعت {GOLDEN_WINDOW[1]}:00 (UTC) <b>{GOLDEN_MULT} برابر</b> است. "
              "همین حالا تسک‌های باز را انجام دهید 👇")
    username = _me.get("username")
    post_to_channel(fa + "\n────────\n" + en, [[U(bi_btn("b_open_bot"), f"https://t.me/{username}", "primary")]] if username else None)
