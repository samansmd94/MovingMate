"""Code-managed editorial content shared by the homepage and public pages."""

from dataclasses import dataclass

from django.utils.translation import gettext_lazy as _

from .content import CITIES, SERVICES
from .guides import CITY_GUIDES


@dataclass(frozen=True)
class Page:
    title: str
    summary: str
    body: tuple = ()
    parent: str = ""
    slug: str = ""
    icon: int = 0


PAGES = {
    "services": Page(
        _("Services"),
        _(
            "A move can combine several services. Start with the items you need to move, then ask about packing, temporary storage or removal before setting a date."
        ),
        (_("Explore packing, storage and moving options for your home or business."),),
    ),
    "areas": Page(
        _("Service areas"),
        _(
            "Moving within Metro Vancouver, across British Columbia and Alberta, or between provinces? Tell us where you’re headed."
        ),
        (
            _(
                "Start with the city where you need help. For a move between provinces, include both locations and any stops along the way."
            ),
        ),
    ),
}

SERVICE_DETAILS = [
    (
        "residential-moving",
        _(
            "For a condo or house, list the rooms, large furniture and fragile items. Check elevator access and measure the tightest doorway before discussing a moving plan."
        ),
    ),
    (
        "commercial-moving",
        _(
            "For an office relocation, map each desk to its new room. Label equipment and agree on a packing and loading sequence around your working hours."
        ),
    ),
    (
        "packing-services",
        _(
            "Choose the rooms you want help with. Set aside daily essentials, flag fragile pieces and discuss how to label each box for unpacking."
        ),
    ),
    (
        "storage-services",
        _(
            "If your move dates do not line up, list what needs temporary storage and when you need it back. Ask about access, handling and delivery options."
        ),
    ),
    (
        "junk-removal",
        _(
            "Separate items to keep, donate or remove. Describe the size and quantity of unwanted furniture so we can discuss what can be collected."
        ),
    ),
    (
        "specialty-moving",
        _(
            "For delicate or oversized items, share dimensions, weight if known and access details. Discuss handling needs before planning the route through your home."
        ),
    ),
    (
        "long-distance-moving",
        _(
            "For a move across provinces, share both locations, flexible dates and an inventory. Discuss packing, the route and how to coordinate arrival at your destination."
        ),
    ),
]
CITY_DETAILS = [
    (
        "vancouver",
        _(
            "Moving between a downtown condo and a house in Vancouver? Ask about elevator booking and compare the distance from each entrance to a possible loading spot."
        ),
    ),
    (
        "burnaby",
        _(
            "For a Burnaby apartment move, check whether the loading area connects directly to the elevator. Note any turns or stairs between the lobby and your unit."
        ),
    ),
    (
        "surrey",
        _(
            "Planning a move across Surrey? Include both neighbourhoods and the number of stops. For a townhouse, flag narrow stairs and furniture that may need disassembly."
        ),
    ),
    (
        "richmond",
        _(
            "For a Richmond move, identify the entrance closest to your unit. If access is through a parking garage, check the clearance and discuss an alternative loading point."
        ),
    ),
    (
        "coquitlam",
        _(
            "Moving into a Coquitlam home with a sloped driveway? Describe the approach and any exterior steps. Measure large items before deciding where to unload."
        ),
    ),
    (
        "north-vancouver",
        _(
            "For a North Vancouver move across the inlet, share your preferred time window and any building access limits so the route and loading sequence can be planned together."
        ),
    ),
    (
        "west-vancouver",
        _(
            "For a West Vancouver move, note steep paths, gates and the distance from the road to the door. Identify bulky items that may need a different entrance."
        ),
    ),
]

for index, ((title, summary), (slug, guidance)) in enumerate(
    zip(SERVICES, SERVICE_DETAILS, strict=True), 1
):
    PAGES[f"service_{slug}"] = Page(
        title, summary, (guidance,), "services", slug, index
    )

for city, (slug, guidance) in zip(CITIES, CITY_DETAILS, strict=True):
    PAGES[f"city_{slug}"] = Page(
        city, guidance, (CITY_GUIDES[slug],), parent="areas", slug=slug
    )

