class ResponsePolicy:
    """Same-origin scripts, assets and requests. No inline script execution."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.headers.setdefault(
            "Content-Security-Policy",
            (
                "default-src 'self'; base-uri 'none'; object-src 'none'; frame-ancestors 'none'; "
                "form-action 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                "img-src 'self' data: blob:; connect-src 'self'; media-src 'self'"
            ),
        )
        response.headers.setdefault(
            "Permissions-Policy", "camera=(), microphone=(), geolocation=()"
        )
        if request.path_info.startswith("/staff/") or request.path_info.endswith(
            "/chat/"
        ):
            response["X-Robots-Tag"] = "noindex, nofollow"
            response["Cache-Control"] = "private, no-store"
        if request.path_info in {"/ready/", "/health/"}:
            response["X-Robots-Tag"] = "noindex, nofollow"
        return response
