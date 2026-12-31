from os import environ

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
