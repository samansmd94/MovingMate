from django.conf import settings
from django.shortcuts import render
from django.views.decorators.http import require_safe

from apps.content.publication import catalog

from . import company
from .content import CHECKLIST, FAQ_GROUPS
from .editorial import DRAFT_PAGES, render_blocks
from .guides import SERVICE_GUIDES
from .landing import CITY_QUESTIONS, LANDINGS, PLANNING_EXAMPLES
from .pages import NEARBY, PAGES
from .publication import available
from .trust import public_trust


@require_safe
def public_page(request, slug=None):
    site = catalog(request)
    key = request.public_page
    data = site.get(key)
    if key.startswith("article_"):
        if data:
            article = next(a for a in site.articles if a.slug == slug)
            code = request.LANGUAGE_CODE
            paragraphs = render_blocks(article.body.split("\n\n"))
        else:
            article = DRAFT_PAGES[key]
            code, paragraphs = article.reading(request.LANGUAGE_CODE)
        return render(
            request,
            "public/article.html",
            {
                "article": article,
                "body_language": code,
                "paragraphs": paragraphs,
                "articles": [item for item in site.articles if item.slug != slug][:3],
                "picture": site.media(data.get("media")),
                "draft": not data or article.draft,
                "service": site.page(PAGES[f"service_{article.service}"])
                if site.visible(f"service_{article.service}")
                and available(code, f"service_{article.service}")
                else None,
                "city": site.page(PAGES[f"city_{article.city}"])
                if site.visible(f"city_{article.city}")
                and available(code, f"city_{article.city}")
                else None,
            },
        )
    page = site.page(PAGES[key], key)
    landing = LANDINGS.get(page.slug)
    services = site.services
    cities = site.cities
    guide = SERVICE_GUIDES.get(page.slug)
    question = CITY_QUESTIONS.get(page.slug)
    examples = PLANNING_EXAMPLES.get("cities" if page.parent == "areas" else page.slug)
    if landing and data:
        landing = [
            data["heading"],
            *data["planning"].split("\n\n", 1),
            data["before"],
            data["moving_day"],
            data["pricing"],
        ]
        examples = data["examples"].split("\n\n")
        if guide:
            guide = [
                data["guide_heading"],
                data["guide"],
                data["question"],
                data["answer"],
            ]
        else:
            question = [data["question"], data["answer"]]
    if page.parent == "services":
        services = [item for item in services if item != page][:3]
    if page.parent == "areas":
        cities = [item for item in cities if item.slug in NEARBY[page.slug]]
    return render(
        request,
        "public/page.html",
        {
            "page": page,
            "landing": landing,
            "local_question": question,
            "examples": examples,
            "guide": guide,
            "picture": site.media(data.get("media")),
            "extra_questions": [
                (r["title"], r["body"])
                for r in site.groups("faq")
                if r.get("related") == page.slug and page.slug
            ],
            "faq_groups": site.faq() if site.imported else FAQ_GROUPS,
            "checklist": [
                (r["title"], r["body"].splitlines()) for r in site.groups("checklist")
            ]
            if site.imported
            else CHECKLIST,
            "timezone": settings.TIME_ZONE,
            "estimates": site.groups("pricing") or company.ESTIMATES_CAD,
            **(public_trust(request) if key == "reviews" else {}),
            "parent": PAGES.get(page.parent),
            "related_articles": [
                item
                for item in site.articles
                if page.slug
                and not getattr(item, "draft", True)
                and page.slug in (item.city, item.service)
            ][:3],
            "services": services,
            "cities": cities,
            "description": data.get("seo_description")
            or (
                page.summary
                if page.parent == "areas" or not page.body
                else page.body[0]
            ),
            "page_title": landing[0] if landing else page.title,
        },
    )
