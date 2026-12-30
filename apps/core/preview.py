"""Local-only component previews. This module is excluded from external routes."""

from datetime import date

from django.conf import settings
from django.http import Http404
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from .trust import Review, ReviewSet, Video


@never_cache
@require_safe
def preview(request):
    if not settings.DEBUG or request.META.get("REMOTE_ADDR") not in {
        "127.0.0.1",
        "::1",
    }:
        raise Http404
    sample = Review(
        "fixture",
        "example",
        "Sample reviewer",
        5,
        "Fictional layout sample. The boxes are grouped by room.",
        date(2026, 1, 1),
        "Local fixture",
    )
    video = Video(
        "placeholder",
        "Illustration only",
        "No customer footage or audio.",
        "",
        "move.svg",
        "",
        "An illustration of a moving truck and boxes.",
        1,
    )
    response = render(
        request,
        "public/preview.html",
        {
            "preview": True,
            "reviews": ReviewSet(entries=(sample,), selected_five_star=True),
            "videos": (video,),
        },
    )
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response
