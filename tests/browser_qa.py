"""Opt-in loopback fixture for browser automation, outside ordinary pytest discovery."""

import os
import re
from pathlib import Path
from secrets import token_urlsafe
from time import monotonic, sleep
from uuid import uuid4

import pytest
from celery.contrib.testing.worker import start_worker
from django.core import mail
from django.db import connection
from django.utils import timezone
from pytest_django.live_server_helper import LiveServer

from apps.accounts.mfa import authenticator, factor_for
from apps.accounts.models import AuditEvent
from apps.content.importer import import_content
from apps.content.models import Entry, Job, Revision
from apps.notifications.delivery import dispatch
from apps.quotes.models import QuoteRequest
from config.celery import app


def seed_articles():
    from django.contrib.auth import get_user_model

    reviewer = get_user_model().objects.create_user("qa-reviewer", is_staff=True)
    entry = Entry.objects.create(kind="article", slug="qa-moving-guide")
    source = None
    for language in ("en", "fa", "pa", "zh-hans"):
        payload = {
            "title": "QA moving guide",
            "summary": "Fictional browser test",
            "body": "## QA moving guide\n\nFictional browser test",
            "service": "packing-services",
            "city": "vancouver",
            "category": "Planning",
        }
        revision = entry.revisions.create(
            language=language,
            payload=payload,
            source=source,
            state="published",
            reviewer=reviewer,
            approved_at=timezone.now(),
            seed=True,
        )
        if language == "en":
            source = revision


def browser_forms(get_response):
    """Prefill only the disposable staff account. Django still validates both POSTs."""

    def middleware(request):
        if request.path.endswith("/chat/") and request.method == "POST":
            # Keep the busy state observable in a fast local browser.
            sleep(0.45)
        response = get_response(request)
        if request.method != "GET" or response.status_code != 200:
            return response
        if request.path == "/staff/login/" and hasattr(browser_forms, "password"):
            fields = {"username": "qa-staff", "password": browser_forms.password}
        elif request.path == "/staff/verify/" and hasattr(browser_forms, "factor"):
            fields = {"code": authenticator(browser_forms.factor).now()}
        else:
            return response
        html = response.content.decode()
        for name, value in fields.items():
            html = re.sub(
                rf'<input [^>]*name="{name}"[^>]*>',
                f'<input type="hidden" name="{name}" value="{value}">',
                html,
                count=1,
            )
        response.content = html
        return response

    return middleware


@pytest.fixture
def browser_site(settings, transactional_db):
    """Run explicitly with pytest -s. The driver signals completion via a fresh file."""
    stop = Path(os.environ["MOVEMATE_BROWSER_DONE"])
    assert not stop.exists()
    assert os.environ.get("DJANGO_SETTINGS_MODULE") == "config.settings.testing"
    assert re.fullmatch(r"test_movemate_[a-f0-9]{32}", connection.settings_dict["NAME"])
    assert connection.settings_dict["USER"] == "movemate_test"
    assert settings.NOTIFICATION_CHANNEL == "test"
    assert settings.EMAIL_BACKEND == "django.core.mail.backends.locmem.EmailBackend"
    settings.ALLOWED_HOSTS = ["127.0.0.1"]
    settings.SESSION_COOKIE_NAME = f"qa_{uuid4().hex}"
    settings.CSRF_COOKIE_NAME = f"qa_{uuid4().hex}"
    settings.LANGUAGE_COOKIE_NAME = f"qa_{uuid4().hex}"
    settings.DEBUG = settings.CMS_ENABLED = settings.EDITORIAL_MOCK_ENABLED = True
    settings.CELERY_BROKER_URL = "redis://127.0.0.1:56379/0"
    settings.MIDDLEWARE = [*settings.MIDDLEWARE, f"{__name__}.browser_forms"]
    import_content()
    seed_articles()

    def serve():
        server = LiveServer("127.0.0.1:0")
        try:
            print(f"Browser QA ready at {server.url}", flush=True)
            deadline = monotonic() + 600
            while not stop.exists():
                if monotonic() >= deadline:
                    pytest.fail("Browser verification timed out")
                sleep(0.2)
        finally:
            server.stop()

    return serve


