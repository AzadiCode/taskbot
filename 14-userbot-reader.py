# -*- coding: utf-8 -*-
"""پل اتصال userbot.py (حساب کمکی ریکشن): ساخت UB با وابستگی‌ها و فراخوانی setup() — دقیقاً مثل انتهای فایل قبلی.
خود userbot.py دست‌نخورده مانده است؛ اگر حساب کمکی کار نکند userbot.py و 09-admin-screens (ub_*) را ببینید.
Bridge to userbot.py (reaction helper account): builds UB and calls setup(), exactly like the original tail."""

from bot_core_config import SECRET_KEY, TG_API_HASH, TG_API_ID
from bot_core_db import db
from bot_tasks_reactions import live_reaction_posts, on_reaction_count, userbot_notify
from bot_init_webhook import setup


import userbot as _userbot_mod
UB = _userbot_mod.Manager(db, TG_API_ID, TG_API_HASH, SECRET_KEY, live_reaction_posts, on_reaction_count, userbot_notify)
setup()