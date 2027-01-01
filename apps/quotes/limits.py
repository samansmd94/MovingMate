from django.conf import settings
from django.core.cache import cache
from django.core.exceptions import (
    RequestDataTooBig,
    TooManyFieldsSent,
    TooManyFilesSent,
)
from django.http import HttpResponse
from django.utils.crypto import salted_hmac
from django.utils.translation import gettext as _
from redis.exceptions import RedisError

MAX_FILES = 10
MAX_SIZE = 5_000_000
MAX_TOTAL = 50_000_000
MAX_BODY = 51_000_000


def limit(request, purpose, maximum):
    peer = request.META.get("REMOTE_ADDR", "")
    namespace = getattr(settings, "QUOTE_LIMIT_NAMESPACE", "")
    key = (
        "quote:"
        + salted_hmac("quote.rate", f"{namespace}:{purpose}:{peer}").hexdigest()
    )
    try:
        count = 1 if cache.add(key, 1, timeout=3600) else cache.incr(key)
    except (RedisError, ValueError, OSError):
        return HttpResponse(
            _("We couldn’t save your request. Please try again."), status=503
        )
    if count > maximum:
        return HttpResponse(_("Too many attempts. Please try again later."), status=429)
    return None


class UploadBoundary:
    """Bound multipart requests before CSRF middleware reads uploaded bodies."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method == "POST" and request.content_type == "multipart/form-data":
            if not settings.QUOTE_PHOTOS_ENABLED:
                return HttpResponse(status=415)
            length = request.META.get("CONTENT_LENGTH", "")
            if not length.isascii() or not length.isdecimal() or len(length) > 10:
                return HttpResponse(status=400)
            if int(length) > MAX_BODY:
                return HttpResponse(
                    _("The request is too large. Select fewer photos."), status=413
                )
            if request.path_info.endswith("/quote/"):
                blocked = limit(request, "upload", settings.QUOTE_UPLOADS_PER_HOUR)
                if blocked:
                    return blocked
            try:
                request.POST
            except (TooManyFilesSent, TooManyFieldsSent, RequestDataTooBig):
                return HttpResponse(
                    _("Select up to 10 photos and try again."), status=413
                )
        return self.get_response(request)
