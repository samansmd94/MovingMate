from django.urls import path

from apps.core.content import home
from apps.quotes.views import confirmation, quote
from config.urls import urlpatterns as foundation

urlpatterns = [
    *foundation,
    path("", home, name="home"),
    path("quote/", quote, name="quote"),
    path("quote/received/", confirmation, name="confirmation"),
]
