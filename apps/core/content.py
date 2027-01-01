from django.utils.translation import gettext_lazy as _

SERVICES = [
    (_("Residential moving"), _("Plan a move from a studio, condo or family home.")),
    (
        _("Commercial & office"),
        _("Coordinate desks, equipment and supplies around business hours."),
    ),
    (
        _("Packing services"),
        _("Get help wrapping fragile pieces and organizing boxes."),
    ),
    (_("Storage services"), _("Plan a temporary stop between move-out and move-in.")),
    (_("Junk removal"), _("Clear unwanted furniture and clutter before moving day.")),
    (
        _("Specialty moving"),
        _("Discuss extra protection for delicate or oversized items."),
    ),
    (
        _("Long-distance moving"),
        _("Plan the route and timing for a move across provinces."),
    ),
]
CITIES = [
    _("Vancouver"),
    _("Burnaby"),
    _("Surrey"),
    _("Richmond"),
    _("Coquitlam"),
    _("North Vancouver"),
    _("West Vancouver"),
]


def home(request):
    from django.shortcuts import render

    from apps.content.publication import catalog

    from .pages import PAGES
    from .trust import public_trust

    site = catalog(request)
    return render(
        request,
        "home.html",
        {
            **public_trust(request),
            "videos": site.videos(),
            "articles": site.articles[:3],
            "about": site.page(PAGES["about"], "about")
            if site.visible("about")
            else None,
            "pricing": site.page(PAGES["pricing"], "pricing")
            if site.visible("pricing")
            else None,
            "services": site.services,
            "cities": site.cities,
            "questions": next(iter(site.faq()), ("", ()))[1]
            if site.imported
            else FAQ_GROUPS[0][1],
        },
    )


FAQ_GROUPS = (
    (
        _("Planning your move"),
        (
            (
                _("Can I request a quote without both addresses?"),
                _(
                    "Yes. Start with your name, phone, email and preferred date. You can share addresses later."
                ),
            ),
            (
                _("What if my moving date changes?"),
                _(
                    "Send the new date and any revised building access windows. Ask for availability and the estimate to be confirmed again."
                ),
            ),
            (
                _("Can you help me pack?"),
                _(
                    "Yes. Tell us which rooms, fragile pieces or bulky items need extra care."
                ),
            ),
            (
                _("Does a request reserve my date?"),
                _(
                    "A quote request starts the conversation. Availability and arrangements need separate confirmation."
                ),
            ),
        ),
    ),
    (
        _("Packing and moving day"),
        (
            (
                _("What should I keep with me?"),
                _(
                    "Carry keys, medication, important documents and a change of clothes separately from the boxes."
                ),
            ),
            (
                _("How can I prepare an office move?"),
                _(
                    "Label equipment by room, back up important files and agree on a sequence that works around business hours."
                ),
            ),
        ),
    ),
    (
        _("Distance and special items"),
        (
            (
                _("Can I move to another province?"),
                _(
                    "We welcome inquiries across BC, Alberta and between provinces. Include both locations and your preferred dates."
                ),
            ),
            (
                _("What if an item is unusually large?"),
                _(
                    "Measure it and tell us about narrow doors, stairs and turns so we can discuss handling before the move."
                ),
            ),
        ),
    ),
)

CHECKLIST = (
    (
        _("Several weeks before"),
        (
            _("Sort items to keep, donate or remove."),
            _("List large furniture and measure entrances."),
            _("Check building access and ask about elevator reservations."),
        ),
    ),
    (
        _("One to two weeks before"),
        (
            _("Label boxes by room and mark fragile contents."),
            _("Arrange utility changes and update your mailing address."),
            _("Confirm the date, access details and moving plan."),
        ),
    ),
    (
        _("The day before"),
        (
            _("Pack a separate bag with medication, chargers and essentials."),
            _("Keep keys and important documents with you."),
        ),
    ),
    (
        _("Moving day"),
        (
            _("Clear walking paths and point out fragile items."),
            _("Check closets, drawers and storage areas before leaving."),
        ),
    ),
    (
        _("After arrival"),
        (
            _("Check your belongings against the inventory."),
            _("Unpack essentials and check that utilities work."),
        ),
    ),
)
