# -*- coding: utf-8 -*-
# 06-growth-leaderboard.py — جدول هفتگی برترین‌ها و جایزه‌ها
# ویرایش این فایل وقتی: جدول و جایزه‌ی هفتگی
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

# ───────────────────────── weekly leaderboard ─────────────────────────
def wk_add(uid, score=0, refs=0):
    inc = {k: int(v) for k, v in (("score", score), ("refs", refs)) if v}
    if not inc:
        return
    u = db.users.find_one({"_id": uid}, {"name": 1}) or {}
    wk = week_id()
    db.weekly.update_one({"_id": f"{wk}:{uid}"}, {"$inc": inc, "$set": {"wk": wk, "uid": uid, "name": short(u.get("name"), 20)}},
                         upsert=True)


def board_rows(wk, field, limit=10):
    return list(db.weekly.find({"wk": wk, field: {"$gt": 0}}).sort([(field, -1), ("uid", 1)]).limit(limit))


def board_rank(wk, field, uid):
    mine = db.weekly.find_one({"_id": f"{wk}:{uid}"}) or {}
    score = int(mine.get(field, 0) or 0)
    if score <= 0:
        return None, 0
    return db.weekly.count_documents({"wk": wk, field: {"$gt": score}}) + 1, score


def prize_text():
    return " · ".join(f"{m} {p}" for m, p in zip(("🥇", "🥈", "🥉", "4.", "5."), WEEKLY_PRIZES))


def lb_screen(uid, lang, which="e"):
    field = "refs" if which == "r" else "score"
    wk = week_id()
    rows = []
    for i, r in enumerate(board_rows(wk, field), 1):
        medal = ("🥇", "🥈", "🥉")[i - 1] if i <= 3 else f"{i}."
        me = " " + tb(lang, "g_you") if r.get("uid") == uid else ""
        rows.append(f"{medal} {html.escape(r.get('name') or tb(lang, 'user_fallback'))} — <code>{int(r.get(field, 0))}</code>{me}")
    rank, score = board_rank(wk, field, uid)
    text = t(lang, "g_lb", board=tb(lang, "b_inviters" if which == "r" else "b_earners"),
             rows=H("\n".join(rows) if rows else html.escape(tb(lang, "g_lb_empty"))),
             rank=f"#{rank}" if rank else tb(lang, "g_rank_none"), score=score, prizes=prize_text())
    kb = [[B(tb(lang, "b_earners"), "lb:e", "primary" if which != "r" else None),
           B(tb(lang, "b_inviters"), "lb:r", "primary" if which == "r" else None)],
          [B(tb(lang, "b_gift"), "gift"), B(tb(lang, "b_menu"), "home")]]
    return text, kb


def weekly_close():
    """Once per week: pay prizes to the top of both boards and post the results in the showcase channel."""
    prev = week_id(time.time() - 7 * 86400)
    try:
        db.meta.update_one({"_id": "wk_closed", "v": {"$ne": prev}}, {"$set": {"v": prev}}, upsert=True)
    except DuplicateKeyError:
        return
    sections, plain = [], {}
    for field, head_en, head_fa in (("score", "⭐ Top earners", "⭐ برترین درآمدسازها"), ("refs", "👥 Top inviters", "👥 برترین دعوت‌کننده‌ها")):
        rows_en, rows_fa = [], []
        for i, r in enumerate(board_rows(prev, field, len(WEEKLY_PRIZES)), 1):
            uid, prize = r["uid"], WEEKLY_PRIZES[i - 1]
            if user_is_banned(uid):
                continue
            add_points(uid, prize, "weekly_prize", f"{prev}:{field}:{i}")
            plain.setdefault(uid, []).append((i, field, prize))
            nm = html.escape(r.get("name") or "—")
            medal = ("🥇", "🥈", "🥉", "4.", "5.")[i - 1]
            rows_en.append(f"{medal} {nm} — <code>{int(r.get(field, 0))}</code> (+{prize} ⭐)")
        if rows_en:
            sections.append((head_en, head_fa, "\n".join(rows_en)))
    for uid, wins in plain.items():
        total = sum(w[2] for w in wins)
        lang = ulang(uid)
        msg = (f"<b>🏆 Weekly prize!</b>\nYou placed in last week's leaderboard and won <code>+{total}</code> ⭐ Stars."
               if lang != "fa" else f"<b>🏆 جایزه‌ی هفتگی!</b>\nدر جدول برترین‌های هفته‌ی گذشته جایگاه کسب کردید و <code>+{total}</code> ⭐ استارز برنده شدید.")
        send(uid, H(_rtl(msg) if lang == "fa" else msg), [[B(tb(lang, "b_top"), "top")]])
    if sections and TASKS_CHANNEL:
        en = f"<b>🏆 Weekly results · {prev}</b>\n\n" + "\n\n".join(f"<b>{h}</b>\n{rows}" for h, _, rows in sections) + \
             "\n\nPrizes were added to the winners' balances. A new week starts now — good luck!"
        fa = _rtl(f"<b>🏆 نتایج هفتگی · {prev}</b>\n\n" + "\n\n".join(f"<b>{h}</b>\n{rows}" for _, h, rows in sections) +
                  "\n\nجوایز به موجودی برندگان افزوده شد. هفته‌ی جدید از همین حالا آغاز می‌شود؛ موفق باشید!")
        post_to_channel(fa + "\n────────\n" + en)
