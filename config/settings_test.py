"""Configuración local y de CI: SQLite temporal, sin MariaDB."""

import os

os.environ.setdefault("SECRET_KEY", "test-sin-secreto")
os.environ.setdefault("DEBUG", "False")

from config.settings import *  # noqa: F401,F403,E402

ALLOWED_HOSTS = ["testserver", "localhost", "127.0.0.1"]
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": os.environ.get("TEST_DB", "/tmp/abstergo-test.sqlite3"),
    }
}
MEDIA_ROOT = os.environ.get("TEST_MEDIA", "/tmp/abstergo-test-media")
MAILER_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
