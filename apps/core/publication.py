"""Review records bind a public page to the exact source and compiled translations."""

import hashlib
import json
from pathlib import Path

from django.conf import settings
from django.utils.translation import to_locale

SHARED = ("templates/base.html", "templates/language.html", "apps/core/localization.py")
SOURCES = {
    "home": (
        "templates/home.html",
        "templates/journey.html",
        "templates/questions.html",
        "apps/core/content.py",
    ),
    "quote": ("templates/quote.html", "apps/quotes/forms.py", "apps/quotes/views.py"),
    "confirmation": ("templates/confirmation.html", "apps/quotes/views.py"),
}


def revision(paths):
    digest = hashlib.sha256()
    for path in paths:
        digest.update(hashlib.sha256(Path(path).read_bytes()).digest())
    return digest.hexdigest()


def review_state(code, page):
    if code == "en":
        return "source"
    locale = settings.LOCALE_PATHS[0]
    catalog = locale / to_locale(code) / "LC_MESSAGES" / "django.mo"
    if not catalog.is_file():
        return "missing"
    reviews = json.loads((locale / "reviews.json").read_text(encoding="utf-8"))
    record = reviews.get(code, {}).get(page)
    if not record or not record.get("reviewer") or not record.get("approved_at"):
        return "draft"
    sources = [settings.BASE_DIR / path for path in SHARED + SOURCES[page]]
    if record.get("source") != revision(sources) or record.get("catalog") != revision(
        [catalog]
    ):
        return "stale"
    return "approved"


def published(code, page):
    return review_state(code, page) in {"source", "approved"}


def available(code, page):
    state = review_state(code, page)
    return state in {"source", "approved"} or (
        settings.ALLOW_TRANSLATION_DRAFTS and state == "draft"
    )
