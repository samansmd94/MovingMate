from django.conf.urls.i18n import i18n_patterns
from django.urls import path

from apps.core.content import home
from apps.core.localization import legacy, select_language
from apps.quotes.views import confirmation, quote

public_patterns = [
    path("", legacy, {"page": "home"}),
    path("quote/", legacy, {"page": "quote"}, name="legacy_quote"),
    path("quote/received/", legacy, {"page": "confirmation"}),
    path("language/", select_language, name="language"),
    *i18n_patterns(
        path("", home, name="home"),
        path("quote/", quote, name="quote"),
        path("quote/received/", confirmation, name="confirmation"),
    ),
]
