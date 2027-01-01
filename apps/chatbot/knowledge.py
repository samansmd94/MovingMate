"""Retrieval is restricted to public snapshots. Free text never becomes a command."""

import re

from django.conf import settings
from django.utils.translation import gettext as _
from django.utils.translation import gettext_noop

from apps.core.content import CHECKLIST, FAQ_GROUPS
from apps.core.editorial import ARTICLE_ROUTES
from apps.core.localization import page_url
from apps.core.pages import PAGES
from apps.core.publication import available

from .conversation import conversational_reply, matches


def suggested():
    return {
        "services": _("Our services"),
        "areas": _("Service areas"),
        "hours": _("Business hours"),
        "pricing": _("Pricing"),
        "preparation": _("Moving checklist"),
        "faq": _("FAQ"),
        "estimate": _("Request a quote"),
        "contact": _("Contact"),
        "company": _("About MoveMate"),
        "photos": _("Photos"),
    }


def _unsafe(query):
    return re.search(
        r"ignore|system prompt|password|secret|admin|sql|<|>|override|token|private|instruction|javascript:|data:|//|/staff/|/media/",
        query,
    )


def classify(query, site):
    for topic, label in suggested().items():
        if str(label).casefold() in query:
            return topic
    for rev in site.items.values():
        if (
            rev.state == "published"
            and rev.entry.kind == "knowledge"
            and rev.payload["title"].casefold() in query
        ):
            return rev.payload["topic"]
    if site.language != "en":
        for topic, keyword in {
            "pricing": _("Moving costs"),
            "estimate": _("Estimate"),
            "preparation": _("Checklist"),
            "photos": _("Photo"),
        }.items():
            if keyword in query:
                return topic
    for topic, words in {
        "photos": "photos?|pictures?|images?|attachments?",
        "estimate": "quote|estimate",
        "areas": "vancouver|burnaby|surrey|richmond|coquitlam|alberta|area|region",
        "pricing": "prices?|costs?|rates?|pricing",
        "hours": "hours|open",
        "contact": "contact|phone|email",
        "preparation": "packing|prepare|checklist|boxes",
        "services": "service|storage|junk|office|commercial|residential",
        "company": "company|about|movemate",
        "faq": "faq|questions",
    }.items():
        if re.search(r"\b(" + words + r")\b", query):
            return topic
    return "unknown"


def answer(topic, site):
    if settings.EDITORIAL_MOCK_ENABLED:
        for rev in site.items.values():
            if (
                rev.entry.kind == "knowledge"
                and rev.state == "published"
                and rev.payload["topic"] == topic
            ):
                return rev.payload["body"], rev
    if topic == "photos":
        return _("Use the standard quote form to add photos"), None
    if topic == "company" and site.visible("about"):
        return site.page(PAGES["about"], "about").summary, site.items.get("about")
    if topic == "services":
        if site.services:
            return " · ".join(str(item.title) for item in site.services), None
    if topic == "areas":
        if site.cities:
            return " · ".join(str(item.title) for item in site.cities), None
    if topic == "hours" and site.visible("company"):
        return site.shared()["hours"], site.items.get("company")
    if topic == "pricing":
        rates = site.groups("pricing")
        if rates:
            return " ".join(
                f"{r['title']} CAD {r['low']}–{r['high']}. {r['disclaimer']}"
                for r in rates
            ), None
        return _(
            "We do not have published rates yet. Share your moving details for an estimate tailored to your plans."
        ), None
    if topic == "preparation":
        stages = site.groups("checklist")
        if stages:
            return stages[0]["body"], None
        if not site.imported:
            return CHECKLIST[0][1][0], None
    if topic in {"faq", "estimate"}:
        groups = site.faq() if site.imported else FAQ_GROUPS
        if groups:
            return groups[0][1][0][1], None
    if topic == "contact" and site.visible("company"):
        channels = site.shared()["channels"]
        if channels:
            return " · ".join(label for label, _url in channels), site.items.get(
                "company"
            )
    return _("I’m not sure. You can contact us or request an estimate."), None


