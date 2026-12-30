from config.public_urls import public_patterns
from config.urls import urlpatterns as foundation

urlpatterns = [
    *foundation,
    *public_patterns,
]

handler400 = "apps.core.errors.bad_request"
handler403 = "apps.core.errors.forbidden"
handler404 = "apps.core.errors.not_found"
handler500 = "apps.core.errors.server_error"
