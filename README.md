# taskbot / Memberland (v67)

Memberland (ممبرلند) — bilingual (English / Persian) Telegram task-exchange bot.
Users earn Stars by completing tasks (join / reaction / view), then spend Stars to grow their own channels.

**Structure (v65 layout, v67 JFJ-clean copy):** the former single-file `taskbot.py` (~5,500 lines) is now a flat, numbered parts layout:
`01-core-* → 02-text-* → 03-ui-* → 04-users-* → 05-campaigns-* → 06-tasks-* → 07-order-flow → 08-growth-* → 09-admin-* → 10-handlers-* → 11-miniapp-* → 12-panel → 13/14 init & userbot bridge`.
`app.py` loads every part through the `PARTS` table (files start with a digit, so they are aliased as `bot_*`).
`taskbot.py` is a thin shim, so the existing deploy command still works.

**Start here:** [`PROJECT_GUIDE.md`](PROJECT_GUIDE.md) — file map, "if X broke → which file" table, text/button design system, and the rules for adding a new part.

## Run

```bash
pip install -r requirements.txt
gunicorn taskbot:app          # unchanged deploy command (or: python app.py)
```

Required env: `BOT_TOKEN`, `BASE_URL`, `MONGO_URI`, `ADMIN_IDS`, `TASKS_CHANNEL`, `TASKS_CHANNEL_URL`.
Optional env (economy, growth, admin panel, helper account): see `README_FA.txt` and `PROJECT_GUIDE.md`.

## Layout

| File | Role |
|---|---|
| `app.py` / `taskbot.py` | entry point (PARTS loader) / compat shim |
| `01-core-*` | env config, Flask app, Mongo + db helpers, Telegram layer |
| `02-text-*` | i18n engine + the single `S` strings registry (8 bilingual string files) |
| `03-ui-*` | inline keyboards + screen builders |
| `04..09` | users, referrals, showcase, tasks, orders, growth, admin |
| `10..14` | update routers, Mini App API, web panel, webhook, userbot bridge |
| `11-web-miniapp.html` | the Mini App (served at `/miniapp`) |
| `userbot.py` | read-only reaction-counter helper account (unchanged) |

Behavior, database schema, `callback_data` values, Flask routes and env names are frozen — v65 changed structure and copy; v67 cleaned the copy/UI to the JFJ reference style (no progress bars, one emoji per line, Persian-only channel-post buttons, Persian-first posts).
