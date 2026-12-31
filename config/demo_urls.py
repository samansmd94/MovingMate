from django.conf import settings
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path, reverse_lazy

from apps.core.preview import preview
from apps.dashboard.views import StaffLoginForm, attachment, dashboard, detail
from config.public_urls import public_patterns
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
    path(
        "staff/<uuid:reference>/photos/<uuid:photo_id>/", attachment, name="lead_photo"
    ),
    *public_patterns,
]

if settings.DEBUG:
    urlpatterns.append(path("_preview/trust/", preview, name="trust_preview"))

handler400 = "apps.core.errors.bad_request"
handler403 = "apps.core.errors.forbidden"
handler404 = "apps.core.errors.not_found"
handler500 = "apps.core.errors.server_error"