SERVICES_LIST = [page for page in PAGES.values() if page.parent == "services"]
CITY_LIST = [page for page in PAGES.values() if page.parent == "areas"]
NEARBY = {
    "vancouver": ("burnaby", "richmond", "north-vancouver"),
    "burnaby": ("vancouver", "coquitlam", "surrey"),
    "surrey": ("coquitlam", "burnaby", "richmond"),
    "richmond": ("vancouver", "burnaby", "surrey"),
    "coquitlam": ("burnaby", "surrey", "vancouver"),
    "north-vancouver": ("west-vancouver", "vancouver", "burnaby"),
    "west-vancouver": ("north-vancouver", "vancouver", "burnaby"),
}

PAGES.update(
    {
        "about": Page(
            _("About MoveMate"),
            _("Your partner in every move."),
            (
                _(
                    "Individual team members have between 2 and 20 years of moving experience."
                ),
                _(
                    "We start by listening to your plans. Together we discuss access, packing and timing, with special attention to fragile items and clear communication at each step."
                ),
                _(
                    "Tell us which items need special care and what has to happen first. We can then discuss the order of work with you before you decide."
                ),
            ),
        ),
        "contact": Page(
            _("Contact"),
            _("Tell us where you’re moving and when."),
            (
                _(
                    "Use the quote form to start a conversation. You can share your addresses later."
                ),
            ),
        ),
        "pricing": Page(
            _("Pricing"),
            _("What affects the cost of your move?"),
            (
                _(
                    "Distance, the size of your move and the crew needed all affect the estimate. Tell us about stairs, elevators, packing, specialty items and any extra services."
                ),
                _(
                    "A short move with several flights of stairs can need more handling than a longer trip with direct access. Include the number of rooms, large pieces, stops and any unpacking help you need."
                ),
                _(
                    "When comparing estimates, check that each covers the same inventory, crew, access and packing work. Ask how changes to the plan would affect the total."
                ),
            ),
        ),
        "reviews": Page(
            _("Reviews"),
            _("Verified reviews are not available yet."),
            (
                _(
                    "Once the review service is connected, this page will show customer feedback from the approved source."
                ),
            ),
        ),
    }
)

PAGES.update(
    {
        "faq": Page(
            _("Frequently asked questions"),
            _(
                "Plan your move, prepare your belongings and understand what happens after a quote request."
            ),
        ),
        "checklist": Page(
            _("Moving checklist"),
            _("Check off each task as you prepare for moving day."),
        ),
    }
)

PAGES.update(
    {
        "blog": Page(
            _("Blog"),
            _("There are no published articles yet."),
            (_("For practical preparation tips, start with the moving checklist."),),
        ),
        "privacy": Page(
            _("Privacy notice"),
            _("Draft for owner and legal review."),
            (
                _(
                    "The quote form collects your name, phone, email and preferred moving date. Addresses and moving details are optional. We use these details to review your inquiry and contact you about the move."
                ),
                _(
                    "A cookie remembers your language for 365 days. Your session links the confirmation page to your request. The reference alone cannot open a confirmation."
                ),
                _(
                    "The proposed retention period is 12 months for quotes and 90 days for photos and future chat history. Local staff can access optional photos for 90 days. Automated deletion is not active. The external demo does not accept photos."
                ),
            ),
        ),
        "terms": Page(
            _("Terms of use"),
            _("Draft for owner and legal review."),
            (
                _(
                    "Use fictional information in this demo. The site provides planning information and a way to ask about moving services."
                ),
                _(
                    "A quote request is an inquiry. It does not reserve a date or establish a final price. Availability, cost and arrangements require separate confirmation."
                ),
                _(
                    "The website does not accept bookings or payments. Use the quote form for questions about your move."
                ),
            ),
        ),
    }
)

# Only published articles belong in this collection. Drafts remain outside public routes.
PUBLISHED_ARTICLES = ()
for article in PUBLISHED_ARTICLES:
    PAGES[f"article_{article.slug}"] = article
