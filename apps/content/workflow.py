from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import AuditEvent

from .forms import FIXED, Editor
from .models import Entry, Revision


def source_for(entry):
    source = entry.revisions.filter(language="en", state="published").first()
    if not source and entry.kind == "article":
        return entry.revisions.filter(language="en", seed=True, state="draft").first()
    return source


def latest(entry, language):
    return entry.revisions.filter(language=language).first()


def validate(entry, data, source, language):
    form = Editor(entry.kind, data)
    if not form.is_valid():
        raise ValidationError("Invalid editorial fields.")
    payload = form.payload()
    if entry.kind == "video":
        video = next(
            v
            for v in settings.EDITORIAL_VIDEOS
            if v.identifier == payload["video_source"]
        )
        if video.caption_language != language:
            raise ValidationError(
                "The caption language must match the editorial language."
            )
    if source:
        for key in FIXED & payload.keys():
            if str(payload[key] or "") != str(source.payload.get(key) or ""):
                raise ValidationError(
                    "Keep the original operational fields and references."
                )
    return payload


@transaction.atomic
def save(entry, language, data, actor, previous, source_id=None):
    entry = Entry.objects.select_for_update().get(pk=entry.pk)
    current = latest(entry, language)
    if entry.archived or (current.pk if current else None) != previous:
        raise ValidationError("This entry changed. Reload before saving.")
    source = None if language == "en" else source_for(entry)
    if language != "en" and (not source or source.pk != source_id):
        raise ValidationError("Start from the current published English revision.")
    payload = validate(entry, data, source, language)
    if (
        current
        and current.state in {"draft", "review", "approved"}
        and not current.seed
    ):
        current.state = "retired"
        current.save(update_fields=["state"])
    revision = Revision.objects.create(
        entry=entry, language=language, payload=payload, author=actor, source=source
    )
    AuditEvent.record(actor, "content_revision", revision.pk)
    return revision


@transaction.atomic
def transition(revision, action, actor):
    entry = Entry.objects.select_for_update().get(pk=revision.entry_id)
    rev = entry.revisions.get(pk=revision.pk)
    now = timezone.now()
    if entry.archived:
        raise ValidationError("Archived entry.")
    if action == "archive" and entry.kind == "article":
        entry.archived = True
        entry.save(update_fields=["archived"])
        entry.revisions.exclude(state="retired").update(state="retired")
    elif action == "unpublish" and rev.state == "published":
        rev.state = "retired"
        rev.save(update_fields=["state"])
        if rev.language == "en":
            entry.revisions.exclude(language="en").exclude(state="retired").update(
                state="stale"
            )
    else:
        if rev != latest(entry, rev.language) or (
            rev.source_id and rev.source != source_for(entry)
        ):
            raise ValidationError("Review the latest revision and current source.")
        if action == "review" and rev.state == "draft":
            rev.state = "review"
        elif action == "approve" and rev.state == "review":
            rev.reviewer = actor
            rev.approved_at = now
            rev.state = "approved"
        elif action == "publish" and rev.state == "approved" and rev.reviewer_id:
            if rev.source_id and rev.source.state != "published":
                raise ValidationError("Publish the source first.")
            validate(entry, rev.payload, rev.source, rev.language)
            entry.revisions.filter(language=rev.language, state="published").update(
                state="retired"
            )
            entry.revisions.filter(
                language=rev.language, seed=True, state="draft"
            ).exclude(pk=rev.pk).update(state="retired")
            if rev.language == "en":
                entry.revisions.exclude(language="en").exclude(state="retired").update(
                    state="stale"
                )
            rev.state = "published"
            rev.published_at = now
        else:
            raise ValidationError("This operation is unavailable.")
        rev.save()
    AuditEvent.record(actor, "content_" + action, rev.pk)
