"""Opt-in first-party counters. There is no third-party script or transport."""

import re

from django.conf import settings
from django.db import DatabaseError, transaction
from django.db.models import F
from django.http import Http404, HttpResponse, HttpResponseBadRequest
from django.shortcuts import redirect
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from apps.quotes.limits import limit

from .models import DailyEvent

EVENTS = frozenset(
    {
        "estimate_click",
        "quote_start",
        "phone_click",
        "contact_click",
        "chat_open",
        "chat_estimate_start",
        "service_view",
        "video_play",
    }
)
COOKIE = "movemate_analytics"


def enabled(request):
    return (
        settings.ANALYTICS_MODE == "local"
        and settings.ROOT_URLCONF == "config.demo_urls"
        and not request.META.get("MOVEMATE_EXTERNAL_DEMO")
    )


def consent(request):
    return enabled(request) and request.COOKIES.get(COOKIE) == "yes"


def source(request):
    if not consent(request):
        return ""
    return campaign_label(request.COOKIES.get("movemate_campaign", ""))


def campaign_label(value):
    if value in settings.CAMPAIGN_SOURCES and re.fullmatch(r"[a-z0-9_-]{1,32}", value):
        return value
    return ""


def count(event, campaign):
    # An optional analytics error must never roll back a quote.
    try:
        with transaction.atomic():
            row, _ = DailyEvent.objects.get_or_create(
                day=timezone.localdate(), event=event, source=campaign
            )
            DailyEvent.objects.filter(pk=row.pk).update(count=F("count") + 1)
    except DatabaseError:
        return False
    return True


@never_cache
@require_POST
def preference(request):
    if not enabled(request):
        raise Http404
    choice = request.POST.get("choice")
    if choice not in {"yes", "no"} or len(request.POST.getlist("choice")) != 1:
        return HttpResponseBadRequest()
    response = redirect("privacy")
    response.set_cookie(
        COOKIE,
        choice,
        max_age=180 * 86400,
        secure=settings.SESSION_COOKIE_SECURE,
        httponly=True,
        samesite="Lax",
    )
    if choice == "no":
        response.delete_cookie("movemate_campaign", samesite="Lax")
    return response


@never_cache
@require_POST
def event(request):
    if not consent(request):
        raise Http404
    name = request.POST.get("event")
    if (
        name not in EVENTS
        or set(request.POST) != {"event"}
        or request.GET
        or request.FILES
        or len(request.POST.getlist("event")) != 1
    ):
        return HttpResponseBadRequest()
    blocked = limit(request, "analytics", 240)
    if blocked:
        return blocked
    return HttpResponse(status=204 if count(name, source(request)) else 503)


class Attribution:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if (
            not consent(request)
            or request.method != "GET"
            or not getattr(request, "public_page", None)
            or response.status_code != 200
        ):
            return response
        campaign = request.GET.get("utm_source", "")
        if len(request.GET.getlist("utm_source")) != 1:
            return response
        if campaign_label(campaign):
            response.set_cookie(
                "movemate_campaign",
                campaign,
                max_age=30 * 86400,
                httponly=True,
                secure=settings.SESSION_COOKIE_SECURE,
                samesite="Lax",
            )
        return response
