"""Presentation data only. No provider requests, caching or public fixtures."""

import re
from dataclasses import dataclass
from datetime import date
from urllib.parse import urlsplit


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


@dataclass(frozen=True)
class ReviewSet:
    entries: tuple[Review, ...] = ()
    selected_five_star: bool = False
    profile_url: str = ""
    overall_rating: float | None = None
    count: int | None = None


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


APPROVED_REVIEWS = ReviewSet()
VIDEOS = ()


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
    if batch.overall_rating is not None and not 1 <= batch.overall_rating <= 5:
        return ReviewSet()
    if batch.count is not None and batch.count < len(batch.entries):
        return ReviewSet()
    for review in batch.entries:
        if not (
            review.identifier
            and review.provider
            and review.reviewer
            and review.text
            and review.attribution
            and review.rating in range(1, 6)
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
        and video.identifier
        and video.title
        and video.description
        and video.transcript
        and video.caption_language in {"en", "fa", "pa", "zh-hans"}
        and re.fullmatch(r"media/[\w-]+\.(mp4|webm)", video.source)
        and re.fullmatch(r"media/[\w-]+\.(webp|jpg|png)", video.poster)
        and re.fullmatch(r"media/[\w-]+\.vtt", video.captions)
    )


def public_trust():
    return {
        "reviews": visible_reviews(APPROVED_REVIEWS),
        "videos": sorted(filter(eligible_video, VIDEOS), key=lambda video: video.order),
    }
