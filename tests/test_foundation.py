from django.apps import apps
from django.contrib.auth import get_user_model
from django.db import connection
from django.urls import reverse


def test_foundation_configuration(settings):
    project_apps = {
        app.label for app in apps.get_app_configs() if app.name.startswith("apps.")
    }
    assert project_apps == {
        "accounts",
        "core",
        "quotes",
        "dashboard",
        "notifications",
        "content",
        "chatbot",
    }
    assert settings.AUTH_USER_MODEL == "accounts.User"
    assert get_user_model()._meta.pk.get_internal_type() == "BigAutoField"
    assert settings.LANGUAGE_CODE == "en"
    assert settings.TIME_ZONE == "America/Vancouver"
    assert settings.USE_TZ
    assert connection.vendor == "postgresql"
    assert settings.DATABASES["default"]["USER"] == "movemate_test"
    assert settings.DATABASES["default"]["TEST"]["NAME"].startswith("test_movemate_")
    assert settings.EMAIL_BACKEND == "django.core.mail.backends.locmem.EmailBackend"
    assert not settings.PAID_INTEGRATIONS_ENABLED


def test_health_is_database_independent_and_has_no_internal_details(client):
    response = client.get(reverse("health"))
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert "no-store" in response.headers["Cache-Control"]
    assert client.post(reverse("health")).status_code == 405


def test_staff_admin_and_registration_are_unmounted(client):
    for path in (
        "/admin/",
        "/admin/login/",
        "/accounts/login/",
        "/accounts/signup/",
        "/register/",
    ):
        assert client.get(path).status_code == 404
