# taskbot

Memberland (ممبرلند, @mmberland) — Telegram task-exchange bot (Flask + MongoDB) + Mini App.

**Structure (v65):** the bot is split into numbered files `NN-category-name.py` (core / text / ui / tasks / campaigns / growth / admin / router / miniapp / panel / boot).
`taskbot.py` is only a small loader — read **`PROJECT_GUIDE.md`** first: it maps every file and tells you which one to edit for each kind of change.

**v52 growth engine:** daily gift + streaks, lucky wheel, levels, achievements & invite ladder, weekly leaderboard with prizes,
smart reminders, golden hour, quick-quantity / repeat-campaign, admin broadcast queue, growth analytics,
auto channel posts and a cross-worker job lock. See `README_FA.txt` for details and the optional environment variables.

Run: `gunicorn taskbot:app`
