from django.conf import settings
from django.shortcuts import render
from django.views.decorators.http import require_safe

from . import company
from .content import CHECKLIST, FAQ_GROUPS
from .editorial import DRAFT_PAGES, DRAFTS, local_preview
from .guides import SERVICE_GUIDES
from .landing import CITY_QUESTIONS, LANDINGS, PLANNING_EXAMPLES
from .pages import CITY_LIST, NEARBY, PAGES, PUBLISHED_ARTICLES, SERVICES_LIST
from .trust import public_trust


@require_safe
def public_page(request, slug=None):
    if request.public_page in DRAFT_PAGES:
        article = DRAFT_PAGES[request.public_page]
        code, paragraphs = article.reading(request.LANGUAGE_CODE)
        return render(
            request,
            "public/article.html",
            {
                "article": article,
                "body_language": code,
                "paragraphs": paragraphs,
                "articles": [item for item in DRAFTS if item != article][:3],
                "service": PAGES[f"service_{article.service}"],
                "city": PAGES[f"city_{article.city}"],
            },
        )
    page = PAGES[request.public_page]
    landing = LANDINGS.get(page.slug)
    services = SERVICES_LIST
    cities = CITY_LIST
    if page.parent == "services":
        services = [item for item in services if item != page][:3]
    if page.parent == "areas":
        cities = [PAGES[f"city_{name}"] for name in NEARBY[page.slug]]
    return render(
        request,
        "public/page.html",
        {
            "page": page,
            "landing": landing,
            "local_question": CITY_QUESTIONS.get(page.slug),
            "examples": PLANNING_EXAMPLES.get(
                "cities" if page.parent == "areas" else page.slug
            ),
            "guide": SERVICE_GUIDES.get(page.slug),
            "articles": DRAFTS if local_preview(request) else PUBLISHED_ARTICLES,
            "faq_groups": FAQ_GROUPS,
            "checklist": CHECKLIST,
            "hours": company.HOURS,
            "coverage": company.COVERAGE,
            "timezone": settings.TIME_ZONE,
            "channels": list(company.contact_links())
            if request.public_page == "contact"
            else (),
            "estimates": company.ESTIMATES_CAD,
            **public_trust(),
            "parent": PAGES.get(page.parent),
            "services": services,
            "cities": cities,
            "description": page.summary
            if page.parent == "areas" or not page.body
            else page.body[0],
            "page_title": landing[0] if landing else page.title,
        },
    )
