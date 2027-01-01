"""A request reads one set of public revisions. Drafts never replace published text."""

from collections import defaultdict
from functools import cached_property
from types import SimpleNamespace

from django.conf import settings
from django.db.models import Q
from django.urls import reverse

from apps.core import company
from apps.core.editorial import DRAFTS, local_preview
from apps.core.pages import CITY_LIST, SERVICES_LIST

from .models import Entry, Media, Revision


class Catalog:
    def __init__(self, request):
        self.language = request.LANGUAGE_CODE
        self.local = local_preview(request)
        self.items = {}
        self.english = {}
        self.published = {}
        self.eligible = defaultdict(set)
        self.known = set()
        self.imported = False
        if not settings.CMS_ENABLED or request.META.get("MOVEMATE_EXTERNAL_DEMO"):
            return
        condition = Q(state="published")
        if self.local and settings.ALLOW_TRANSLATION_DRAFTS:
            condition |= Q(seed=True, state="draft")
        rows = (
            Revision.objects.filter(condition, entry__archived=False)
            .select_related("entry")
            .order_by("entry__position", "pk")
        )
        for rev in rows:
            key = rev.entry.key
            if rev.language == "en":
                self.english[key] = rev
            if rev.state == "published" and rev.reviewer_id and rev.approved_at:
                self.published[key, rev.language] = rev
            self.known.add(key)
            if rev.language == self.language:
                self.items[key] = rev
        self.known.update(entry.key for entry in Entry.objects.only("kind", "slug"))
        self.imported = "home" in self.known
        for (key, language), revision in self.published.items():
            source = self.published.get((key, "en"))
            if source and (language == "en" or revision.source_id == source.pk):
                self.eligible[key].add(language)
        for key, rev in list(self.items.items()):
            if rev.source_id and (
                key not in self.english or rev.source_id != self.english[key].pk
            ):
                del self.items[key]

    def visible(self, key):
        return key not in self.known or key in self.items

    def get(self, key):
        item = self.items.get(key)
        return item.payload if item else {}

    def page(self, base, key=None):
        key = (
            key
            or base.parent
            and ("service_" if base.parent == "services" else "city_") + base.slug
        )
        data = self.get(key)
        if not data:
            return base
        return SimpleNamespace(
            **{**vars(base), **data, "body": data["body"].split("\n\n")}
        )

    @cached_property
    def services(self):
        return [
            self.page(page)
            for page in SERVICES_LIST
            if self.visible("service_" + page.slug)
        ]

    @cached_property
    def cities(self):
        return [
            self.page(page) for page in CITY_LIST if self.visible("city_" + page.slug)
        ]

    @cached_property
    def articles(self):
        if not self.known:
            return DRAFTS if self.local else ()
        icons = {p.slug: p.icon for p in SERVICES_LIST}
        return [
            SimpleNamespace(
                **rev.payload,
                slug=rev.entry.slug,
                icon=icons[rev.payload["service"]],
                draft=rev.state != "published",
            )
            for rev in self.items.values()
            if rev.entry.kind == "article"
        ]

    def groups(self, kind):
        items = [rev.payload for rev in self.items.values() if rev.entry.kind == kind]
        return sorted(items, key=lambda row: int(row.get("order") or 0))

    def faq(self):
        groups = defaultdict(list)
        for row in self.groups("faq"):
            groups[row["category"]].append((row["title"], row["body"]))
        return list(groups.items())

    def shared(self):
        data = self.get("company")
        return {
            "cms": self.get("home"),
            "business": data,
            "footer_services": self.services,
            "footer_cities": self.cities,
            "hours": data.get("hours", company.HOURS),
            "coverage": data.get("coverage", company.COVERAGE),
            "channels": list(company.contact_links(data)),
            "articles": self.articles,
        }

    def videos(self):
        from dataclasses import replace

        from .video import approved_video

        if not settings.CMS_ENABLED:
            return []
        if len(settings.EDITORIAL_VIDEOS) != len(
            {item.identifier for item in settings.EDITORIAL_VIDEOS}
        ):
            return []
        videos = {
            v.identifier: v for v in settings.EDITORIAL_VIDEOS if approved_video(v)
        }
        result = []
        for revision in self.items.values():
            if (
                revision.entry.kind != "video"
                or revision.state != "published"
                or not revision.reviewer_id
            ):
                continue
            item = revision.payload
            video = videos.get(item["video_source"])
            if (
                video
                and video.caption_language == self.language
                and video.transcript == item["transcript"]
            ):
                result.append(
                    replace(
                        video,
                        source=reverse(
                            "video_asset", args=[video.identifier, "source"]
                        ),
                        poster=reverse(
                            "video_asset", args=[video.identifier, "poster"]
                        ),
                        captions=reverse(
                            "video_asset", args=[video.identifier, "captions"]
                        ),
                        title=item["title"],
                        description=item["summary"],
                        transcript=item["transcript"],
                        order=item.get("order")
                        if item.get("order") is not None
                        else video.order,
                    )
                )
        return sorted(result, key=lambda video: video.order)

    def media(self, key):
        if not key:
            return None
        photo = (
            Media.objects.filter(
                key=key, approved_at__isnull=False, consent_acknowledged=True
            )
            .defer("image")
            .first()
        )
        if not photo or self.language not in photo.metadata:
            return None
        return dict(
            photo.metadata[self.language], url=reverse("editorial_image", args=[key])
        )


def catalog(request):
    if not hasattr(request, "catalog"):
        request.catalog = Catalog(request)
    return request.catalog
