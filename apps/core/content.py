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

    return render(
        request,
        "home.html",
        {
            "services": [
                {"title": title, "summary": summary} for title, summary in SERVICES
            ],
            "cities": CITIES,
        },
    )
