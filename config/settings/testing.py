from os import environ
from tempfile import TemporaryDirectory
from uuid import uuid4

from cryptography.fernet import Fernet
from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F403

SECRET_KEY = "django-insecure-movemate-isolated-testing-only"
ALLOWED_HOSTS = ["testserver", "localhost"]
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}
test_host = environ.get("TEST_POSTGRES_HOST", "127.0.0.1")
if test_host not in {"127.0.0.1", "localhost", "::1", "db"}:
    raise ImproperlyConfigured(
        "Testing requires a local PostgreSQL host or the Compose db service."
    )

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "movemate_test_control",
        "USER": "movemate_test",
        "PASSWORD": environ.get("TEST_POSTGRES_PASSWORD", "movemate-test-local-only"),
        "HOST": test_host,
        "PORT": environ.get("TEST_POSTGRES_PORT", "55432"),
        "TEST": {"NAME": f"test_movemate_{uuid4().hex}"},
    }
}

ROOT_URLCONF = "config.demo_urls"
QUOTE_PHOTOS_ENABLED = True
_test_media = TemporaryDirectory(prefix="movemate-test-")
MEDIA_ROOT = _test_media.name
LANGUAGE_COOKIE_SECURE = False
ALLOW_TRANSLATION_DRAFTS = True

CSRF_FAILURE_VIEW = "apps.core.errors.forbidden"

# Ephemeral test-only enrollment key and local email capture.
STAFF_MFA_KEY = Fernet.generate_key().decode()
NOTIFICATION_CHANNEL = "test"
STAFF_RECIPIENT = "sales@example.test"
STAFF_ORIGIN = "https://staff.example.test"
