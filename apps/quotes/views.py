from secrets import token_hex

from django.conf import settings
from django.core import signing
from django.core.exceptions import ValidationError
from django.db import DatabaseError
from django.http import HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods, require_safe

from apps.core import analytics
from apps.core.localization import remember

from .forms import QuoteForm
from .limits import limit
from .models import QuoteRequest
from .submission import Conflict, issue_key, submit, verify_key


@never_cache
@sensitive_post_parameters()
@require_http_methods(["GET", "POST"])
def quote(request):
    status = 200
    posted = request.method == "POST"
    if posted and not request.META.get("MOVEMATE_EXTERNAL_DEMO"):
        blocked = limit(request, "submit", settings.QUOTE_REQUESTS_PER_HOUR)
        if blocked:
            return blocked
    switching = posted and "language" in request.POST
    scope = request.COOKIES.get("quote_scope")
    token = request.POST.get("submission_key") if posted else None
    files = request.FILES.getlist("photos")
    if request.FILES and (
        not settings.QUOTE_PHOTOS_ENABLED or set(request.FILES) != {"photos"}
    ):
        return HttpResponseBadRequest()
    form = QuoteForm(request.POST if posted else None)
    if switching:
        if request.POST.get("language") != request.LANGUAGE_CODE:
            return HttpResponseBadRequest()
        if "validated" not in request.POST:
            form = QuoteForm(
                initial={name: request.POST.get(name) for name in form.fields}
            )
    elif posted and form.is_valid():
        try:
            key = verify_key(token, scope)
            data = {field: form.cleaned_data[field] for field in form.Meta.fields}
            lead = submit(
                data,
                files,
                request.LANGUAGE_CODE,
                key,
                analytics_source=analytics.source(request)
                if analytics.consent(request)
                else None,
            )
        except (Conflict, signing.BadSignature):
            token = None
            status = 409
            form.add_error(
                None,
                _(
                    "This form has expired or was already used. Review your details to start a new request."
                ),
            )
        except ValidationError as error:
            form.add_error(None, error)
            status = 400
        except (DatabaseError, OSError):
            form.add_error(None, _("We couldn’t save your request. Please try again."))
            status = 503
        else:
            request.session["quote_reference"] = str(lead.reference)
            return redirect("confirmation")
    if not scope or len(scope) != 64:
        scope = token_hex(32)
        token = None
    if form.is_bound and form.errors:
        for name in form.errors:
            if name in form.fields:
                attrs = form.fields[name].widget.attrs
                attrs["aria-describedby"] = (
                    f"{attrs.get('aria-describedby', '')} id_{name}_error".strip()
                )
    context = {
        "form": form,
        "submission_key": token or issue_key(scope),
        "photos_enabled": settings.QUOTE_PHOTOS_ENABLED,
        "reselect": bool(files),
    }
    response = render(request, "quote.html", context, status=status)
    response.set_cookie(
        "quote_scope",
        scope,
        httponly=True,
        secure=settings.SESSION_COOKIE_SECURE,
        samesite="Lax",
    )
    return remember(response, request.LANGUAGE_CODE) if switching else response


@never_cache
@require_safe
def confirmation(request):
    internal_id = request.session.get("quote_reference")
    if not internal_id:
        return redirect("quote")
    reference = (
        QuoteRequest.objects.filter(reference=internal_id)
        .values_list("customer_reference", flat=True)
        .first()
    )
    if not reference:
        return redirect("quote")
    return render(request, "confirmation.html", {"reference": reference})
