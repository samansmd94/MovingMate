from django.conf.urls.i18n import i18n_patterns
from django.urls import path

from apps.core.content import home
from apps.core.localization import legacy, select_language
from apps.core.public import public_page
from apps.quotes.views import confirmation, quote

public_patterns = [
    path("", legacy, {"page": "home"}),
    path("quote/", legacy, {"page": "quote"}, name="legacy_quote"),
    path("quote/received/", legacy, {"page": "confirmation"}),
    path("language/", select_language, name="language"),
    *i18n_patterns(
        path("", home, name="home"),
        path("blog/", public_page, name="blog"),
        path("blog/<slug:slug>/", public_page, name="article"),
        path("privacy/", public_page, name="privacy"),
        path("terms/", public_page, name="terms"),
        path("faq/", public_page, name="faq"),
        path("moving-checklist/", public_page, name="checklist"),
        path("about/", public_page, name="about"),
        path("contact/", public_page, name="contact"),
        path("pricing/", public_page, name="pricing"),
        path("reviews/", public_page, name="reviews"),
        path("services/", public_page, name="services"),
        path("services/<slug:slug>/", public_page, name="service"),
        path("service-areas/", public_page, name="areas"),
        path("service-areas/<slug:slug>/", public_page, name="city"),
        path("quote/", quote, name="quote"),
        path("quote/received/", confirmation, name="confirmation"),
    ),
]
