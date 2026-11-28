# -*- coding: utf-8 -*-
# 06-growth-wheel.py — گردونه‌ی شانس
# ویرایش این فایل وقتی: منطق و صفحه‌ی گردونه
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

# ───────────────────────── lucky wheel ─────────────────────────
def wheel_state(uid):
    if counter_get(f"wheel:{uid}:{day()}") >= 1:
        return "used"
    return "ready" if counter_get(f"d:{uid}:{day()}") >= 1 else "locked"


def wheel_screen(uid, lang):
    st = wheel_state(uid)
    top = max(p for p, _ in WHEEL)
    kb = []
    if st == "ready":
        kb.append([B(tb(lang, "b_spin"), "spin", "success")])
    elif st == "locked":
        kb.append([B(tb(lang, "b_earn"), "earn", "primary")])
    kb.append([B(tb(lang, "b_gift"), "gift"), B(tb(lang, "b_menu"), "home")])
    return t(lang, "g_wheel_" + st, top=top), kb


def wheel_spin(cq, uid, lang, chat, mid):
    if wheel_state(uid) != "ready" or not counter_take(f"wheel:{uid}:{day()}", 1):
        ans(cq)
        text, kb = wheel_screen(uid, lang)
        return view(chat, mid, text, kb)
    ans(cq)
    prize = random.choices([p for p, _ in WHEEL], weights=[w for _, w in WHEEL])[0]
    for reel in ("🎲 ▫️ ▫️ ▫️", "🎲 🍀 ▫️ ▫️", "🎲 🍀 💫 ▫️"):
        view(chat, mid, t(lang, "g_wheel_spin", reel=reel), [])
        time.sleep(0.5)
    add_points(uid, prize, "wheel", day())
    kb = [[B(tb(lang, "b_earn"), "earn", "primary"), B(tb(lang, "b_gift"), "gift")], [B(tb(lang, "b_menu"), "home")]]
    return view(chat, mid, t(lang, "g_wheel_win", reel="🎲 🍀 💫 ⭐", prize=prize), kb)
