"""Approved trust data. No provider calls or caching by default."""

import re
from dataclasses import dataclass
from datetime import date
from urllib.parse import urlsplit

from django.conf import settings


@dataclass(frozen=True)
class Review:
    provider: str
    identifier: str
    reviewer: str
    rating: int
    text: str
    date: date
    attribution: str
    source_url: str = ""
    profile_url: str = ""
    approved: bool = False


@dataclass(frozen=True)
class ReviewSet:
    entries: tuple[Review, ...] = ()
    selected_five_star: bool = False
    profile_url: str = ""
    overall_rating: float | None = None
    count: int | None = None
    mock: bool = False


@dataclass(frozen=True)
class Video:
    identifier: str
    title: str
    description: str
    source: str
    poster: str
    captions: str
    transcript: str
    order: int
    published: bool = False
    consent_reference: str = ""
    duration: str = ""
    caption_language: str = "en"
    consent_acknowledged: bool = False
    approved_assets: tuple[str, str, str] = ()


def safe_review_url(url):
    if not url:
        return True
    try:
        parts = urlsplit(url)
    except ValueError:
        return False
    return (
        parts.scheme == "https"
        and parts.netloc in {"www.google.com", "maps.google.com", "maps.app.goo.gl"}
        and parts.path.startswith("/")
        and not re.search(r"[\\\s]", url)
    )


def visible_reviews(batch):
    if not safe_review_url(batch.profile_url):
        return ReviewSet()
    if batch.selected_five_star and not batch.profile_url:
        return ReviewSet()
    if batch.overall_rating is not None and (
        type(batch.overall_rating) not in (float, int)
        or not 1 <= batch.overall_rating <= 5
    ):
        return ReviewSet()
    if batch.count is not None and (
        type(batch.count) is not int or batch.count < len(batch.entries)
    ):
        return ReviewSet()
    if len({review.identifier for review in batch.entries}) != len(batch.entries):
        return ReviewSet()
    for review in batch.entries:
        if not (
            review.identifier
            and review.provider
            and review.reviewer
            and review.text
            and review.attribution
            and type(review.rating) is int
            and review.rating in range(1, 6)
            and isinstance(review.date, date)
            and safe_review_url(review.source_url)
            and safe_review_url(review.profile_url)
        ):
            return ReviewSet()
        if batch.selected_five_star and review.rating != 5:
            return ReviewSet()
    return batch


def eligible_video(video):
    return (
        video.published
        and video.consent_reference.strip()
        and re.fullmatch(r"[a-zA-Z0-9_-]{1,80}", video.identifier)
        and video.title
        and video.description
        and video.transcript
        and video.caption_language in {"en", "fa", "pa", "zh-hans"}
        and re.fullmatch(r"media/[\w-]+\.(mp4|webm)", video.source)
        and re.fullmatch(r"media/[\w-]+\.(webp|jpg|png)", video.poster)
        and re.fullmatch(r"media/[\w-]+\.vtt", video.captions)
    )


def reviews_for(request):
    """An adapter returns fresh, attributed records. Never persist provider content."""
    if request.META.get("MOVEMATE_EXTERNAL_DEMO"):
        return ReviewSet()
    if settings.REVIEW_MODE == "mock":
        from .editorial import local_preview

        return ReviewSet(mock=local_preview(request))
    if settings.REVIEW_MODE != "live" or not settings.PAID_INTEGRATIONS_ENABLED:
        return ReviewSet()
    if (
        not re.fullmatch(r"[A-Za-z0-9_-]{1,255}", settings.REVIEW_PLACE_ID)
        or not settings.REVIEW_PROVIDER
        or not settings.REVIEW_APPROVED_IDS
    ):
        return ReviewSet()
    try:
        batch = settings.REVIEW_PROVIDER(settings.REVIEW_PLACE_ID)
        if not isinstance(batch, ReviewSet) or batch.mock or not batch.profile_url:
            return ReviewSet()
        entries = tuple(
            item
            for item in batch.entries
            if item.approved
            and item.identifier in settings.REVIEW_APPROVED_IDS
            and item.provider == "google"
            and item.rating == 5
            and item.profile_url
            and item.source_url
        )
        if not entries:
            return ReviewSet()
        return visible_reviews(
            ReviewSet(
                entries, True, batch.profile_url, batch.overall_rating, batch.count
            )
        )
    except (OSError, ValueError, TypeError, AttributeError, KeyError):
        return ReviewSet()


def public_trust(request):
    return {"reviews": reviews_for(request)}
