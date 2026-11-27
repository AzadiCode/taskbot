# -*- coding: utf-8 -*-
"""ساخت Flask app و logger؛ نقطه‌ی مشترکی که همه‌ی فایل‌های بعدی از آن import می‌کنند.
هیچ route و منطقی اینجا نیست؛ اگر «app» پیدا نشد یا لاگ کار نکرد این‌جا را ببینید.
Flask app + logger creation. Nothing else; later parts import app/log from here."""

from flask import Flask
import logging

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("taskbot")

app = Flask(__name__)