from dataclasses import replace
from datetime import date

import pytest
from django.test import override_settings
from django.urls import clear_url_caches

from apps.core import trust

SAMPLE = trust.Review(
    "fixture",
    "id",
    "Example",
    5,
    "<script>alert(1)</script>",
    date(2026, 1, 1),
    "Example source",
)
VIDEO = trust.Video(
    "sample",
    "Illustration",
    "Preview",
    "media/clip.mp4",
    "media/clip.webp",
    "media/clip.vtt",
    "Example transcript",
    1,
    True,
    "consent-1",
)


def test_empty_public_content(client):
    for url in ("/en/", "/en/reviews/"):
        page = client.get(url)
        assert b"Sample reviewer" not in page.content
        assert b"Selected five-star reviews" not in page.content
        assert b"<video" not in page.content
        assert b"Fictional layout sample" not in page.content
    assert b"Verified reviews are not available yet." in page.content
    assert client.get("/_preview/trust/").status_code == 404


def test_populated_reviews(client, settings):
    batch = trust.ReviewSet(
        (SAMPLE,), True, "https://www.google.com/maps/example", 4.2, 45
    )
    settings.REVIEW_MODE = "live"
    settings.PAID_INTEGRATIONS_ENABLED = True
    settings.REVIEW_PLACE_ID = "fixture"
    settings.REVIEW_APPROVED_IDS = {"id"}
    settings.REVIEW_PROVIDER = lambda _: replace(
        batch,
        entries=(
            replace(
                SAMPLE,
                provider="google",
                approved=True,
                source_url="https://www.google.com/maps/review",
                profile_url="https://www.google.com/maps/author",
            ),
        ),
    )
    for path in ("/en/", "/en/reviews/"):
        html = client.get(path).content
        assert b"Selected five-star reviews" in html
        assert b"5 out of 5 stars" in html
        assert b"4.2 / 5" in html and b"Review count 45" in html
        assert b"Example source" in html and b"View all reviews" in html
        assert b"&lt;script&gt;" in html and b"<script>alert" not in html
        assert b"Verified reviews are not available yet" not in html


@pytest.mark.parametrize(
    "value",
    [
        "javascript:alert(1)",
        "//example.test",
        "https://google.com.example.test/",
        "https://www.google.com@evil.test/",
        "https://[bad",
    ],
)
def test_unsafe_review_url(value):
    assert not trust.visible_reviews(
        trust.ReviewSet((replace(SAMPLE, source_url=value),))
    ).entries


def test_selection_restrictions():
    for batch in (
        trust.ReviewSet((SAMPLE,), True),
        trust.ReviewSet(
            (replace(SAMPLE, rating=4),), True, "https://www.google.com/maps/example"
        ),
        trust.ReviewSet((replace(SAMPLE, attribution=""),)),
    ):
        assert not trust.visible_reviews(batch).entries


@pytest.mark.parametrize(
    "fields",
    [
        {"published": False},
        {"consent_reference": ""},
        {"source": "https://example.test/clip.mp4"},
        {"source": "media/../clip.mp4"},
        {"poster": "//example.test/cover.jpg"},
        {"captions": "javascript:alert(1)"},
        {"transcript": ""},
    ],
)
def test_video_rejected(fields):
    assert not trust.eligible_video(replace(VIDEO, **fields))


def test_video_deferred(client, settings):
    settings.EDITORIAL_VIDEOS = (VIDEO, replace(VIDEO, published=False))
    html = client.get("/en/").content
    assert b"<video " not in html and b"Example transcript" not in html


def test_preview_is_local_only(client):
    from django.http import Http404
    from django.test import RequestFactory

    from apps.core.preview import preview

    request = RequestFactory().get("/_preview/trust/")
    with pytest.raises(Http404):
        preview(request)
    with override_settings(DEBUG=True):
        page = preview(request)
        assert b"Fictional layout sample" in page.content
        assert b"View illustration" in page.content
        assert "noindex" in page["X-Robots-Tag"]
        request.META["REMOTE_ADDR"] = "192.0.2.1"
        with pytest.raises(Http404):
            preview(request)
    for settings in ("config.external_demo_urls", "config.urls"):
        with override_settings(ROOT_URLCONF=settings, DEBUG=True):
            clear_url_caches()
            assert client.get("/_preview/trust/").status_code == 404
