# -*- coding: utf-8 -*-
"""لول و دستاورد: level_view، check_achievements، ach_screen، ladder_text و progress_line.
اگر پاداش لول/دستاورد جور نیست از env ثابت‌ها در 08-growth-core شروع کنید.
Levels & achievements: level view, achievement checks/screen, invite ladder, progress line."""

import html
from bot_core_config import DAILY_TASKS
from bot_core_db import counter_get, day, db
from bot_core_tg import B, send
from bot_text_i18n import H, lang_of, t, tb
from bot_ui_screens import bar
from bot_users_accounts import add_points
from bot_growth_core import ACH, GOLDEN_MULT, LEVELS, golden_active, level_index


def level_view(u, lang):
    done = int((u or {}).get("done_tasks", 0) or 0)
    i = level_index(done)
    lv = LEVELS[i]
    if i + 1 < len(LEVELS):
        need = LEVELS[i + 1][0]
        b, prog = bar(done - lv[0], need - lv[0]), f"{done}/{need}"
    else:
        b, prog = bar(1, 1), f"{done} · MAX"
    return {"icon": lv[1], "level": lv[3] if lang == "fa" else lv[2], "bar": b, "prog": prog,
            "mult": lv[5], "cap": DAILY_TASKS + lv[6], "idx": i}


# ───────────────────────── achievements & levels ─────────────────────────
def check_achievements(uid):
    u = db.users.find_one({"_id": uid}) or {}
    have, won = set(u.get("ach", [])), []
    for a in ACH:
        if a[0] not in have and int(u.get(a[5], 0) or 0) >= a[6]:
            if db.users.update_one({"_id": uid, "ach": {"$ne": a[0]}}, {"$push": {"ach": a[0]}}).modified_count:
                won.append(a)
    if not won:
        return
    total = sum(a[4] for a in won)
    add_points(uid, total, "achievement", ",".join(a[0] for a in won))
    lang = lang_of(u)
    rows = "\n".join(f"{a[1]} {html.escape(a[3] if lang == 'fa' else a[2])} — <code>+{a[4]}</code>" for a in won)
    send(uid, t(lang, "g_ach_new", rows=H(rows), total=total), [[B(tb(lang, "b_ach"), "ach")]])


def ach_screen(uid, lang):
    u = db.users.find_one({"_id": uid}) or {}
    have = set(u.get("ach", []))
    rows = [f"{'✅' if a[0] in have else '🔒'} {a[1]} {html.escape(a[3] if lang == 'fa' else a[2])} — <code>+{a[4]}</code> ⭐" for a in ACH]
    text = t(lang, "g_ach", n=len(have & {a[0] for a in ACH}), total=len(ACH), rows=H("\n".join(rows)))
    return text, [[B(tb(lang, "b_acc"), "acc")], [B(tb(lang, "b_menu"), "home")]]


def ladder_text(u, lang):
    have = set((u or {}).get("ach", []))
    rows = [str(t(lang, "g_ladder_row", mark="✅" if a[0] in have else "🔒", need=a[6], reward=a[4])) for a in ACH if a[5] == "ref_active_count"]
    return t(lang, "g_ladder", rows=H("\n".join(rows)))



def progress_line(uid, lang):
    u = db.users.find_one({"_id": uid}) or {}
    lv = level_view(u, lang)
    gold = t(lang, "g_golden_line", m=GOLDEN_MULT) if golden_active() else H("")
    return str(t(lang, "g_progress", icon=lv["icon"], level=lv["level"], bar=lv["bar"], prog=lv["prog"],
                 today=counter_get(f"d:{uid}:{day()}"), cap=lv["cap"], golden=gold))