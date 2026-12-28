from collections import deque
from threading import Lock
from time import monotonic

from django.conf import settings
from django.http import HttpResponse
from django.utils.deprecation import MiddlewareMixin


class DemoBoundary:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if (
            request.META.get("REMOTE_ADDR") != "127.0.0.1"
            or request.META.get("HTTP_X_FORWARDED_PROTO") != "https"
            or request.get_host() != settings.ALLOWED_HOSTS[0]
        ):
            return HttpResponse(status=400)
        request.META["MOVEMATE_EXTERNAL_DEMO"] = True
        request.META["wsgi.url_scheme"] = "https"
        if request.method == "POST":
            length = request.META.get("CONTENT_LENGTH", "")
            if not length.isascii() or not length.isdecimal() or len(length) > 8:
                return HttpResponse(status=400)
            if int(length) > settings.DATA_UPLOAD_MAX_MEMORY_SIZE:
                return HttpResponse(status=413)
            if request.content_type != "application/x-www-form-urlencoded":
                return HttpResponse(status=415)
        response = self.get_response(request)
        response["X-Robots-Tag"] = "noindex, nofollow"
        return response


class QuoteLimit(MiddlewareMixin):
    # Shared across requests in the single Gunicorn worker.
    attempts = deque()
    lock = Lock()

    def process_view(self, request, view_func, view_args, view_kwargs):
        if request.method != "POST" or request.resolver_match.url_name not in {
            "quote",
            "legacy_quote",
        }:
            return None
        with self.lock:
            now = monotonic()
            while self.attempts and self.attempts[0] <= now - 3600:
                self.attempts.popleft()
            if len(self.attempts) >= 30:
                return HttpResponse("Demo limit reached. Try again later.", status=429)
            self.attempts.append(now)
        return None
