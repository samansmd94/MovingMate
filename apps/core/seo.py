from xml.etree import ElementTree as xml

from django.conf import settings
from django.http import HttpResponse
from django.utils import translation
from django.views.decorators.http import require_safe

from apps.content.publication import catalog

from .localization import INDEXABLE, LANGUAGES, canonical_origin, indexable, page_url


@require_safe
def robots(request):
    origin = canonical_origin(request)
    if not settings.CANONICAL_ORIGIN or not origin or settings.DEBUG:
        return HttpResponse("User-agent: *\nDisallow: /\n", content_type="text/plain")
    rules = [
        "User-agent: *",
        "Disallow: /staff/",
        "Disallow: /admin/",
        "Disallow: /_preview/",
        "Disallow: /language/",
    ]
    for code in LANGUAGES:
        rules.extend(
            f"Disallow: /{code}/{path}/" for path in ("chat", "quote", "videos")
        )
    rules.extend(f"Disallow: /{code}/analytics/" for code in LANGUAGES)
    rules.extend(("Disallow: /ready/", "Disallow: /health/"))
    rules.append(f"Sitemap: {origin}/sitemap.xml")
    return HttpResponse("\n".join(rules) + "\n", content_type="text/plain")


@require_safe
def sitemap(request):
    root = xml.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    origin = canonical_origin(request)
    if settings.CANONICAL_ORIGIN and origin and not settings.DEBUG:
        site = catalog(request)
        pages = INDEXABLE | {key for key in site.eligible if key.startswith("article_")}
        for code in LANGUAGES:
            with translation.override(code):
                for page in sorted(pages):
                    if indexable(request, site, page, code):
                        xml.SubElement(xml.SubElement(root, "url"), "loc").text = (
                            origin + page_url(page)
                        )
    return HttpResponse(
        xml.tostring(root, encoding="utf-8", xml_declaration=True),
        content_type="application/xml",
    )
