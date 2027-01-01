import hashlib
import os
from dataclasses import replace
from datetime import timedelta
from io import StringIO
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4
from xml.etree import ElementTree

import pytest
from django.core.management import CommandError, call_command
from django.test import Client
from django.utils import timezone
from redis.exceptions import ConnectionError
from test_phase5 import image, payload

from apps.accounts.models import AuditEvent
from apps.chatbot.models import Conversation
from apps.content.models import Entry
from apps.content.workflow import save, transition
from apps.core.models import DailyEvent
from apps.core.trust import Video
from apps.quotes import storage
from apps.quotes.models import QuoteRequest
from apps.quotes.retention import sweep

pytestmark = pytest.mark.django_db


def test_seo_eligibility(client, settings):
    assert b"Disallow: /\n" in client.get("/robots.txt").content
    assert not list(ElementTree.fromstring(client.get("/sitemap.xml").content))
    settings.ALLOWED_HOSTS = ["testserver", "www.example.test"]
    settings.CANONICAL_ORIGIN = "https://www.example.test"
    origin = settings.CANONICAL_ORIGIN
    xml = ElementTree.fromstring(client.get("/sitemap.xml").content)
    paths = [node.text for node in xml.iter() if node.tag.endswith("loc")]
    assert origin + "/en/services/packing-services/" in paths
    assert all(path.startswith(origin + "/en/") for path in paths)
    assert not any(
        piece in path
        for path in paths
        for piece in ("quote", "staff", "chat", "blog", "privacy")
    )
    page = client.get("/en/?ref=test").content
    assert b'property="og:url" content="https://www.example.test/en/"' in page
    assert (
        b'hreflang="x-default"' in page
        and b'property="og:description" content="Plan' in page
    )
    assert b"AggregateRating" not in page
    assert b"Disallow: /staff/" in client.get("/robots.txt").content
    for origin in (
        "http://www.example.test",
        "https://localhost",
        "https://abc.trycloudflare.com",
    ):
        settings.CANONICAL_ORIGIN = origin
        assert not list(ElementTree.fromstring(client.get("/sitemap.xml").content))
        assert b"canonical" not in client.get("/en/").content


def test_mock_is_local_only(settings, client):
    settings.REVIEW_MODE = "mock"
    settings.DEBUG = True
    assert b"Mock" in client.get("/en/").content
    assert b"Mock" not in client.get("/en/", REMOTE_ADDR="192.0.2.4").content
    settings.REVIEW_MODE = "live"
    settings.PAID_INTEGRATIONS_ENABLED = True
    settings.REVIEW_PLACE_ID = "test"
    settings.REVIEW_APPROVED_IDS = {"demo"}
    settings.REVIEW_PROVIDER = lambda _: (_ for _ in ()).throw(TimeoutError())
    assert (
        b"Verified reviews are not available yet" in client.get("/en/reviews/").content
    )


def test_video_publication(settings, tmp_path, client, django_user_model):
    settings.CMS_ENABLED = True
    settings.EDITORIAL_VIDEO_ROOT = tmp_path
    assets = [
        b"0123ftypisom",
        b"\x89PNG\r\n\x1a\n",
        b"WEBVTT\n\n00:00.000 --> 00:01.000\nExample",
    ]
    for name, data in zip(["clip.mp4", "cover.png", "text.vtt"], assets, strict=True):
        (tmp_path / name).write_bytes(data)
    clip = Video(
        "example",
        "Clip",
        "Demo",
        "media/clip.mp4",
        "media/cover.png",
        "media/text.vtt",
        "Example",
        2,
        True,
        "consent-test",
        consent_acknowledged=True,
        approved_assets=tuple(hashlib.sha256(blob).hexdigest() for blob in assets),
    )
    settings.EDITORIAL_VIDEOS = (clip,)
    entry = Entry.objects.create(kind="video", slug="example")
    staff = django_user_model.objects.create_user("editor", is_staff=True)
    revision = save(
        entry,
        "en",
        dict(
            title="Clip",
            summary="Demo",
            transcript="Example",
            video_source="example",
            order=1,
        ),
        staff,
        None,
    )
    url = "/en/videos/example/source/"
    assert client.get(url).status_code == 404
    for action in ("review", "approve", "publish"):
        transition(revision, action, staff)
    html = client.get("/en/").content
    assert url.encode() in html
    assert html.count(b"<video ") == 1
    assert b'preload="none"' in html and b"autoplay" not in html
    assert b'kind="captions"' in html and b"Example" in html
    assert client.get("/en/videos/example/captions/")["Content-Type"] == "text/vtt"
    assert client.get("/en/videos/example/poster/")["Content-Type"] == "image/png"
    assert client.get(url).status_code == 200
    assert client.get("/fa/videos/example/source/").status_code == 404
    assert client.get("/en/videos/example/private/").status_code == 404
    settings.EDITORIAL_VIDEOS = (replace(clip, consent_acknowledged=False),)
    assert client.get(url).status_code == 404
    settings.EDITORIAL_VIDEOS = (clip,)
    (tmp_path / "clip.mp4").write_bytes(b"0123ftypisomchanged")
    assert client.get(url).status_code == 404
    transition(revision, "unpublish", staff)
    assert b"<video " not in client.get("/en/").content


