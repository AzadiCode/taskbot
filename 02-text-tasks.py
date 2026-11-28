# -*- coding: utf-8 -*-
# 02-text-tasks.py — متن مراحل انجام تسک: پاداش، خطاها، آلرت‌ها
# ویرایش این فایل وقتی: پیام‌های دریافت پاداش و خطاهای تسک
# (بخشی از taskbot؛ کدش در namespace مشترک taskbot.py اجرا می‌شود — راهنما: PROJECT_GUIDE.md)

S.update({
    # ───────── Claim flow ─────────
    "claim_page": (
        "<b>🎁 Claim reward</b>\n"
        "Done with the task{reacted}? Tap <b>I have completed it</b>.",
        "<b>🎁 دریافت پاداش</b>\n"
        "تسک را انجام داده‌اید{reacted}؟ «انجام دادم» را بزنید."),
    "claim_reacted": (
        " and reacted",
        " و ریکشن زده‌اید"),
    "task_paid": (
        "<b>✅ Verified</b>\n"
        "<blockquote>🎁 <code>+{reward}</code> Stars added to your balance</blockquote>",
        "<b>✅ تأیید شد</b>\n"
        "<blockquote>🎁 <code>+{reward}</code> استارز به موجودی شما اضافه شد</blockquote>"),
    "count_pending": (
        "<b>⏳ Request received</b>\n"
        "<blockquote>🎁 Reward: <code>{reward}</code> Stars\n"
        "⏱ Time limit: {window}</blockquote>\n"
        "Waiting for Telegram's count update (up to {grace} late). Once verified, the reward is paid automatically and you'll be notified.",
        "<b>⏳ درخواست ثبت شد</b>\n"
        "<blockquote>🎁 پاداش: <code>{reward}</code> استارز\n"
        "⏱ مهلت: {window}</blockquote>\n"
        "منتظر شمارش تلگرام هستیم (تا {grace} تأخیر ممکن است). پس از تأیید، پاداش خودکار واریز می‌شود و خبر می‌گیرید."),
    "count_ok": (
        "<b>✅ Verified</b>\n"
        "The reaction increase was confirmed and your reward is paid.",
        "<b>✅ تأیید شد</b>\n"
        "افزایش ریکشن تأیید و پاداش واریز شد."),
    "n_paid": (
        "<b>✅ Verified</b>\n"
        "<blockquote>🎁 <code>+{reward}</code> Stars</blockquote>",
        "<b>✅ تأیید شد</b>\n"
        "<blockquote>🎁 <code>+{reward}</code> استارز</blockquote>"),
    "n_claim_failed": (
        "<b>❌ No reward paid</b>\n"
        "{reason}\n"
        "You can try again.",
        "<b>❌ پاداشی پرداخت نشد</b>\n"
        "{reason}\n"
        "می‌توانید دوباره تلاش کنید."),
    "n_reversed": (
        "<b>↩️ Reward reversed</b>\n"
        "{why}{strike}",
        "<b>↩️ برگشت پاداش</b>\n"
        "{why}{strike}"),
    "n_strike": ("\nOne warning was recorded ({limit} warnings disable task completion).",
                 "\nیک اخطار ثبت شد (پس از {limit} اخطار، انجام تسک غیرفعال می‌شود)."),

    # ───────── Linked-task errors ─────────
    "e_link_invalid": ("This task link is invalid or incomplete. Choose an active task from the showcase.",
                       "این لینک تسک نامعتبر یا ناقص است. یک تسک فعال را از ویترین انتخاب کنید."),
    "e_no_capacity": ("This task has no remaining capacity. Choose another task from the showcase.",
                      "این تسک دیگر ظرفیت ندارد. تسک دیگری را از ویترین انتخاب کنید."),
    "e_legacy": ("This order used a retired verification method and can no longer be completed. Please choose another task.",
                 "این سفارش از روش تأیید قدیمی استفاده می‌کرد و دیگر قابل انجام نیست. لطفاً تسک دیگری انتخاب کنید."),
    "e_paused": ("This order is temporarily paused while the bot's access is restored.",
                 "این سفارش موقتاً متوقف شده است؛ دسترسی ربات در حال بازیابی است."),
    "e_admin_unavail": ("Destination access cannot be checked right now. Please try again shortly.",
                        "بررسی دسترسی مقصد در حال حاضر ممکن نیست. لطفاً کمی بعد دوباره تلاش کنید."),
    "e_paused_now": ("This order is temporarily paused. Please try again later.",
                     "این سفارش موقتاً متوقف است. لطفاً بعداً دوباره تلاش کنید."),
    "e_own": ("This order belongs to you, so you cannot complete it.",
              "این سفارش متعلق به شماست و نمی‌توانید آن را انجام دهید."),
    "e_done_before": ("This task is already recorded for your account. Return to the showcase for more tasks.",
                      "این تسک قبلاً برای حساب شما ثبت شده است. برای تسک‌های دیگر به ویترین بازگردید."),
    "e_strikes": ("Task completion is currently disabled for your account because the warning limit was reached.",
                  "انجام تسک برای حساب شما غیرفعال است، زیرا تعداد اخطارها به حد مجاز رسیده است."),
    "e_count_stale": ("The reaction count for this post is not fresh enough, so the task is temporarily unavailable. "
                      "Please try again from the showcase in a few minutes.",
                      "شمارش واکنش‌های این پست به‌روز نیست و تسک موقتاً در دسترس نیست. "
                      "لطفاً چند دقیقه بعد از ویترین دوباره تلاش کنید."),
    "e_expired": ("This step has expired. Start again from the menu.",
                  "این مرحله منقضی شده است. از منو دوباره شروع کنید."),
    "e_restart": ("Start again from the menu.", "از منو دوباره شروع کنید."),
    "e_continue_menu": ("Please continue from the menu.", "لطفاً از منو ادامه دهید."),
    "e_answer_prev": ("Please reply according to the previous step.", "لطفاً مطابق مرحله‌ی قبل پاسخ دهید."),
    "e_unknown_cmd": ("Unknown command. Use the menu below.", "دستور ناشناخته است. از منوی زیر استفاده کنید."),

    # ───────── Callback alerts (plain) ─────────
    "a_invalid": ("Invalid request.", "درخواست نامعتبر است."),
    "a_no_capacity": ("This task no longer has capacity.", "این تسک دیگر ظرفیت ندارد."),
    "a_legacy": ("The retired verification method is no longer supported.",
                 "روش تأیید قدیمی دیگر پشتیبانی نمی‌شود."),
    "a_paused": ("This order is paused while bot access is restored.",
                 "این سفارش تا بازیابی دسترسی ربات متوقف است."),
    "a_admin_unavail": ("Destination access cannot be checked now. Try again shortly.",
                        "بررسی دسترسی مقصد اکنون ممکن نیست. کمی بعد تلاش کنید."),
    "a_paused_now": ("Order paused: bot access was lost. Try again later.",
                     "سفارش متوقف شد: دسترسی ربات از دست رفته است. بعداً تلاش کنید."),
    "a_cant": ("You cannot complete this task.", "امکان انجام این تسک برای شما وجود ندارد."),
    "a_dup": ("You have already completed this task.", "این تسک را قبلاً انجام داده‌اید."),
    "a_open_first": ("Open the task from the showcase first.", "ابتدا تسک را از ویترین باز کنید."),
    "a_check_unavail": ("Verification is unavailable right now. Try another task.",
                        "بررسی در حال حاضر ممکن نیست. تسک دیگری را امتحان کنید."),
    "a_not_member": ("Membership not detected. Join first, then try again.",
                     "عضویت شما شناسایی نشد. ابتدا عضو شوید، سپس دوباره تلاش کنید."),
    "a_no_react": ("No reaction from you was detected. React to the post, wait a few seconds and try again.",
                   "واکنشی از شما ثبت نشده است. روی پست واکنش بزنید، چند ثانیه صبر کنید و دوباره تلاش کنید."),
    "a_window_over": ("The {window} window has ended. Start again from the channel.",
                      "مهلت {window} این تسک پایان یافته است. از کانال دوباره شروع کنید."),
    "a_no_baseline": ("Baseline count unavailable. Reopen the task.", "شمارش پایه در دسترس نیست. تسک را دوباره باز کنید."),
    "a_count_pending": ("Awaiting count verification.", "در انتظار تأیید شمارش."),
    "a_paid": ("Verified ✅ Reward paid.", "تأیید شد ✅ پاداش واریز شد."),
    "a_limit": ("Daily limit of {n} tasks reached.", "سقف {n} تسک در روز تکمیل شده است."),
    "a_full": ("This task was just completed by others. Try the next one.", "ظرفیت این تسک همین الان تکمیل شد. تسک بعدی را امتحان کنید."),
    "a_task_id_bad": ("This task ID is invalid. Use a fresh post from the channel.",
                      "شناسه‌ی این تسک نامعتبر است. از یک پست تازه‌ی کانال استفاده کنید."),
    "a_inactive": ("This task is no longer active.", "این تسک دیگر فعال نیست."),
    "a_no_deeplink": ("The reward page link is unavailable.", "لینک صفحه‌ی دریافت پاداش در دسترس نیست."),
    "a_step_expired": ("This step has expired. Place the order again.",
                       "این مرحله منقضی شده است. ثبت سفارش را دوباره شروع کنید."),
    "a_window_bad": ("Invalid time limit.", "مهلت نامعتبر است."),
    "a_claim_ok": ("✅ Verified! +{reward} ⭐ added to your balance.", "✅ تأیید شد! +{reward} ⭐ به موجودی‌ات اضافه شد."),
    "a_claim_fail": ("❌ Reaction not detected. React to the post, then press the button again.", "❌ ریکشن شناسایی نشد؛ ریکشن نزده‌ای. به پست ریکشن بده و دوباره دکمه را بزن."),
    "a_claim_checking": ("⏳ Checking your reaction… live progress is in your chat with the bot.", "⏳ در حال بررسی ریکشن… نوار پیشرفت را در چت ربات ببین."),
    "claim_progress": ("<b>⏳ Checking your reaction</b>\n\n<code>{bar}</code> {pct}%\n<i>Please wait a few seconds…</i>", "<b>⏳ در حال بررسی ریکشن</b>\n\n<code>{bar}</code> {pct}٪\n<i>چند ثانیه صبر کن…</i>"),
    "claim_progress_ok": ("<b>✅ Verified!</b>\n\n<code>{bar}</code> 100%\n+{reward} ⭐ added to your balance.", "<b>✅ تأیید شد!</b>\n\n<code>{bar}</code> ۱۰۰٪\n+{reward} ⭐ به موجودی‌ات اضافه شد."),
    "claim_progress_fail": ("<b>❌ Reaction not detected</b>\n\nReact to the post, then press the button again.", "<b>❌ ریکشن شناسایی نشد</b>\n\nبه پست ریکشن بده و دوباره دکمه را بزن."),
        "a_mission_first": ("Press “Mission” first, do the task, then press “Claim”.", "اول دکمه‌ی «ماموریت» را بزن، تسک را انجام بده، بعد «پاداش» را بزن."),
    "b_view": ("👁 View", "👁 بازدید"),
    "claim_view_page": ("<b>👁 View the post</b>\n\nTap the button, then go back to the channel and press “Claim”.", "<b>👁 بازدید از پست</b>\n\nروی دکمه بزن، بعد به کانال برگرد و دکمه‌ی «پاداش» را بزن."),
    "a_claim_wait": ("⏳ Your previous check is still running.", "⏳ بررسی قبلی تو هنوز در حال انجام است."),
    "a_window_only": ("Only 15 seconds or 1 minute can be selected.", "فقط ۱۵ ثانیه یا ۱ دقیقه قابل انتخاب است."),
    "a_count_stale": ("The count is outdated. Add or remove a reaction to refresh it.",
                      "شمارش قدیمی است. برای به‌روزرسانی، یک واکنش اضافه یا حذف کنید."),
    "a_window_set": ("Time limit set to {window}.", "مهلت روی {window} تنظیم شد."),
    "a_max_active": ("You can have at most {n} active orders.", "حداکثر {n} سفارش فعال می‌توانید داشته باشید."),
    "a_no_funds": ("Insufficient balance.", "موجودی کافی نیست."),
    "a_admin_check_pre": ("The destination check is temporarily unavailable. No Stars were charged. Try again.",
                          "بررسی ادمین مقصد موقتاً ممکن نیست و استارزی کسر نشد. دوباره تلاش کنید."),
    "a_admin_needed": ("The bot must be an administrator of the destination until the order ends. No Stars were charged.",
                       "ربات باید تا پایان سفارش در مقصد ادمین باشد. استارزی کسر نشد."),
    "a_baseline_stale": ("The baseline count is outdated. Send the post link again to refresh monitoring.",
                         "شمارش پایه قدیمی است. برای تازه‌سازی پایش، لینک پست را دوباره ارسال کنید."),
    "a_showcase_down": ("The showcase is unavailable.", "ویترین در دسترس نیست."),
    "a_my_empty": ("You have not placed any order yet.", "هنوز سفارشی ثبت نکرده‌اید."),
    "a_published": ("Order placed.", "سفارش ثبت شد."),
    "a_cancel_inactive": ("This order is not active.", "این سفارش فعال نیست."),
    "a_cancelled": ("Cancelled. {n} Stars refunded.", "لغو شد. {n} استارز بازگردانده شد."),
})
