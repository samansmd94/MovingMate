import os
import stat

from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import PermissionDenied
from django.db.models import Case, Count, Q, When
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from apps.quotes.forms import StatusForm
from apps.quotes.models import QuoteAttachment, QuoteRequest
from apps.quotes.storage import open_photo


class StaffLoginForm(AuthenticationForm):
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_staff:
            raise self.get_invalid_login_error()


def check_staff(request):
    if not request.user.is_active or not request.user.is_staff:
        raise PermissionDenied


@never_cache
@login_required(login_url="staff_login")
@require_safe
def dashboard(request):
    check_staff(request)
    leads = QuoteRequest.objects.all()
    counts = leads.aggregate(
        total=Count("pk"),
        new=Count("pk", filter=Q(status=QuoteRequest.Status.NEW)),
        contacted=Count("pk", filter=Q(status=QuoteRequest.Status.CONTACTED)),
    )
    status = request.GET.get("status")
    if status in QuoteRequest.Status.values:
        leads = leads.filter(status=status)
    priority = Case(When(status=QuoteRequest.Status.NEW, then=0), default=1)
    leads = leads.annotate(photo_count=Count("attachments")).order_by(
        priority, "-created_at", "-pk"
    )
    return render(
        request,
        "staff.html",
        {
            "counts": counts,
            "leads": leads[:50],
        },
    )


@never_cache
@login_required(login_url="staff_login")
@require_http_methods(["GET", "POST"])
def detail(request, reference):
    check_staff(request)
    lead = get_object_or_404(QuoteRequest, reference=reference)
    form = StatusForm(
        request.POST if request.method == "POST" else None,
        initial={"status": lead.status},
    )
    if request.method == "POST" and form.is_valid():
        lead.change_status(form.cleaned_data["status"])
        return redirect("lead_detail", reference=reference)
    return render(
        request,
        "staff.html",
        {
            "lead": lead,
            "form": form,
            "photos": lead.attachments.filter(expires_at__gt=timezone.now()).order_by(
                "created_at"
            ),
        },
    )


@never_cache
@login_required(login_url="staff_login")
@require_safe
def attachment(request, reference, photo_id):
    check_staff(request)
    photo = get_object_or_404(
        QuoteAttachment,
        pk=photo_id,
        quote__reference=reference,
        expires_at__gt=timezone.now(),
    )
    try:
        stream = open_photo(photo.storage_key)
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size != photo.size:
            stream.close()
            raise Http404
    except OSError:
        raise Http404 from None
    response = FileResponse(
        stream,
        as_attachment=True,
        filename="moving-photo.jpg",
        content_type=photo.media_type,
    )
    response["X-Content-Type-Options"] = "nosniff"
    return response
