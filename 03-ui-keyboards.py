# -*- coding: utf-8 -*-
"""سازنده‌ی کیبوردهای شیشه‌ای: منو، حساب، سفارش‌ها، زبان، مرحله‌ی بعد، پنجره‌ی ریکشن، هدیه و ردیف «ثبت سفارش».
همه‌ی دکمه‌ها inline می‌مانند؛ callback_dataها عیناً حفظ شوند. چیدمان دو ستونه + دکمه‌ی اصلی عریض + بازگشت در ردیف آخر.
Inline keyboard builders: main/account/campaigns/language/next/window/gift + the 'place order' row."""

from bot_core_config import ADMINS
from bot_core_db import day, db
from bot_core_tg import B, U, W, miniapp_url, order_deep_link
from bot_text_i18n import bi_btn, tb

# ═════════════════════════════ UI builders ═════════════════════════════
def main_kb(lang, uid=None):
    # Earn Stars uses a callback so membership is checked at click time. Four focused buttons only.
    ready = True
    if uid is not None:
        ready = (db.users.find_one({"_id": int(uid)}, {"daily_last": 1}) or {}).get("daily_last") != day()
    rows = [[W(tb(lang, "b_app"), miniapp_url(), "primary")],
            [B(tb(lang, "b_earn"), "earn", "success")],
            [B(tb(lang, "b_gift_ready" if ready else "b_gift"), "gift", "success" if ready else None), B(tb(lang, "b_top"), "top")],
            [B(tb(lang, "b_my"), "campaigns"), B(tb(lang, "b_acc"), "acc")]]
    if uid is not None and int(uid) in ADMINS:
        rows.append([B("● پنل مدیریت" if lang == "fa" else "● Admin panel", "ad:home", "danger")])
    return rows


def account_kb(lang, uid=None):
    off = bool((db.users.find_one({"_id": int(uid)}, {"remind_off": 1}) or {}).get("remind_off")) if uid is not None else False
    return [[B(tb(lang, "b_ref"), "ref", "success"), B(tb(lang, "b_ach"), "ach")],
            [B(tb(lang, "b_rm_off" if off else "b_rm_on"), "rm")],
            [B(tb(lang, "b_help"), "help"), B(tb(lang, "b_lang"), "lang")],
            [B(tb(lang, "b_menu"), "home")]]


def campaigns_kb(lang, uid=None):
    rows = [[B(tb(lang, "b_new"), "new", "primary")]]
    last = (db.users.find_one({"_id": int(uid)}, {"last_join": 1}) or {}).get("last_join") if uid is not None else None
    if last:
        rows.append([B(tb(lang, "b_repeat", name=last), "rep", "success")])      # one-tap repeat of the last join campaign
    return rows + [[B(tb(lang, "b_mine"), "my")], [B(tb(lang, "b_menu"), "home")]]


def home_kb(lang):
    # Help/account-related screens should return to Account, not reset to the main menu.
    return [[B(tb(lang, "b_back"), "acc")]]


def cancel_kb(lang):
    # Campaign creation flow: cancel/back returns to Campaign management.
    return [[B(tb(lang, "b_cancel"), "campaigns", "danger")]]


def lang_kb():
    return [[B("English🇺🇸", "lg:en"), B("فارسی🇮🇷", "lg:fa")]]



def order_button_row():
    """'Place order' button shown on every channel task card (active and completed)."""
    link = order_deep_link()
    return [U(bi_btn("b_order"), link, "primary")] if link else []


def acc_kb(lang, uid=None):
    return account_kb(lang, uid)


def window_kb(lang):
    return [[B(tb(lang, "b_win2"), "rw:15", "primary"), B(tb(lang, "b_win5"), "rw:60", "primary")],
            [B(tb(lang, "b_cancel"), "home", "danger")]]


def gift_kb(lang):
    return [[B(tb(lang, "b_wheel"), "wheel"), B(tb(lang, "b_top"), "top")], [B(tb(lang, "b_menu"), "home")]]