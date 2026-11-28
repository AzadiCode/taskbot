# -*- coding: utf-8 -*-
# 05-campaigns-mine.py — لیست سفارش‌های من و لغو سفارش
# ویرایش این فایل وقتی: نمایش و لغو سفارش‌ها
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

# ═════════════════════════════ My campaigns ═════════════════════════════
def render_my(uid, lang, chat, mid):
    cs = list(db.campaigns.find({"owner": uid}, sort=[("created", -1)], limit=10))
    if not cs:
        return view(chat, mid, t(lang, "my_empty"),
                    [[B(tb(lang, "b_new"), "new", "primary")], [B(tb(lang, "b_back"), "campaigns")]])
    rows, kb = [], []
    for i, c in enumerate(cs, 1):
        pending = 0
        if c.get("type") == "react" and c.get("mode") == "count":
            done = db.completions.count_documents({"cid": c["_id"], "status": "paid"})
            pending = db.completions.count_documents({"cid": c["_id"], "status": "count_pending"})
        else:
            done = c["target"] - c["remaining"]
        if c["status"] != "active":
            state = "st_cancelled"
        elif pending:
            state = "st_waiting"
        elif c["remaining"] == 0:
            state = "st_done"
        else:
            state = "st_active"
        rows.append(str(t(lang, "my_row", n=i, type=tn(lang, c["type"]), title=ctitle(c), bar=bar(done, c["target"]),
                          done=done, target=c["target"], state=K(state),
                          pending=tb(lang, "my_pending", p=pending) if pending else "")))
        if c["status"] == "active" and c["remaining"] > 0:
            kb.append([B(tb(lang, "b_cancel_n", n=i), f"x:{c['_id']}", "danger")])
    if db.reaction_watch.count_documents({"$or": [{"owner": uid}, {"owners": uid}]}):
        kb.append([B(tb(lang, "b_watch"), "rwatch")])
    view(chat, mid, t(lang, "my", rows=H("\n\n".join(rows))), kb + [[B(tb(lang, "b_back"), "campaigns")]])


def cancel_campaign(cq, uid, lang, chat, mid, cid_s, sure):
    try:
        cid = ObjectId(cid_s)
    except InvalidId:
        return ans(cq)
    if not sure:
        ans(cq)
        return view(chat, mid, t(lang, "cancel_ask"),
                    [[B(tb(lang, "b_yes_cancel"), f"xy:{cid_s}", "danger")], [B(tb(lang, "b_back"), "my")]])
    r = db.campaigns.find_one_and_update({"_id": cid, "owner": uid, "status": "active"}, {"$set": {"status": "cancelled"}})
    if not r:
        ans(cq, tb(lang, "a_cancel_inactive"), True)
    else:
        refund = r["remaining"] * r["cost"]
        if refund:
            add_points(uid, refund, "refund", cid)
        refresh_campaign_listing(cid)
        ans(cq, tb(lang, "a_cancelled", n=refund), True)
    render_my(uid, lang, chat, mid)
