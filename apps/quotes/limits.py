from collections import deque
from threading import Lock
from time import monotonic

from django.conf import settings
from django.core.exceptions import (
    RequestDataTooBig,
    TooManyFieldsSent,
    TooManyFilesSent,
)
from django.http import HttpResponse
from django.utils.translation import gettext as _

MAX_FILES = 10
MAX_SIZE = 5_000_000
MAX_TOTAL = 50_000_000
MAX_BODY = 51_000_000


class UploadBoundary:
    """Bound multipart requests before CSRF middleware reads uploaded bodies."""

    def __init__(self, get_response):
        self.get_response = get_response
        self.lock = Lock()
        self.attempts = deque()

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
            with self.lock:
                now = monotonic()
                while self.attempts and self.attempts[0] <= now - 3600:
                    self.attempts.popleft()
                if len(self.attempts) >= settings.QUOTE_UPLOADS_PER_HOUR:
                    return HttpResponse(
                        _("Too many attempts. Please try again later."), status=429
                    )
                self.attempts.append(now)
            try:
                request.POST
            except (TooManyFilesSent, TooManyFieldsSent, RequestDataTooBig):
                return HttpResponse(
                    _("Select up to 10 photos and try again."), status=413
                )
        return self.get_response(request)