def test_opt_in_and_deduplication(client, settings, django_capture_on_commit_callbacks):
    endpoint = "/en/analytics/event/"
    settings.CAMPAIGN_SOURCES = ("instagram",)
    assert client.post(endpoint, {"event": "quote_start"}).status_code == 404
    settings.ANALYTICS_MODE = "local"
    assert client.post(endpoint, {"event": "quote_start"}).status_code == 404
    assert (
        Client(enforce_csrf_checks=True)
        .post("/en/analytics/preference/", {"choice": "yes"})
        .status_code
        == 403
    )
    client.post("/en/analytics/preference/", {"choice": "yes"})
    assert (
        "movemate_campaign"
        not in client.get("/en/?utm_source=customer@example.test").cookies
    )
    client.get("/en/?utm_source=instagram")
    assert (
        client.post(
            endpoint, {"event": "quote_start", "email": "demo@example.test"}
        ).status_code
        == 400
    )
    assert client.post(endpoint, {"event": "quote_success"}).status_code == 400
    assert client.post(endpoint, {"event": "quote_start"}).status_code == 204
    values = payload(client)
    with django_capture_on_commit_callbacks(execute=True):
        for _ in range(2):
            assert client.post("/en/quote/", values).status_code == 302
            client.get("/en/quote/received/")
    assert QuoteRequest.objects.get().campaign_source == "instagram"
    assert DailyEvent.objects.get(event="quote_success").count == 1
    assert DailyEvent.objects.count() == 2
    client.post("/en/analytics/preference/", {"choice": "no"})
    assert client.post(endpoint, {"event": "quote_start"}).status_code == 404
    assert b"analytics.js" not in client.get("/en/").content


def test_redis_limits(settings, monkeypatch):
    from django.core.cache.backends.redis import RedisCache

    from apps.quotes import limits

    url = os.environ.get("MOVEMATE_TEST_REDIS_URL")
    if not url:
        pytest.skip("Set the local Redis test URL")
    assert url in {"redis://127.0.0.1:56379/0", "redis://redis:6379/0"}
    settings.QUOTE_REQUESTS_PER_HOUR = 1
    prefix = uuid4().hex
    for expected in (200, 429):
        monkeypatch.setattr(limits, "cache", RedisCache(url, {"KEY_PREFIX": prefix}))
        assert Client().post("/en/quote/", {}).status_code == expected
    assert Client().post("/en/quote/", {}, REMOTE_ADDR="192.0.2.4").status_code == 200
    with patch("apps.quotes.limits.cache.add", side_effect=ConnectionError):
        assert Client().post("/en/quote/", {}).status_code == 503
    assert not QuoteRequest.objects.exists()


