from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path, reverse_lazy

from apps.core.content import home
from apps.dashboard.views import StaffLoginForm, dashboard, detail
from apps.quotes.views import confirmation, quote
from config.urls import urlpatterns as foundation

urlpatterns = [
    *foundation,
    path(
        "staff/login/",
        LoginView.as_view(
            template_name="login.html",
            authentication_form=StaffLoginForm,
            next_page=reverse_lazy("dashboard"),
        ),
        name="staff_login",
    ),
    path(
        "staff/logout/",
        LogoutView.as_view(next_page=reverse_lazy("home")),
        name="staff_logout",
    ),
    path("staff/", dashboard, name="dashboard"),
    path("staff/<uuid:reference>/", detail, name="lead_detail"),
    path("", home, name="home"),
    path("quote/received/", confirmation, name="confirmation"),
    path("quote/", quote, name="quote"),
]
