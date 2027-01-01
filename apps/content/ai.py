import re
from uuid import uuid4

from django import forms
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify
from kombu.exceptions import OperationalError

from apps.accounts.models import AuditEvent
from apps.integrations.editorial import MockProvider
from config.celery import app

from .forms import CITIES, SERVICES
from .models import Entry, Job
from .workflow import latest, save, source_for, validate


class ArticleRequest(forms.Form):
    topic = forms.CharField(max_length=100)
    audience = forms.CharField(max_length=100)
    service = forms.ChoiceField(choices=SERVICES)
    city = forms.ChoiceField(choices=CITIES)
    language = forms.ChoiceField(choices=settings.LANGUAGES)
    keywords = forms.CharField(max_length=120, required=False)
    tone = forms.ChoiceField(
        choices=[("friendly", "Friendly"), ("professional", "Professional")]
    )
    length = forms.IntegerField(min_value=100, max_value=1500, initial=300)
    instructions = forms.CharField(
        max_length=500, required=False, widget=forms.Textarea(attrs={"rows": 3})
    )
    scenario = forms.ChoiceField(
        choices=[
            ("success", "Success"),
            ("malformed", "Malformed response"),
            ("failure", "Provider failure"),
            ("timeout", "Timeout"),
        ]
    )
    identity = forms.UUIDField(widget=forms.HiddenInput, initial=uuid4)

    def clean(self):
        data = super().clean()
        for key in ("topic", "audience", "keywords", "instructions"):
            if re.search(r"[<>@]|\d{7,}", data.get(key, "")):
                self.add_error(
                    key,
                    "Use general editorial guidance without personal information or markup.",
                )
        return data


MAX_RETRIES = 3


def enqueue(job):
    try:
        process.apply_async(
            args=[job.pk],
            queue=settings.EDITORIAL_QUEUE,
            retry=False,
            expires=300,
            soft_time_limit=settings.EDITORIAL_TIMEOUT,
            time_limit=settings.EDITORIAL_TIMEOUT + 5,
        )
    except (OperationalError, OSError, TimeoutError):
        failure = "broker_unavailable"
    except Exception:
        failure = "dispatch_failed"
    else:
        return
    if Job.objects.filter(pk=job.pk, state="queued").update(
        state="failed", failure=failure, updated_at=timezone.now()
    ):
        AuditEvent.record(job.author, "ai_dispatch_failed", job.pk)


@transaction.atomic
def request_job(actor, identity, inputs, source=None):
    if not settings.EDITORIAL_MOCK_ENABLED or not settings.CMS_ENABLED:
        raise ValidationError("Local editorial generation is disabled.")
    if inputs["language"] not in dict(settings.LANGUAGES):
        raise ValidationError("Unsupported language.")
    operation = "translation" if source else "article"
    if source:
        if source != source_for(source.entry) or inputs["language"] == "en":
            raise ValidationError(
                "Select a current English source and a target language."
            )
        prior = latest(source.entry, inputs["language"])
        inputs = {**inputs, "prior": prior.pk if prior else None}
    job, created = Job.objects.get_or_create(
        identity=identity,
        defaults=dict(author=actor, inputs=inputs, operation=operation, source=source),
    )
    if (
        job.author_id != actor.pk
        or job.operation != operation
        or job.source_id != (source.pk if source else None)
        or job.inputs["language"] != inputs["language"]
    ):
        raise ValidationError("Invalid request.")
    if created:
        AuditEvent.record(actor, "ai_queued", job.pk)
        transaction.on_commit(lambda: enqueue(job))
    return job


def structure(data):
    return {
        k: re.findall(r"%\(\w+\)[sd]|\{[\w]+\}|\]\([^)]+\)|^## |^- ", v, re.M)
        for k, v in data.items()
        if isinstance(v, str)
    }


@transaction.atomic
def complete(job, output):
    job = Job.objects.select_for_update().get(pk=job.pk)
    if job.state != "running":
        return
    language = job.inputs["language"]
    if job.source:
        source = job.source
        entry = Entry.objects.select_for_update().get(pk=source.entry_id)
        if (
            source_for(entry) != source
            or set(output) != set(source.payload)
            or structure(output) != structure(source.payload)
        ):
            raise ValidationError("Invalid or outdated source.")
        revision = save(
            entry, language, output, job.author, job.inputs["prior"], source.pk
        )
    else:
        slug = output.pop("slug")
        if slug != slugify(slug) or len(slug) > 65:
            raise ValidationError("Invalid slug.")
        entry = Entry.objects.create(
            kind="article", slug=f"{slug or 'article'}-{job.identity.hex[:8]}"
        )
        if set(output) != {
            "title",
            "summary",
            "body",
            "category",
            "service",
            "city",
            "tags",
            "seo_title",
            "seo_description",
        }:
            raise ValidationError("Incomplete article proposal.")
        payload = validate(entry, output, None, language)
        if language != "en":
            # A localized proposal requires an English source draft for human review.
            english = MockProvider().generate(
                "article", {**job.inputs, "language": "en"}, None
            )
            english.pop("slug")
            source = save(entry, "en", english, job.author, None)
            revision = entry.revisions.create(
                language=language, source=source, payload=payload, author=job.author
            )
        else:
            revision = save(entry, "en", payload, job.author, None)
    job.result = revision
    job.state = "complete"
    job.save()
    AuditEvent.record(job.author, "ai_draft", job.pk)


@app.task(
    name="content.generate", ignore_result=True, soft_time_limit=15, time_limit=20
)
def process(pk):
    if not Job.objects.filter(pk=pk, state="queued").update(
        state="running", updated_at=timezone.now()
    ):
        return
    job = Job.objects.select_related("author", "source").get(pk=pk)
    try:
        if (
            not settings.EDITORIAL_MOCK_ENABLED
            or not settings.CMS_ENABLED
            or job.provider != "mock"
            or not job.author.is_staff
            or not job.author.is_active
        ):
            raise ValidationError("Disabled")
        output = MockProvider().generate(
            job.operation, job.inputs, job.source.payload if job.source else None
        )
        complete(job, output)
        return
    except TimeoutError:
        failure = "timeout"
    except (ValidationError, ValueError, TypeError, KeyError):
        failure = "invalid_or_stale"
    except Exception:
        failure = "provider_failure"
    Job.objects.filter(pk=pk, state="running").update(
        state="failed", failure=failure, updated_at=timezone.now()
    )
    AuditEvent.record(job.author, "ai_failed", pk)
