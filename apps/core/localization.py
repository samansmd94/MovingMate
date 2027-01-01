import re

from django.conf import settings
from django.http import Http404, HttpResponseBadRequest, HttpResponseRedirect
from django.middleware.locale import LocaleMiddleware
from django.shortcuts import render
from django.urls import reverse
from django.utils import translation
from django.utils.cache import patch_vary_headers
from django.utils.translation import gettext, gettext_noop
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST, require_safe

from apps.content.publication import catalog
from config.origins import valid_origin

from . import analytics
from .editorial import DRAFT_PAGES, local_preview
from .pages import PAGES as EDITORIAL_PAGES
from .publication import available, published

PAGES = ("home", "quote", "confirmation", *EDITORIAL_PAGES)
INDEXABLE = {"home", *EDITORIAL_PAGES} - {"privacy", "terms", "blog", "reviews"}


def canonical_origin(request):
    origin = settings.CANONICAL_ORIGIN
    if not origin:
        if settings.ROOT_URLCONF == "config.demo_urls":
            return request.build_absolute_uri("/").rstrip("/")
        return ""
    return origin if valid_origin(origin, settings.ALLOWED_HOSTS) else ""


def indexable(request, site, page, code):
    if request.META.get("MOVEMATE_EXTERNAL_DEMO") or not canonical_origin(request):
        return False
    if settings.DEBUG and settings.CANONICAL_ORIGIN:
        return False
    if page == "home" and local_preview(request):
        return False
    if page.startswith("article_"):
        if code not in site.eligible[page] or not published(code, "article"):
            return False
        article = site.published[page, code].payload
        return all(
            indexable(request, site, f"{kind}_{article[kind]}", code)
            for kind in ("city", "service")
        )
    return (
        page in INDEXABLE
        and published(code, page)
        and (page not in site.known or code in site.eligible[page])
    )


def page_url(page):
    if page.startswith("article_"):
        return reverse("article", args=[page[8:]])
    if page in EDITORIAL_PAGES and EDITORIAL_PAGES[page].slug:
        return reverse(page.split("_", 1)[0], args=[EDITORIAL_PAGES[page].slug])
    return reverse(page)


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
        if page is None:
            return None
        if page in {"city", "service", "article"}:
            page = f"{page}_{kwargs['slug']}"
            site = catalog(request)
            if page in site.known and page not in site.english:
                raise Http404
            if page.startswith("article_") and page in site.english:
                request.public_page = page
                request.choose_language = False
                if page in site.items:
                    return None
            elif page in DRAFT_PAGES and local_preview(request):
                request.public_page = page
                request.choose_language = False
                return None
            elif page not in EDITORIAL_PAGES:
                raise Http404
        if page == "legacy_quote" and request.method == "POST":
            page = "quote"
        if page not in PAGES and not page.startswith("article_"):
            return None
        site = catalog(request)
        if page in site.known and page not in site.english:
            raise Http404
        code = request.LANGUAGE_CODE
        if not site.visible(page) or not available(code, page):
            with translation.override("en"):
                response = render(
                    request,
                    "translation_unavailable.html",
                    {"english_url": page_url(page)},
                )
            response["Content-Language"] = "en"
            response["X-Robots-Tag"] = "noindex, nofollow"
            return response
        request.public_page = page
        request.choose_language = page == "home" and not preference(request)
        return None

    def process_response(self, request, response):
        if getattr(request, "public_page", None):
            if not indexable(
                request, catalog(request), request.public_page, request.LANGUAGE_CODE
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
        if (
            key not in {"utm_source", "utm_campaign", "utm_medium", "ref"}
            or len(query.getlist(key)) != 1
            or not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", query[key])
        ):
            del query[key]
    if analytics.enabled(request):
        for key in ("utm_campaign", "utm_medium", "ref"):
            query.pop(key, None)
        if not analytics.consent(request) or not analytics.campaign_label(
            query.get("utm_source", "")
        ):
            query.pop("utm_source", None)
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
    draft = page in DRAFT_PAGES and local_preview(request)
    if settings.CMS_ENABLED and page and page.startswith("article_"):
        draft = page in catalog(request).english
    if code not in LANGUAGES or not (draft or page in PAGES and available(code, page)):
        return HttpResponseBadRequest()
    with translation.override(code):
        response = HttpResponseRedirect(page_url(page))
    return remember(response, code)


def public_context(request):
    page = getattr(request, "public_page", None)
    if not page:
        return {"asset_version": settings.ASSET_VERSION}
    options = []
    alternates = []
    preview = local_preview(request)
    site = catalog(request)
    eligible = indexable(request, site, page, request.LANGUAGE_CODE)
    origin = canonical_origin(request)
    for code, name in LANGUAGES.items():
        with translation.override(code):
            option = {"code": code, "label": gettext(name), "url": page_url(page)}
            if page.startswith("article_") or available(code, page):
                options.append(option)
            if eligible and indexable(request, site, page, code):
                alternates.append({**option, "absolute": origin + option["url"]})
    return {
        "local_preview": preview,
        "analytics_available": analytics.enabled(request),
        "analytics_consent": analytics.consent(request),
        "asset_version": settings.ASSET_VERSION,
        "assistant_enabled": settings.CMS_ENABLED
        and not request.META.get("MOVEMATE_EXTERNAL_DEMO")
        and page not in {"quote", "confirmation"},
        **site.shared(),
        "languages": options,
        "alternates": alternates,
        "canonical": origin + page_url(page) if eligible else "",
        "canonical_origin": origin,
    }
