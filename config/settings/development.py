from os import environ

from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F403

SECRET_KEY = (
    environ.get("DJANGO_SECRET_KEY")
    or "django-insecure-movemate-local-development-only"
)
DEBUG = environ.get("DJANGO_DEBUG", "1") == "1"
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]"]
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": environ.get("POSTGRES_DB", "movemate"),
        "USER": environ.get("POSTGRES_USER", "movemate"),
        "PASSWORD": environ.get("POSTGRES_PASSWORD", "movemate-local-only"),
        "HOST": environ.get("POSTGRES_HOST", "127.0.0.1"),
        "PORT": environ.get("POSTGRES_PORT", "55432"),
    }
}

ROOT_URLCONF = "config.demo_urls"
QUOTE_PHOTOS_ENABLED = True
LANGUAGE_COOKIE_SECURE = False
ALLOW_TRANSLATION_DRAFTS = True
COMPOSE_PREVIEWS = environ.get("MOVEMATE_COMPOSE_PREVIEWS") == "1"

CSRF_FAILURE_VIEW = "apps.core.errors.forbidden"

STAFF_MFA_KEY = environ.get("MOVEMATE_MFA_KEY", "")
CELERY_BROKER_URL = environ.get("MOVEMATE_REDIS_URL", "redis://127.0.0.1:56379/0")
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": CELERY_BROKER_URL,
        "OPTIONS": {"socket_timeout": 2, "socket_connect_timeout": 2},
    }
}
NOTIFICATION_CHANNEL = (
    "capture" if environ.get("MOVEMATE_CAPTURE") == "1" else "disabled"
)
EMAIL_HOST = environ.get("MOVEMATE_MAIL_HOST", "127.0.0.1")
NOTIFICATION_MAX_ATTEMPTS = int(environ.get("MOVEMATE_MAX_ATTEMPTS", "5"))
if not 1 <= NOTIFICATION_MAX_ATTEMPTS <= 10:
    raise ImproperlyConfigured("MOVEMATE_MAX_ATTEMPTS must be between 1 and 10.")
EMAIL_PORT = 1025
EMAIL_TIMEOUT = 5
STAFF_RECIPIENT = environ.get("MOVEMATE_STAFF_RECIPIENT", "sales@example.test")
STAFF_ORIGIN = environ.get("MOVEMATE_STAFF_ORIGIN", "")

ANALYTICS_MODE = "local" if environ.get("MOVEMATE_ANALYTICS") == "local" else "disabled"
CAMPAIGN_SOURCES = tuple(environ.get("MOVEMATE_CAMPAIGN_SOURCES", "").split(","))
REVIEW_MODE = "mock" if environ.get("MOVEMATE_REVIEWS") == "mock" else "disabled"
CMS_ENABLED = True
EDITORIAL_MOCK_ENABLED = True
