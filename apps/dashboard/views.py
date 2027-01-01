import csv
import os
import stat
from datetime import timedelta

from django.conf import settings
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Case, Count, Exists, OuterRef, Q, When
from django.http import FileResponse, Http404, HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import (
    require_http_methods,
    require_POST,
    require_safe,
)

from apps.accounts.access import staff_required
from apps.accounts.models import AuditEvent
from apps.notifications.delivery import requeue
from apps.notifications.models import NotificationIntent
from apps.quotes.forms import StatusForm
from apps.quotes.models import QuoteAttachment, QuoteRequest
from apps.quotes.storage import open_photo

from .forms import Filters, NoteForm
from .models import QuoteNote


@staff_required
@sensitive_post_parameters()
@require_http_methods(["GET", "POST"])
def dashboard(request):
    today = timezone.localdate()
    counts = QuoteRequest.objects.aggregate(
        total=Count("pk"),
        chatbot=Count("pk", filter=Q(origin="chatbot")),
        new=Count("pk", filter=Q(status=QuoteRequest.Status.NEW)),
        contacted=Count("pk", filter=Q(status=QuoteRequest.Status.CONTACTED)),
        today=Count("pk", filter=Q(created_at__date=today)),
        week=Count("pk", filter=Q(created_at__date__gte=today - timedelta(days=6))),
    )
    counts["failures"] = NotificationIntent.objects.filter(state__in=ATTENTION).count()
    values = request.POST if request.method == "POST" else request.GET
    if request.method == "GET" and "q" in values:
        return HttpResponseBadRequest("Use the search form.")
    filters = Filters(values)
    leads = filtered(filters)
    page = Paginator(leads, settings.STAFF_PAGE_SIZE).get_page(values.get("page"))
    return render(
        request,
        "staff.html",
        {
            "counts": counts,
            "leads": page.object_list,
            "page": page,
            "filters": filters,
        },
    )


@staff_required
@require_http_methods(["GET", "POST"])
def detail(request, reference):
    lead = get_object_or_404(QuoteRequest, reference=reference)
    form = StatusForm(
        request.POST if request.method == "POST" else None,
        initial={"status": lead.status},
    )
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            lead = QuoteRequest.objects.select_for_update().get(pk=lead.pk)
            if lead.status != form.cleaned_data["status"]:
                lead.change_status(form.cleaned_data["status"])
                AuditEvent.record(
                    request.user, "status_" + lead.status.lower(), lead.pk
                )
        return redirect("lead_detail", reference=reference)
    return render(
        request,
        "staff.html",
        {
            "lead": lead,
            "form": form,
            "note_form": NoteForm(),
            "intents": lead.intents.prefetch_related("attempts"),
            "notes": lead.notes.select_related("author"),
            "photos": lead.attachments.filter(expires_at__gt=timezone.now()).order_by(
                "created_at"
            ),
        },
    )


@staff_required
@require_safe
def attachment(request, reference, photo_id):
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
    AuditEvent.record(request.user, "photo_download", photo.quote_id)
    response = FileResponse(
        stream,
        as_attachment=True,
        filename="moving-photo.jpg",
        content_type=photo.media_type,
    )
    response["X-Content-Type-Options"] = "nosniff"
    return response


ATTENTION = (NotificationIntent.State.FAILED, NotificationIntent.State.AMBIGUOUS)


def filtered(filters):
    if not filters.is_valid():
        return QuoteRequest.objects.none()
    data = filters.cleaned_data
    leads = QuoteRequest.objects.all()
    if data["q"]:
        q = data["q"]
        leads = leads.filter(
            Q(customer_reference__icontains=q)
            | Q(full_name__icontains=q)
            | Q(phone__icontains=q)
            | Q(email__icontains=q)
        )
    if data["status"]:
        leads = leads.filter(status=data["status"])
    if data["start"]:
        leads = leads.filter(created_at__date__gte=data["start"])
    if data["end"]:
        leads = leads.filter(created_at__date__lte=data["end"])
    failures = NotificationIntent.objects.filter(
        quote=OuterRef("pk"), state__in=ATTENTION
    )
    if data["attention"]:
        leads = leads.filter(Exists(failures))
    priority = Case(When(status=QuoteRequest.Status.NEW, then=0), default=1)
    return leads.annotate(
        photo_count=Count("attachments"), needs_attention=Exists(failures)
    ).order_by(priority, "-created_at", "-pk")


@staff_required
@sensitive_post_parameters()
@require_POST
@transaction.atomic
def note(request, reference):
    lead = get_object_or_404(QuoteRequest, reference=reference)
    form = NoteForm(request.POST)
    if not form.is_valid():
        return HttpResponseBadRequest("Enter a note of up to 2000 characters.")
    QuoteNote.objects.create(
        quote=lead, author=request.user, body=form.cleaned_data["body"]
    )
    AuditEvent.record(request.user, "note_added", lead.pk)
    return redirect("lead_detail", reference=reference)


@staff_required
@require_POST
@transaction.atomic
def notification(request, reference, intent_id):
    lead = get_object_or_404(QuoteRequest, reference=reference)
    if intent_id > 2**63 - 1:
        raise Http404
    action = request.POST.get("action")
    if request.POST.get("confirm") != "yes":
        return HttpResponseBadRequest("Confirmation required.")
    try:
        requeue(intent_id, lead.pk, action)
    except NotificationIntent.DoesNotExist:
        raise Http404 from None
    except ValueError:
        return HttpResponse("This operation is unavailable.", status=409)
    AuditEvent.record(request.user, "notification_" + action, intent_id)
    return redirect("lead_detail", reference=reference)


def csv_cell(value):
    text = str(value)
    if text.lstrip().startswith(("=", "+", "-", "@")) or text.startswith(
        ("\t", "\r", "\n")
    ):
        return "'" + text
    return text


@staff_required
@sensitive_post_parameters()
@require_POST
def export(request):
    filters = Filters(request.POST)
    if not filters.is_valid() or not any(filters.cleaned_data.values()):
        return HttpResponseBadRequest("Choose at least one filter.")
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="movemate-quotes.csv"'
    response["X-Content-Type-Options"] = "nosniff"
    response.write("\ufeff")
    writer = csv.writer(response)
    writer.writerow(
        ["Reference", "Name", "Phone", "Status", "Submitted (Pacific)", "Moving date"]
    )
    for lead in filtered(filters).iterator(chunk_size=100):
        writer.writerow(
            [
                csv_cell(value)
                for value in (
                    lead.customer_reference,
                    lead.full_name,
                    lead.phone,
                    lead.status,
                    timezone.localtime(lead.created_at).isoformat(),
                    lead.moving_date,
                )
            ]
        )
    AuditEvent.record(request.user, "quote_export")
    return response


@staff_required
@require_safe
def audit(request):
    events = AuditEvent.objects.select_related("actor")[:100]
    return render(request, "staff_audit.html", {"events": events})