def test_messenger(browser_site):
    from apps.chatbot.models import Turn

    browser_site()
    assert Turn.objects.filter(topic="service_packing-services").exists()
    assert not QuoteRequest.objects.exists()


def test_browser_qa(browser_site, settings, django_user_model, monkeypatch):
    settings.EDITORIAL_QUEUE = f"browser-{uuid4().hex}"
    monkeypatch.setitem(app.conf, "broker_url", settings.CELERY_BROKER_URL)
    monkeypatch.setitem(app.conf, "worker_enable_remote_control", False)
    app.loader.import_default_modules()
    assert not app.conf.task_always_eager
    assert app.tasks["content.generate"].app is app
    with app.connection_for_write() as broker:
        broker.ensure_connection(max_retries=0)
        assert broker.transport.driver_type == "redis"
    password = token_urlsafe(32)
    staff = django_user_model.objects.create_user(
        "qa-staff", is_staff=True, password=password
    )
    factor = factor_for(staff)
    factor.enrolled_at = timezone.now()
    factor.save()
    monkeypatch.setattr(browser_forms, "password", password, raising=False)
    monkeypatch.setattr(browser_forms, "factor", factor, raising=False)
    with start_worker(app, perform_ping_check=False, queues=[settings.EDITORIAL_QUEUE]):
        browser_site()

    assert AuditEvent.objects.filter(actor=staff, action="login_success").exists()
    assert Job.objects.filter(state="complete", result__state="draft").count() == 4
    assert Job.objects.filter(failure="invalid_or_stale", result=None).count() == 1
    assert Job.objects.get(inputs__topic="QA retry").inputs["retries"] == 1
    assert Job.objects.get(inputs__topic="QA retry").result.entry.revisions.count() == 1
    assert not Revision.objects.filter(author=staff).exclude(state="draft").exists()
    assert set(
        Job.objects.filter(operation="translation").values_list(
            "result__language", flat=True
        )
    ) == {"fa", "pa"}
    assert QuoteRequest.objects.count() == 2
    assert QuoteRequest.objects.filter(origin="chatbot").count() == 1
    dispatch()
    assert len(mail.outbox) == 4
    for quote in QuoteRequest.objects.all():
        assert quote.intents.filter(state="submitted").count() == 2
        messages = [
            item for item in mail.outbox if quote.customer_reference in item.body
        ]
        assert {item.to[0] for item in messages} == {quote.email, "sales@example.test"}
    print(
        "Verified MFA, five jobs, four drafts, two quotes and four captured messages."
    )


def measure_pages(get_response):
    """Expose lab results in the disposable page only. No reporting endpoint."""

    def middleware(request):
        response = get_response(request)
        if request.path in {"/en/", "/fa/"} and response.status_code == 200:
            script = Path(__file__).with_name("lab.js").read_bytes()
            response.content = response.content.replace(
                b"</head>", b"<script>" + script + b"</script></head>"
            )
            response["Content-Length"] = str(len(response.content))
            policy = response["Content-Security-Policy"]
            response["Content-Security-Policy"] = policy.replace(
                "script-src 'self'",
                "script-src 'self' 'sha256-" + script_hash(script) + "'",
            )
        return response

    return middleware


def script_hash(script):
    from base64 import b64encode
    from hashlib import sha256

    return b64encode(sha256(script).digest()).decode()


def test_lab(browser_site, settings):
    settings.MIDDLEWARE = [f"{__name__}.measure_pages", *settings.MIDDLEWARE]
    browser_site()
    assert not QuoteRequest.objects.exists()


def test_sprint3_browser(browser_site, settings):
    from apps.core.models import DailyEvent

    settings.ANALYTICS_MODE = "local"
    settings.REVIEW_MODE = "mock"
    settings.CAMPAIGN_SOURCES = ("instagram",)
    browser_site()
    assert DailyEvent.objects.filter(event="service_view", source="instagram").exists()
    assert not QuoteRequest.objects.exists()
