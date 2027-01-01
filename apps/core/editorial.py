"""Development-only reading copies. The published article collection remains separate."""

import re
from dataclasses import dataclass
from ipaddress import ip_address, ip_network
from pathlib import Path

from django.conf import settings
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from .pages import CITY_LIST, SERVICES_LIST


@dataclass(frozen=True)
class Draft:
    slug: str
    title: str
    summary: str
    category: str
    icon: int
    service: str
    city: str

    def source(self, code):
        if self not in DRAFTS or code not in {"en", "fa", "pa", "zh-hans"}:
            raise ValueError("Unknown draft or language")
        root = Path(settings.BASE_DIR) / "docs" / "editorial"
        path = root / code / f"{self.slug}.md"
        if code == "en" or not path.is_file():
            code = "en"
            path = root / f"{self.slug}.md"
        blocks = path.read_text(encoding="utf-8").strip().split("\n\n")
        # English sources include a title and an internal review note.
        return code, "\n\n".join(blocks[2:] if code == "en" else blocks)

    def reading(self, code):
        code, body = self.source(code)
        return code, render_blocks(body.split("\n\n"))


ARTICLE_ROUTES = {
    "/pricing/": ("pricing",),
    "/quote/": ("quote",),
    "/moving-checklist/": ("checklist",),
    **{f"/services/{item.slug}/": ("service", item.slug) for item in SERVICES_LIST},
    **{f"/service-areas/{item.slug}/": ("city", item.slug) for item in CITY_LIST},
}


def inline_text(text):
    """Only named local routes become links. All other text stays escaped."""
    parts = []
    pos = 0
    for match in re.finditer(r"\[([^]]+)\]\(([^)]+)\)", text):
        parts.append((text[pos : match.start()], None))
        target = re.sub(r"^/(?:en|fa|pa|zh-hans)/", "/", match[2])
        route = ARTICLE_ROUTES.get(target)
        parts.append((match[1], reverse(route[0], args=route[1:]) if route else None))
        pos = match.end()
    parts.append((text[pos:], None))
    return parts


def render_blocks(blocks):
    for block in blocks:
        if block.startswith("## "):
            yield "heading", block[3:]
        elif block.startswith("- "):
            yield "list", [line[2:] for line in block.splitlines()]
        elif block.strip():
            yield "text", inline_text(block.strip())


DRAFTS = (
    Draft(
        "vancouver-moving-checklist",
        _("Vancouver moving checklist"),
        _("Plan around key handovers, elevator times and your first night."),
        _("Planning your move"),
        1,
        "residential-moving",
        "vancouver",
    ),
    Draft(
        "vancouver-moving-costs",
        _("What affects moving costs in Vancouver?"),
        _("Compare estimates using the same inventory and access details."),
        _("Pricing"),
        2,
        "commercial-moving",
        "burnaby",
    ),
    Draft(
        "packing-fragile-items",
        _("Packing fragile belongings"),
        _("Protect everyday dishes and give each box a useful label."),
        _("Packing services"),
        3,
        "packing-services",
        "richmond",
    ),
    Draft(
        "apartment-condo-moving",
        _("Apartment and condo moves"),
        _("Check both buildings before setting a moving date."),
        _("Residential moving"),
        1,
        "residential-moving",
        "vancouver",
    ),
    Draft(
        "long-distance-preparation",
        _("Preparing for a long-distance move"),
        _("Coordinate your travel, inventory and destination handover."),
        _("Long-distance moving"),
        7,
        "long-distance-moving",
        "north-vancouver",
    ),
)

DRAFT_PAGES = {f"article_{item.slug}": item for item in DRAFTS}
BRIDGE_RANGES = tuple(
    ip_network(value) for value in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")
)


def local_preview(request):
    if (
        not settings.DEBUG
        or settings.ROOT_URLCONF != "config.demo_urls"
        or request.META.get("MOVEMATE_EXTERNAL_DEMO")
    ):
        return False
    remote = request.META.get("REMOTE_ADDR")
    if remote in {"127.0.0.1", "::1"}:
        return True
    # Compose publishes only on loopback. Docker can forward via a bridge address.
    if not getattr(settings, "COMPOSE_PREVIEWS", False):
        return False
    try:
        peer = ip_address(remote)
    except ValueError:
        return False
    return any(
        peer in network for network in BRIDGE_RANGES
    ) and request.get_host().split(":")[0] in {
        "127.0.0.1",
        "localhost",
    }
