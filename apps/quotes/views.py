from django.db import DatabaseError
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from .forms import QuoteForm
from .models import QuoteRequest


@never_cache
@require_http_methods(["GET", "POST"])
def quote(request):
    form = QuoteForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        try:
            lead = form.save()
        except DatabaseError:
            form.add_error(None, "We couldn’t save your request. Please try again.")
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
