"""One-time import of the accepted site. Existing entries are never overwritten."""

from django.conf import settings
from django.db import transaction
from django.utils import translation
from django.utils.translation import gettext as _

from apps.core import company
from apps.core.content import CHECKLIST, FAQ_GROUPS
from apps.core.editorial import DRAFTS
from apps.core.guides import SERVICE_GUIDES
from apps.core.landing import CITY_QUESTIONS, LANDINGS, PLANNING_EXAMPLES
from apps.core.pages import PAGES

from .models import Entry, Revision


def home():
    return dict(
        title=_("Big moves."),
        headline=_("Small worries."),
        summary=_("From your first box to your new beginning."),
        eyebrow=_("Metro Vancouver & beyond"),
        cta=_("Get My Free Quote"),
        introduction=_(
            "From home and office moves to packing, storage and removal, start with the help you need. Tell us about special items or a long-distance move."
        ),
        trust=_("Why choose MoveMate?"),
        trust_heading=_("Plan around your day"),
        process=_("How your move takes shape"),
        reviews=_("What our customers say"),
        videos=_("Moving Days with MoveMate"),
        closing=_("Where’s next?"),
        seo_title=_("MoveMate | Moving in Metro Vancouver & beyond"),
        seo_description=_(
            "Plan a home, office or long-distance move with MoveMate. Serving Metro Vancouver, BC, Alberta and interprovincial routes."
        ),
    )


def records(language):
    yield "home", "home", home()
    yield (
        "company",
        "company",
        dict(
            title="MoveMate",
            slogan=_("Your partner in every move."),
            hours=str(company.HOURS),
            coverage=str(company.COVERAGE),
            **company.CONTACT,
        ),
    )
    for key, page in PAGES.items():
        kind = key.split("_")[0] if page.parent else "page"
        slug = page.slug or key
        data = dict(
            title=str(page.title),
            summary=str(page.summary),
            body="\n\n".join(map(str, page.body)),
            cta=_("Get My Free Quote"),
        )
        if page.parent:
            landing = LANDINGS[slug]
            data.update(
                heading=str(landing[0]),
                planning="\n\n".join(map(str, landing[1:3])),
                before=str(landing[3]),
                moving_day=str(landing[4]),
                pricing=str(landing[5]),
                examples="\n\n".join(
                    map(
                        str,
                        PLANNING_EXAMPLES.get("cities" if kind == "city" else slug, ()),
                    )
                ),
            )
            if kind == "service":
                heading, guide, question, answer = SERVICE_GUIDES[slug]
                data.update(guide_heading=str(heading), guide=str(guide))
            else:
                question, answer = CITY_QUESTIONS[slug]
            data.update(question=str(question), answer=str(answer))
        yield kind, slug, data
    for i, (category, questions) in enumerate(FAQ_GROUPS):
        for j, (question, answer) in enumerate(questions):
            yield (
                "faq",
                f"faq-{i}-{j}",
                dict(
                    title=str(question),
                    body=str(answer),
                    category=str(category),
                    group=str(i),
                    order=str(j),
                ),
            )
    for i, (title, tasks) in enumerate(CHECKLIST):
        yield (
            "checklist",
            f"stage-{i}",
            dict(title=str(title), body="\n".join(map(str, tasks)), order=str(i)),
        )
    for article in DRAFTS:
        code, body = article.source(language)
        if code != language:
            raise ValueError("Missing editorial translation")
        yield (
            "article",
            article.slug,
            dict(
                title=str(article.title),
                summary=str(article.summary),
                body=body,
                category=str(article.category),
                service=article.service,
                city=article.city,
            ),
        )


@transaction.atomic
def import_content():
    created = 0
    existing = set(Entry.objects.values_list("kind", "slug"))
    sources = {}
    for language, _label in settings.LANGUAGES:
        with translation.override(language):
            for position, (kind, slug, data) in enumerate(records(language)):
                if (kind, slug) in existing:
                    continue
                if language == "en":
                    entry = Entry.objects.create(
                        kind=kind, slug=slug, position=position
                    )
                    source = None
                else:
                    source = sources[kind, slug]
                    entry = source.entry
                revision = Revision.objects.create(
                    entry=entry,
                    language=language,
                    payload=data,
                    source=source,
                    seed=True,
                    state="published"
                    if language == "en" and kind != "article"
                    else "draft",
                )
                if language == "en":
                    sources[kind, slug] = revision
                    created += 1
    return created
