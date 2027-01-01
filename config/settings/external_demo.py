import os
import re

from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F403

DEBUG = False
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedStaticFilesStorage"},
}
hostname = os.environ.get("DEMO_HOSTNAME", "")
if not re.fullmatch(
    r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.trycloudflare\.com", hostname
):
    raise ImproperlyConfigured("Set DEMO_HOSTNAME to the exact Quick Tunnel hostname.")

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
password = os.environ.get("DEMO_DB_PASSWORD", "")
if not re.fullmatch(r"[a-f0-9]{96}", SECRET_KEY) or not re.fullmatch(
    r"[a-f0-9]{64}", password
):
    raise ImproperlyConfigured("Use the independent random secrets from .env.demo.")

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "HOST": "127.0.0.1",
        "PORT": "55433",
        "NAME": "movemate_external_demo",
        "USER": "movemate_demo",
        "PASSWORD": password,
    }
}
ALLOWED_HOSTS = [hostname]
CSRF_TRUSTED_ORIGINS = [f"https://{hostname}"]
ROOT_URLCONF = "config.external_demo_urls"
ALLOW_TRANSLATION_DRAFTS = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
SECURE_SSL_REDIRECT = True
SECURE_REFERRER_POLICY = "same-origin"
DATA_UPLOAD_MAX_MEMORY_SIZE = 16384
DATA_UPLOAD_MAX_NUMBER_FIELDS = 16
DATA_UPLOAD_MAX_NUMBER_FILES = 0
MIDDLEWARE = [
    "config.demo_middleware.DemoBoundary",
    "django.middleware.security.SecurityMiddleware",
    "apps.core.security.ResponsePolicy",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "apps.core.localization.PublicLocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "config.demo_middleware.QuoteLimit",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

CSRF_FAILURE_VIEW = "apps.core.errors.forbidden"
