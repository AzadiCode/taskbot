# -*- coding: utf-8 -*-
"""شیم سازگاری: gunicorn taskbot:app بدون تغییر کار می‌کند؛ همه‌چیز از app.py لود می‌شود.
Compat shim so the existing deploy command `gunicorn taskbot:app` keeps working unchanged.
The real entry point and PARTS table live in app.py."""
from app import app                    # noqa: F401
