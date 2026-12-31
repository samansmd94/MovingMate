from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.core.management.utils import get_random_secret_key

SETTINGS_DIRECTORY = Path(__file__).resolve().parents[1] / "config" / "settings"


def isolated_settings(name):
    spec = spec_from_file_location(
        f"config.settings.{name}", SETTINGS_DIRECTORY / f"{name}.py"
    )
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def configure_production(monkeypatch):
    values = {
        "DJANGO_SECRET_KEY": get_random_secret_key(),
        "DJANGO_DEBUG": "0",
        "DJANGO_ALLOWED_HOSTS": "movemate.example",
        "MOVEMATE_CAPTURE": "0",
        "MOVEMATE_ENABLE_STAFF": "0",
        "POSTGRES_DB": "config_only",
        "POSTGRES_USER": "config_only",
        "POSTGRES_PASSWORD": "config-check-only",
        "POSTGRES_HOST": "db.example",
    }
    for key, value in values.items():
        monkeypatch.setenv(key, value)


@pytest.mark.parametrize("inherited_capture", ["0", "1"])
def test_production_settings_are_secure_and_provider_credentials_do_not_activate_services(
    monkeypatch,
    inherited_capture,
):
    monkeypatch.setenv("MOVEMATE_CAPTURE", inherited_capture)
    configure_production(monkeypatch)
    monkeypatch.setenv("OPENAI_API_KEY", "fixture")
    monkeypatch.setenv("GOOGLE_PLACES_API_KEY", "fixture")
    production = isolated_settings("production")

    assert not production.DEBUG
    assert production.ALLOWED_HOSTS == ["movemate.example"]
    assert production.SESSION_COOKIE_SECURE
    assert production.CSRF_COOKIE_SECURE
    assert production.SECURE_SSL_REDIRECT
    assert not hasattr(production, "SECURE_PROXY_SSL_HEADER")
    assert not production.PAID_INTEGRATIONS_ENABLED
    assert production.NOTIFICATION_CHANNEL == "disabled"
    assert "dummy" in production.EMAIL_BACKEND
    assert production.ROOT_URLCONF == "config.urls"


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("DJANGO_SECRET_KEY", None),
        ("DJANGO_SECRET_KEY", "django-insecure-" + "not-a-production-key" * 4),
        ("DJANGO_ALLOWED_HOSTS", "*"),
        ("DJANGO_ALLOWED_HOSTS", ".movemate.example"),
        ("DJANGO_ALLOWED_HOSTS", "movemate.example:443"),
        ("DJANGO_DEBUG", "1"),
        ("MOVEMATE_CAPTURE", "1"),
        ("MOVEMATE_ENABLE_STAFF", "1"),
        ("POSTGRES_PASSWORD", "movemate-local-only"),
        ("POSTGRES_HOST", None),
    ],
)
def test_production_rejects_missing_or_unsafe_configuration(monkeypatch, key, value):
    configure_production(monkeypatch)
    if value is None:
        monkeypatch.delenv(key)
    else:
        monkeypatch.setenv(key, value)
    expected = key.split("_")[0] if value is None else None
    if key == "MOVEMATE_CAPTURE":
        expected = "Local email capture is forbidden in production"
    with pytest.raises(ImproperlyConfigured, match=expected):
        isolated_settings("production")


def test_testing_rejects_nonlocal_database_hosts(monkeypatch):
    monkeypatch.setenv("TEST_POSTGRES_HOST", "production.example")
    with pytest.raises(ImproperlyConfigured, match="local PostgreSQL"):
        isolated_settings("testing")


def test_development_import_requires_no_provider_credentials(monkeypatch):
    for name in ("DJANGO_SECRET_KEY", "OPENAI_API_KEY", "GOOGLE_PLACES_API_KEY"):
        monkeypatch.delenv(name, raising=False)

    development = isolated_settings("development")
    assert development.SECRET_KEY
    assert not development.PAID_INTEGRATIONS_ENABLED
    assert "dummy" in development.EMAIL_BACKEND
