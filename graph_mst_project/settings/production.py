"""
Production settings: use env for SECRET_KEY, DEBUG, DATABASE_URL.
PostgreSQL-ready via DATABASE_URL.
"""

import os
from .base import *

DEBUG = os.environ.get("DEBUG", "false").lower() in ("1", "true", "yes")
ALLOWED_HOSTS = os.environ.get("ALLOWED_HOSTS", "").split(",") or ["*"]
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY")
if not SECRET_KEY and not DEBUG:
    raise ValueError("Set DJANGO_SECRET_KEY in production")

# PostgreSQL from DATABASE_URL (e.g. postgres://user:pass@host:5432/dbname)
_db_url = os.environ.get("DATABASE_URL")
if _db_url and ("postgres" in _db_url or "postgresql" in _db_url):
    try:
        import dj_database_url
        DATABASES = {"default": dj_database_url.parse(_db_url, conn_max_age=600)}
    except ImportError:
        DATABASES = {
            "default": {
                "ENGINE": "django.db.backends.sqlite3",
                "NAME": BASE_DIR / "db.sqlite3",
            }
        }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
