from django.shortcuts import render
from django.utils import translation
from django.utils.translation import gettext_lazy as _

from .publication import available

MESSAGES = {
    400: _("We could not process this request."),
    403: _("You do not have access to this page."),
    404: _("We could not find this page."),
    500: _("Something went wrong. Please try again later."),
}


def error_page(request, status):
    code = getattr(request, "LANGUAGE_CODE", "en")
    if not available(code, "errors"):
        code = "en"
    with translation.override(code):
        response = render(
            request,
            "public/error.html",
            {"message": MESSAGES[status], "status": status},
            status=status,
        )
        response["Content-Language"] = code
        response["X-Robots-Tag"] = "noindex, nofollow"
        return response


def bad_request(request, exception):
    return error_page(request, 400)


def forbidden(request, exception=None, reason=""):
    return error_page(request, 403)


def not_found(request, exception):
    return error_page(request, 404)


def server_error(request):
    return error_page(request, 500)
