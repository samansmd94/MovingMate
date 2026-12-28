from django.db import DatabaseError
from django.http import HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from apps.core.localization import remember

from .forms import QuoteForm
from .models import QuoteRequest


@never_cache
@require_http_methods(["GET", "POST"])
def quote(request):
    form = QuoteForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and "language" in request.POST:
        # A switch renders the posted values directly. No draft is persisted.
        if request.POST.get("language") != request.LANGUAGE_CODE:
            return HttpResponseBadRequest()
        if "validated" not in request.POST:
            form = QuoteForm(
                initial={name: request.POST.get(name) for name in form.fields}
            )
        return remember(
            render(request, "quote.html", {"form": form}), request.LANGUAGE_CODE
        )
    if request.method == "POST" and form.is_valid():
        form.instance.submission_language = request.LANGUAGE_CODE
        try:
            lead = form.save()
        except DatabaseError:
            form.add_error(None, _("We couldn’t save your request. Please try again."))
        else:
            request.session["quote_reference"] = str(lead.reference)
            return redirect("confirmation")
    return render(request, "quote.html", {"form": form})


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
