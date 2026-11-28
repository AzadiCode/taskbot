# -*- coding: utf-8 -*-
# 08-jobs-background.py — کارهای پس‌زمینه (worker, tick)
# ویرایش این فایل وقتی: کار زمان‌بندی‌شده‌ی جدید
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

# ───────────────────────── background jobs ─────────────────────────
def growth_tick():
    for job in (weekly_close, golden_announce, daily_report, send_reminders, repost_tick):
        try:
            job()
        except Exception:
            log.exception("growth job %s", job.__name__)


def worker():
    last_tick, last_exp, pending = 0.0, 0.0, False
    while True:
        try:
            now = time.time()
            if now - last_exp >= 3:
                last_exp = now
                expire_count_claims(now)                        # atomic per claim: safe on every worker
            if now - last_tick >= 30:
                last_tick = now
                if take_lock("tick", 25):
                    tick()
                    growth_tick()
            pending = pump_broadcasts()
            pending = pump_repost_notices() or pending
        except Exception:
            log.exception("tick")
        time.sleep(2 if pending else 5)
