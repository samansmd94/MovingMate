from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.urls import path

from apps.accounts.views import challenge, sign_in, sign_out
from apps.chatbot import views as chatbot
from apps.content.urls import urlpatterns as content_patterns
from apps.core.preview import preview
from apps.dashboard.views import (
    attachment,
    audit,
    dashboard,
    detail,
    export,
    note,
    notification,
)
from config.public_urls import public_patterns
from config.urls import urlpatterns as foundation

urlpatterns = [
    *foundation,
    *i18n_patterns(path("chat/", chatbot.chat, name="chat")),
    path("staff/conversations/", chatbot.conversations, name="conversations"),
    *content_patterns,
    path("staff/login/", sign_in, name="staff_login"),
    path("staff/verify/", challenge, name="staff_mfa"),
    path("staff/logout/", sign_out, name="staff_logout"),
    path("staff/export/", export, name="quote_export"),
    path("staff/audit/", audit, name="staff_audit"),
    path("staff/<uuid:reference>/notes/", note, name="lead_note"),
    path(
        "staff/<uuid:reference>/notifications/<int:intent_id>/",
        notification,
        name="lead_notification",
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