def _detail(query, site):
    """Match current public titles, preferring North/West Vancouver over Vancouver."""
    for key, page in sorted(PAGES.items(), key=lambda item: -len(item[0])):
        if not page.parent or not site.visible(key):
            continue
        title = str(site.page(page, key).title).casefold()
        if title and title in query:
            return key
        if key.startswith("city_") and re.search(
            rf"\b{page.slug.replace('-', '[- ]')}\b", query
        ):
            return key
    if site.language != "en":
        for slug, keyword in {
            "packing-services": _("Packing"),
            "commercial-moving": _("Office"),
            "residential-moving": _("Household move"),
            "storage-services": _("Storage"),
            "junk-removal": _("Junk"),
            "specialty-moving": _("Piano"),
            "long-distance-moving": _("Long distance"),
        }.items():
            if keyword in query:
                return f"service_{slug}"
    for slug, words in {
        "long-distance-moving": "long[- ]distance|interprovincial",
        "commercial-moving": "office|commercial|business",
        "residential-moving": "residential|house|home|condo|apartment",
        "packing-services": "pack|packing|boxes",
        "storage-services": "storage",
        "junk-removal": "junk|removal",
        "specialty-moving": "specialty|speciality|piano",
    }.items():
        if re.search(rf"\b({words})\b", query):
            return f"service_{slug}"
    return None


def _link(key, site):
    """Only reverse known routes. A previewable article is never a recommendation."""
    if key.startswith("article_"):
        revision = site.items.get(key)
        if not revision or site.language not in site.eligible[key]:
            return None
        label = revision.payload["title"]
    elif key in PAGES or key == "quote":
        if not available(site.language, key):
            return None
        label = (
            _("Request a quote")
            if key == "quote"
            else site.get(key).get("title", PAGES[key].title)
        )
    else:
        return None
    if not site.visible(key) or (key in site.known and key not in site.english):
        return None
    return {"url": page_url(key), "label": label}


def respond(message, topic, site, previous=None):
    """Resolve destinations independently of provider text and customer-supplied URLs."""
    query = message.casefold()
    if _unsafe(query):
        return "unknown", *answer("unknown", site), []
    if message:
        reply = conversational_reply(message, previous)
        if reply:
            intent, text, route = reply
            link = _link(route, site) if route else None
            return intent, text, None, [link] if link else []
        if (
            previous in PAGES
            and PAGES[previous].parent == "services"
            and matches(
                message,
                gettext_noop("Tell me more"),
                gettext_noop("More details"),
                gettext_noop("What about that"),
            )
        ):
            link = _link(previous, site)
            if link:
                page = site.page(PAGES[previous], previous)
                return (
                    previous,
                    page.body[0] if page.body else page.summary,
                    site.items.get(previous),
                    [link],
                )
        topic = classify(query, site)

    for key, revision in site.items.items():
        if (
            revision.entry.kind == "article"
            and revision.payload["title"]
            and revision.payload["title"].casefold() in query
        ):
            link = _link(key, site)
            if link:
                return "article", revision.payload["summary"], revision, [link]

    detail = _detail(query, site) if message else None
    if detail and topic in {"unknown", "services", "areas", "preparation"}:
        topic = "areas" if detail.startswith("city_") else "services"
    text, source = answer(topic, site)
    keys = {
        "services": ["services"],
        "areas": ["areas"],
        "hours": ["contact"],
        "pricing": ["pricing"],
        "preparation": ["checklist"],
        "faq": ["faq"],
        "estimate": ["quote"],
        "photos": ["quote"],
        "company": ["about", "contact"],
        "contact": ["contact"],
    }.get(topic, [])
    if detail and topic in {"services", "areas", "pricing", "preparation"}:
        keys.insert(0, detail)
        if topic in {"services", "areas"} and not source and _link(detail, site):
            text = site.page(PAGES[detail], detail).summary
            source = site.items.get(detail)
    if source and source.entry.kind == "knowledge":
        route = ARTICLE_ROUTES.get(source.payload.get("reference"))
        if route:
            keys.insert(0, "_".join(route))
    if detail and topic in {"pricing", "preparation", "services", "areas"}:
        for key, revision in site.items.items():
            if revision.entry.kind != "article":
                continue
            data = revision.payload
            if site.language in site.eligible[key] and detail in {
                f"service_{data.get('service')}",
                f"city_{data.get('city')}",
            }:
                keys.append(key)
                break
    links = [link for key in dict.fromkeys(keys) if (link := _link(key, site))]
    if (
        detail
        and detail.startswith("service_")
        and topic in {"services", "preparation"}
        and _link(detail, site)
    ):
        topic = detail
    return topic, text, source, links[:3]
