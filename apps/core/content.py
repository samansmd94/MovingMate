SERVICES = [
    ("Residential moving", "Plan a move from a studio, condo or family home."),
    (
        "Commercial & office",
        "Coordinate desks, equipment and supplies around business hours.",
    ),
    ("Packing services", "Get help wrapping fragile pieces and organizing boxes."),
    ("Storage services", "Plan a temporary stop between move-out and move-in."),
    ("Junk removal", "Clear unwanted furniture and clutter before moving day."),
    ("Specialty moving", "Discuss extra protection for delicate or oversized items."),
    ("Long-distance moving", "Plan the route and timing for a move across provinces."),
]
CITIES = [
    "Vancouver",
    "Burnaby",
    "Surrey",
    "Richmond",
    "Coquitlam",
    "North Vancouver",
    "West Vancouver",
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