@pytest.mark.django_db(transaction=True)
def test_retention_in_isolation(client, settings):
    from django.db import connection

    assert connection.settings_dict["NAME"].startswith("test_movemate_")
    assert connection.settings_dict["USER"] == "movemate_test"
    assert (
        client.post("/en/quote/", {**payload(client), "photos": image()}).status_code
        == 302
    )
    quote = QuoteRequest.objects.get()
    photo = quote.attachments.get()
    path = Path(settings.MEDIA_ROOT) / storage.filename(photo.storage_key)
    old = timezone.now() - timedelta(days=400)
    quote.intents.update(state="failed")
    QuoteRequest.objects.update(created_at=old)
    quote.attachments.update(expires_at=old)
    Conversation.objects.create(language="en", expires_at=old, quote=quote)
    Conversation.objects.create(language="en", expires_at=old, legal_hold=True)
    results = StringIO()
    call_command("retention", stdout=results)
    assert "Dry run" in results.getvalue() and path.is_file()
    with pytest.raises(CommandError):
        call_command("retention", apply=True)
    settings.RETENTION_ENABLED = True
    QuoteRequest.objects.update(legal_hold=True)
    assert sweep(apply=True) == {"chats": 0, "photos": 0, "quotes": 0}
    QuoteRequest.objects.update(legal_hold=False)
    quote.attachments.update(legal_hold=True)
    assert sweep(apply=True)["quotes"] == 0 and path.is_file()
    quote.attachments.update(legal_hold=False)
    assert sweep(apply=True) == {"chats": 1, "photos": 1, "quotes": 1}
    assert not path.exists() and Conversation.objects.get().legal_hold
    assert sweep(apply=True) == {"chats": 0, "photos": 0, "quotes": 0}
    assert AuditEvent.objects.filter(action="retention_applied").exists()


def test_ready_and_security_headers(client):
    assert client.get("/ready/").json() == {"status": "ok"}
    with patch("apps.core.views.cache.get", side_effect=ConnectionError):
        response = client.get("/ready/")
        assert response.status_code == 503
        assert response.json() == {"status": "unavailable"}
        assert client.get("/health/").status_code == 200
    page = client.get("/en/")
    policy = page.headers["Content-Security-Policy"]
    assert "script-src 'self';" in policy and "frame-ancestors 'none'" in policy
    assert page.headers["X-Frame-Options"] == "DENY"
    assert page.headers["X-Content-Type-Options"] == "nosniff"
    assert "noindex" in client.get("/staff/").headers["X-Robots-Tag"]


def test_audited_hold_controls():
    chat = Conversation.objects.create(language="en")
    with pytest.raises(CommandError):
        call_command("legal_hold", "chat", str(chat.pk), "hold", case="42")
    for action in ("hold", "hold", "release"):
        call_command(
            "legal_hold", "chat", str(chat.pk), action, case="42", confirm=True
        )
        chat.refresh_from_db()
        assert chat.legal_hold == (action == "hold")
    assert AuditEvent.objects.filter(target=42).count() == 2


def test_article_sitemap_requires_current_public_dependencies(
    settings, client, django_user_model
):
    settings.CMS_ENABLED = True
    settings.ALLOWED_HOSTS = ["testserver", "www.example.test"]
    settings.CANONICAL_ORIGIN = "https://www.example.test"
    staff = django_user_model.objects.create_user("reviewer", is_staff=True)
    entry = Entry.objects.create(kind="article", slug="qa-article")
    revision = save(
        entry,
        "en",
        dict(
            title="Guide",
            summary="A sample",
            body="Sample text",
            city="vancouver",
            service="packing-services",
            category="Planning",
        ),
        staff,
        None,
    )
    url = b"/en/blog/qa-article/"
    assert url not in client.get("/sitemap.xml").content
    for action in ("review", "approve", "publish"):
        transition(revision, action, staff)
    assert url in client.get("/sitemap.xml").content
    assert b"/fa/blog/" not in client.get("/sitemap.xml").content
    Entry.objects.create(kind="city", slug="vancouver", archived=True)
    assert url not in client.get("/sitemap.xml").content
    page = client.get(url.decode())
    assert b' rel="canonical"' not in page.content
    assert b"/en/service-areas/vancouver/" not in page.content
    assert b"noindex" in page.headers["X-Robots-Tag"].encode()


def test_chat_conversion_once(client, settings, django_capture_on_commit_callbacks):
    settings.CMS_ENABLED = True
    settings.ANALYTICS_MODE = "local"
    client.post("/en/analytics/preference/", {"choice": "yes"})
    url = "/en/chat/"
    client.post(url, {"action": "start", "consent": "yes"})
    fields = dict(
        full_name="Test",
        phone="604-555-0142",
        email="qa@example.test",
        moving_date=timezone.localdate() + timedelta(days=10),
        acknowledge="on",
    )
    review = client.post(url, dict(fields, action="review")).context["review"]
    assert not DailyEvent.objects.exists()
    with django_capture_on_commit_callbacks(execute=True):
        for _ in range(2):
            response = client.post(url, dict(fields, action="confirm", review=review))
            assert response.context["reference"]
    assert DailyEvent.objects.get(event="chat_quote_success").count == 1
    assert QuoteRequest.objects.count() == 1
