from django.conf import settings
from django.http import HttpResponseBadRequest, HttpResponseRedirect
from django.middleware.locale import LocaleMiddleware
from django.shortcuts import render
from django.urls import reverse
from django.utils import translation
from django.utils.cache import patch_vary_headers
from django.utils.translation import gettext, gettext_noop
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST, require_safe

from .publication import available, published

PAGES = ("home", "quote", "confirmation")
LANGUAGES = {
    "en": gettext_noop("English"),
    "fa": gettext_noop("Persian"),
    "pa": gettext_noop("Punjabi"),
    "zh-hans": gettext_noop("Simplified Chinese"),
}


def preference(request):
    value = request.COOKIES.get(settings.LANGUAGE_COOKIE_NAME)
    return value if value in LANGUAGES else None


def remember(response, code):
    response.set_cookie(
        settings.LANGUAGE_COOKIE_NAME,
        code,
        max_age=settings.LANGUAGE_COOKIE_AGE,
        secure=settings.LANGUAGE_COOKIE_SECURE,
        httponly=True,
        samesite="Lax",
    )
    return response


class PublicLocaleMiddleware(LocaleMiddleware):
    def process_request(self, request):
        prefix = request.path_info.split("/", 2)[1]
        if prefix in LANGUAGES:
            code = prefix
        elif request.path_info in ("/", "/quote/", "/quote/received/"):
            code = preference(request) or "en"
        else:
            code = "en"
        translation.activate(code)
        request.LANGUAGE_CODE = code

    def process_view(self, request, view, args, kwargs):
        page = request.resolver_match.url_name
        if page == "legacy_quote" and request.method == "POST":
            page = "quote"
        if page not in PAGES:
            return None
        code = request.LANGUAGE_CODE
        if not available(code, page):
            with translation.override("en"):
                response = render(
                    request, "translation_unavailable.html", {"page": page}
                )
            response["Content-Language"] = "en"
            response["X-Robots-Tag"] = "noindex, nofollow"
            return response
        request.public_page = page
        request.choose_language = page == "home" and not preference(request)
        return None

    def process_response(self, request, response):
        if getattr(request, "public_page", None):
            if request.public_page != "home" or not published(
                request.LANGUAGE_CODE, "home"
            ):
                response["X-Robots-Tag"] = "noindex, nofollow"
            patch_vary_headers(response, ["Cookie"])
        response.headers.setdefault("Content-Language", request.LANGUAGE_CODE)
        return response


@never_cache
def legacy(request, page):
    if request.method == "POST" and page == "quote":
        # Handle a legacy submission once, with the original body and CSRF checks.
        from apps.quotes.views import quote

        return quote(request)
    return legacy_redirect(request, page)


@require_safe
def legacy_redirect(request, page):
    url = reverse(page)
    query = request.GET.copy()
    for key in list(query):
        if key not in {"utm_source", "utm_campaign", "utm_medium", "ref"}:
            del query[key]
    query = query.urlencode()
    return HttpResponseRedirect(f"{url}?{query}" if query else url)


@require_POST
@never_cache
def select_language(request):
    code = request.POST.get("language")
    if request.POST.get("dismiss") == "1":
        # Dismissal keeps the page language, regardless of the highlighted radio.
        code = request.POST.get("current", "en")
    page = request.POST.get("page")
    if code not in LANGUAGES or page not in PAGES or not available(code, page):
        return HttpResponseBadRequest()
    with translation.override(code):
        response = HttpResponseRedirect(reverse(page))
    return remember(response, code)


def public_context(request):
    page = getattr(request, "public_page", None)
    if not page:
        return {}
    options = []
    alternates = []
    for code, name in LANGUAGES.items():
        with translation.override(code):
            option = {"code": code, "label": gettext(name), "url": reverse(page)}
            if available(code, page):
                options.append(option)
            if page == "home" and published(code, page):
                alternates.append(option)
    return {
        "languages": options,
        "alternates": alternates,
        "canonical": request.build_absolute_uri(reverse(page))
        if page == "home" and published(request.LANGUAGE_CODE, page)
        else "",
    }
