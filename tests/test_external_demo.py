import importlib
from collections import deque
from datetime import timedelta
from urllib.parse import urlencode

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.test import Client, override_settings
from django.utils import timezone

from config.demo_middleware import QuoteLimit

HOST = "sample.trycloudflare.com"


@pytest.fixture
def demo(monkeypatch, tmp_path):
    monkeypatch.setenv("DEMO_HOSTNAME", HOST)
    monkeypatch.setenv("DJANGO_SECRET_KEY", "a" * 96)
    monkeypatch.setenv("DEMO_DB_PASSWORD", "b" * 64)
    monkeypatch.setenv("POSTGRES_PORT", "55432")
    monkeypatch.setattr(QuoteLimit, "attempts", deque())
    module = importlib.import_module("config.settings.external_demo")
    config = importlib.reload(module)
    db = config.DATABASES["default"]
    assert (db["NAME"], db["USER"], db["HOST"], db["PORT"]) == (
        "movemate_external_demo",
        "movemate_demo",
        "127.0.0.1",
        "55433",
    )
    # Keep pytest's isolated test database, never the demo database.
    options = {
        k: v for k, v in vars(config).items() if k.isupper() and k != "DATABASES"
    }
    # WhiteNoise indexes the collected directory at startup. Use an isolated static root.
    options["STATIC_ROOT"] = tmp_path / "staticfiles"
    options["STATIC_ROOT"].mkdir()
    with override_settings(**options):
        yield Client(
            enforce_csrf_checks=True, HTTP_HOST=HOST, HTTP_X_FORWARDED_PROTO="https"
        )


@pytest.mark.parametrize(
    "host",
    [
        "",
        "*",
        ".trycloudflare.com",
        "x.example.com",
        "x.trycloudflare.com:443",
        "bad-.trycloudflare.com",
    ],
)
def test_invalid_hostname(monkeypatch, host):
    monkeypatch.setenv("DEMO_HOSTNAME", host)
    with pytest.raises(ImproperlyConfigured, match="DEMO_HOSTNAME"):
        importlib.reload(importlib.import_module("config.settings.external_demo"))


@pytest.mark.parametrize("key", ["DJANGO_SECRET_KEY", "DEMO_DB_PASSWORD"])
def test_missing_secret(monkeypatch, key):
    monkeypatch.setenv("DEMO_HOSTNAME", HOST)
    monkeypatch.setenv("DJANGO_SECRET_KEY", "a" * 96)
    monkeypatch.setenv("DEMO_DB_PASSWORD", "b" * 64)
    monkeypatch.delenv(key)
    with pytest.raises(ImproperlyConfigured, match="independent random secrets"):
        importlib.reload(importlib.import_module("config.settings.external_demo"))


def test_restricted_routes(demo, settings):
    assert not settings.DEBUG and not settings.PAID_INTEGRATIONS_ENABLED
    assert not settings.QUOTE_PHOTOS_ENABLED
    assert settings.NOTIFICATION_CHANNEL == "disabled"
    for endpoint in ("/staff/verify/", "/staff/export/", "/staff/audit/"):
        assert demo.get(endpoint).status_code == 404
    assert b'name="photos"' not in demo.get("/en/quote/").content
    assert demo.post("/en/quote/", {"photos": "sample"}).status_code == 415
    assert (
        demo.get(
            "/staff/00000000-0000-0000-0000-000000000000/photos/00000000-0000-0000-0000-000000000000/"
        ).status_code
        == 404
    )
    assert settings.CSRF_TRUSTED_ORIGINS == [f"https://{HOST}"]
    for path in ("/staff/", "/staff/login/", "/staff/logout/", "/admin/"):
        assert demo.get(path).status_code == 404
    for headers in (
        {"HTTP_HOST": "wrong.example"},
        {"REMOTE_ADDR": "192.0.2.1"},
        {"HTTP_X_FORWARDED_PROTO": "https,http"},
        {"HTTP_X_FORWARDED_PROTO": "http"},
    ):
        assert demo.get("/", **headers).status_code == 400
    page = demo.get("/en/")
    assert page.status_code == 200 and page.wsgi_request.is_secure()
    assert b"fictional details only" in page.content
    assert "noindex" in page["X-Robots-Tag"]
    assert (
        demo.post(
            "/quote/", "x=1", content_type="application/x-www-form-urlencoded"
        ).status_code
        == 403
    )
    assert (
        demo.post(
            "/quote/", "x" * 17000, content_type="application/x-www-form-urlencoded"
        ).status_code
        == 413
    )


@pytest.mark.django_db
def test_demo_quote_and_limit(demo):
    page = demo.get("/en/quote/")
    token = page.cookies["csrftoken"]
    assert token["secure"]
    data = {
        "full_name": "Demo Customer",
        "phone": "604-555-0142",
        "email": "demo@example.test",
        "moving_date": timezone.localdate() + timedelta(days=14),
        "acknowledge": "on",
        "csrfmiddlewaretoken": token.value,
        "submission_key": page.context["submission_key"],
    }

    def submit(origin, path="/quote/"):
        return demo.post(
            path,
            urlencode(data),
            content_type="application/x-www-form-urlencoded",
            HTTP_ORIGIN=origin,
        )

    assert submit("https://wrong.example").status_code == 403
    response = submit(f"https://{HOST}")
    assert response.status_code == 302 and response.cookies["sessionid"]["secure"]
    assert b"MM-" in demo.get(response.url).content
    assert demo.get(response.url, HTTP_COOKIE="").status_code == 302
    data["phone"] = "invalid"
    for _ in range(29):
        assert submit(f"https://{HOST}").status_code == 200
    assert submit(f"https://{HOST}").status_code == 429
    assert submit(f"https://{HOST}", "/fa/quote/").status_code == 429


def test_external_editorial_boundaries(demo):
    for url in ("/en/", "/fa/reviews/", "/pa/blog/", "/zh-hans/services/"):
        page = demo.get(url)
        assert page.status_code == 200 and "noindex" in page["X-Robots-Tag"]
        assert b"hreflang=" not in page.content
        assert b"Sample reviewer" not in page.content and b"<video" not in page.content
    for url in (
        "/_preview/trust/",
        "/en/blog/vancouver-moving-checklist/",
        "/admin/",
        "/staff/",
    ):
        assert demo.get(url).status_code == 404
