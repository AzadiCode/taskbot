# -*- coding: utf-8 -*-
"""نقطه‌ی ورود (gunicorn taskbot:app). همه‌ی فایل‌ها در همین پوشه‌اند؛ راهنما: PROJECT_GUIDE.md

اسم فایل‌ها با عدد شروع می‌شود و پایتون با import معمولی نمی‌تواند آن‌ها را بخواند؛ پس هرکدام با یک نام
مستعار (bot_*) از جدول PARTS لود می‌شوند. ترتیب مهم است: هر فایل فقط از فایل‌های بالاتر import می‌کند.
فایل جدید؟ بساز (XX-cat-name.py) و یک خط به PARTS اضافه کن.
Entry point (gunicorn taskbot:app). Parts are loaded in order via the PARTS table below."""
import os, sys, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

PARTS = (
    ("bot_core_config", "01-core-config.py"),
    ("bot_core_app", "01-core-app.py"),
    ("bot_core_db", "01-core-db.py"),
    ("bot_core_tg", "01-core-telegram.py"),
    ("bot_text_i18n", "02-text-i18n.py"),
    ("bot_text_buttons", "02-text-str-buttons.py"),
    ("bot_text_screens", "02-text-str-screens.py"),
    ("bot_text_tasks", "02-text-str-tasks.py"),
    ("bot_text_errors", "02-text-str-errors.py"),
    ("bot_text_order", "02-text-str-order.py"),
    ("bot_text_showcase", "02-text-str-showcase.py"),
    ("bot_text_growth", "02-text-str-growth.py"),
    ("bot_text_admin", "02-text-str-admin.py"),
    ("bot_ui_keyboards", "03-ui-keyboards.py"),
    ("bot_ui_screens", "03-ui-screens.py"),
    ("bot_users_accounts", "04-users-accounts.py"),
    ("bot_users_referral", "04-users-referral.py"),
    ("bot_campaigns_listing", "05-campaigns-listing.py"),
    ("bot_tasks_claims", "06-tasks-claims.py"),
    ("bot_tasks_reactions", "06-tasks-reactions.py"),
    ("bot_tasks_settle", "06-tasks-settle.py"),
    ("bot_order_flow", "07-order-flow.py"),
    ("bot_growth_core", "08-growth-core.py"),
    ("bot_growth_levels", "08-growth-levels.py"),
    ("bot_growth_fun", "08-growth-gift-wheel.py"),
    ("bot_growth_channel", "08-growth-channel.py"),
    ("bot_growth_leaderboard", "08-growth-leaderboard.py"),
    ("bot_growth_hooks", "08-growth-hooks.py"),
    ("bot_growth_broadcast", "08-growth-broadcast.py"),
    ("bot_growth_repost", "08-growth-repost.py"),
    ("bot_growth_jobs", "08-growth-jobs.py"),
    ("bot_admin_screens", "09-admin-screens.py"),
    ("bot_handlers_message", "10-handlers-message.py"),
    ("bot_handlers_callback", "10-handlers-callback.py"),
    ("bot_miniapp_api", "11-miniapp-api.py"),
    ("bot_miniapp_tasks", "11-miniapp-tasks.py"),
    ("bot_miniapp_growth", "11-miniapp-growth.py"),
    ("bot_panel_web", "12-panel-web.py"),
    ("bot_init_webhook", "13-init-webhook.py"),
    ("bot_userbot_reader", "14-userbot-reader.py"),
)

for alias, fname in PARTS:
    spec = importlib.util.spec_from_file_location(alias, os.path.join(HERE, fname))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)

from bot_core_app import app          # noqa: E402  (created in 01-core-app.py)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
