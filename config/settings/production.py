from os import environ

from django.core.exceptions import ImproperlyConfigured
from django.http.request import split_domain_port

from config.origins import valid_origin

from .base import *  # noqa: F403


def required(name):
    value = environ.get(name, "").strip()
    if not value:
        raise ImproperlyConfigured(f"{name} must be configured in production.")
    return value


SECRET_KEY = required("DJANGO_SECRET_KEY")
if (
    SECRET_KEY.startswith("django-insecure-")
    or len(SECRET_KEY) < 50
    or len(set(SECRET_KEY)) < 5
    or SECRET_KEY.lower().startswith(("change-me", "replace-me"))
):
    raise ImproperlyConfigured("Use a strong production DJANGO_SECRET_KEY.")
if environ.get("DJANGO_DEBUG", "0").lower() not in {"0", "false"}:
    raise ImproperlyConfigured("DJANGO_DEBUG must be disabled in production.")

ALLOWED_HOSTS = [host.strip() for host in required("DJANGO_ALLOWED_HOSTS").split(",")]
if any(
    not domain or port or domain.startswith(".")
    for domain, port in map(split_domain_port, ALLOWED_HOSTS)
):
    raise ImproperlyConfigured("DJANGO_ALLOWED_HOSTS must contain explicit hostnames.")

CANONICAL_ORIGIN = environ.get("MOVEMATE_CANONICAL_ORIGIN", "").strip()
if CANONICAL_ORIGIN and not valid_origin(CANONICAL_ORIGIN, ALLOWED_HOSTS):
    raise ImproperlyConfigured("Use an approved HTTPS canonical origin.")

database_password = required("POSTGRES_PASSWORD")
if database_password.lower().startswith(("movemate-local", "change-me", "replace-me")):
    raise ImproperlyConfigured("Use separate production PostgreSQL credentials.")

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": required("POSTGRES_DB"),
        "USER": required("POSTGRES_USER"),
        "PASSWORD": database_password,
        "HOST": required("POSTGRES_HOST"),
        "PORT": environ.get("POSTGRES_PORT", "5432"),
    }
}
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "no-referrer"
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
LANGUAGE_COOKIE_SECURE = True
SESSION_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_SECURE = True
CSRF_COOKIE_HTTPONLY = True
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000

# Staff routes remain unmounted until separate release approval.
if environ.get("MOVEMATE_CAPTURE") == "1":
    raise ImproperlyConfigured("Local email capture is forbidden in production.")
if environ.get("MOVEMATE_ENABLE_STAFF") == "1":
    raise ImproperlyConfigured(
        "Production staff activation requires a separate release."
    )
