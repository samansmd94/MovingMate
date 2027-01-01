from contextlib import ExitStack
from uuid import uuid4

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.http import Http404, HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import (
    require_http_methods,
    require_POST,
    require_safe,
)

from apps.accounts.access import staff_required
from apps.accounts.models import AuditEvent
from apps.core.editorial import render_blocks
from apps.quotes.photos import decode

from .forms import Editor, NewEntry, Upload
from .models import Entry, Media, Revision
from .workflow import latest, save, source_for, transition


@staff_required
@require_http_methods(["GET", "POST"])
def library(request):
    kind = request.GET.get("kind", "")
    from django.db.models import Prefetch

    entries = Entry.objects.prefetch_related(
        Prefetch(
            "revisions",
            queryset=Revision.objects.filter(language="en")[:1],
            to_attr="source_revisions",
        )
    )
    if kind:
        entries = entries.filter(kind=kind)
    form = NewEntry(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                entry = Entry.objects.create(**form.cleaned_data)
                AuditEvent.record(request.user, "content_created", entry.pk)
                return redirect("editor", entry.pk, "en")
        except IntegrityError:
            form.add_error("slug", "This slug is already in use.")
    return render(
        request,
        "content/library.html",
        {
            "entries": Paginator(entries, 25).get_page(request.GET.get("page")),
            "form": form,
            "kinds": Entry.KINDS,
            "kind": kind,
        },
    )


@staff_required
@require_http_methods(["GET", "POST"])
def editor(request, pk, language):
    if language not in dict(settings.LANGUAGES):
        raise Http404
    entry = get_object_or_404(Entry, pk=pk)
    current = latest(entry, language)
    source = source_for(entry) if language != "en" else None
    initial = current or source
    form = Editor(
        entry.kind,
        request.POST if request.method == "POST" else None,
        initial=initial.payload if initial else {},
    )
    if request.method == "POST" and form.is_valid():
        try:
            save(
                entry,
                language,
                form.payload(),
                request.user,
                int(request.POST.get("previous") or 0) or None,
                int(request.POST.get("source") or 0) or None,
            )
            return redirect("editor", pk, language)
        except (ValidationError, ValueError) as error:
            form.add_error(None, str(error))
    history = entry.revisions.filter(language=language).select_related(
        "reviewer", "author"
    )
    return render(
        request,
        "content/edit.html",
        dict(
            entry=entry,
            current=current,
            source=source,
            form=form,
            history=Paginator(history, 25).get_page(request.GET.get("page")),
            languages=settings.LANGUAGES,
            identity=uuid4(),
            locale=language,
            public=entry.revisions.filter(language=language, state="published").first(),
        ),
    )


@staff_required
@require_POST
def change(request, pk):
    revision = get_object_or_404(Revision, pk=pk)
    action = request.POST.get("action")
    if action in {"approve", "publish"} and request.POST.get("confirm") != "yes":
        return HttpResponseBadRequest(
            "Confirm that the text and factual claims have been reviewed."
        )
    try:
        transition(revision, action, request.user)
    except ValidationError as error:
        return HttpResponse(error.messages[0], status=409)
    return redirect("editor", revision.entry_id, revision.language)


@staff_required
@require_safe
def preview(request, pk):
    rev = get_object_or_404(Revision.objects.select_related("entry"), pk=pk)
    data = rev.payload
    blocks = (
        render_blocks(data.get("body", "").split("\n\n"))
        if rev.entry.kind == "article"
        else ()
    )
    response = render(
        request,
        "content/preview.html",
        dict(revision=rev, data=data, paragraphs=blocks),
    )
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response


@staff_required
@require_http_methods(["GET", "POST"])
def media(request):
    form = Upload(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        try:
            with ExitStack() as stack:
                image = decode(data["image"], stack).content.read()
        except ValidationError as error:
            form.add_error("image", error)
        else:
            metadata = {"en": {"alt": data["alt"], "caption": data["caption"]}}
            for code, _ in settings.LANGUAGES[1:]:
                if data["alt_" + code]:
                    metadata[code] = {
                        "alt": data["alt_" + code],
                        "caption": data["caption_" + code],
                    }
            with transaction.atomic():
                asset = Media.objects.create(
                    image=image,
                    metadata=metadata,
                    author=request.user,
                    consent_acknowledged=True,
                )
                AuditEvent.record(request.user, "media_uploaded", asset.pk)
            return redirect("editorial_media")
    assets = Paginator(Media.objects.defer("image").order_by("-pk"), 25).get_page(
        request.GET.get("page")
    )
    return render(request, "content/media.html", {"form": form, "assets": assets})


@staff_required
@require_POST
@transaction.atomic
def approve_media(request, pk):
    asset = get_object_or_404(
        Media.objects.select_for_update().defer("image"),
        pk=pk,
        consent_acknowledged=True,
    )
    if request.POST.get("confirm") != "yes" or asset.approved_at:
        return HttpResponseBadRequest("Review and confirm this image.")
    asset.approved_at = timezone.now()
    asset.approved_by = request.user
    asset.save(update_fields=["approved_at", "approved_by"])
    AuditEvent.record(request.user, "media_approved", asset.pk)
    return redirect("editorial_media")


@never_cache
@require_safe
def image(request, key):
    if not settings.CMS_ENABLED or request.META.get("MOVEMATE_EXTERNAL_DEMO"):
        raise Http404
    asset = get_object_or_404(
        Media, key=key, approved_at__isnull=False, consent_acknowledged=True
    )
    if not Revision.objects.filter(
        state="published", entry__archived=False, payload__media=str(key)
    ).exists():
        raise Http404
    response = HttpResponse(bytes(asset.image), content_type="image/jpeg")
    response["X-Content-Type-Options"] = "nosniff"
    return response


@staff_required
@require_http_methods(["GET", "POST"])
def jobs(request):
    from .ai import ArticleRequest, request_job
    from .models import Job

    form = ArticleRequest(request.POST or None)
    if request.method == "POST" and form.is_valid():
        values = form.cleaned_data.copy()
        identity = values.pop("identity")
        try:
            request_job(request.user, identity, values)
            return redirect("editorial_jobs")
        except ValidationError as error:
            form.add_error(None, error)
    listing = Job.objects.filter(author=request.user).select_related("result")
    return render(
        request,
        "content/jobs.html",
        {
            "form": form,
            "jobs": Paginator(listing, 25).get_page(request.GET.get("page")),
        },
    )


@staff_required
@require_POST
@transaction.atomic
def translate(request, pk):
    from uuid import UUID, uuid5

    from .ai import request_job

    source = get_object_or_404(Revision, pk=pk, language="en")
    targets = set(request.POST.getlist("target"))
    if not targets or not targets <= set(dict(settings.LANGUAGES)) - {"en"}:
        return HttpResponseBadRequest("Choose supported languages.")
    try:
        identity = UUID(request.POST.get("identity", ""))
        for code in sorted(targets):
            request_job(request.user, uuid5(identity, code), {"language": code}, source)
    except (ValidationError, ValueError):
        transaction.set_rollback(True)
        return HttpResponseBadRequest("Choose a current English revision.")
    return redirect("editorial_jobs")


@staff_required
@require_POST
@transaction.atomic
def retry(request, pk):
    from .ai import MAX_RETRIES, enqueue
    from .models import Job

    job = get_object_or_404(
        Job.objects.select_for_update(), pk=pk, author=request.user, state="failed"
    )
    retries = job.inputs.get("retries", 0)
    if retries >= MAX_RETRIES or job.failure == "invalid_or_stale":
        return HttpResponse("Start a new job with current inputs.", status=409)
    job.inputs["retries"] = retries + 1
    job.inputs["scenario"] = "success"
    job.state = "queued"
    job.failure = ""
    job.save()
    AuditEvent.record(request.user, "ai_retry", pk)
    transaction.on_commit(lambda: enqueue(job))
    return redirect("editorial_jobs")
