from uuid import uuid4

from django.conf import settings
from django.db import models
from django.db.models import Q

User = settings.AUTH_USER_MODEL


class Entry(models.Model):
    KINDS = [
        (v, v.title())
        for v in (
            "home",
            "company",
            "page",
            "service",
            "city",
            "article",
            "pricing",
            "faq",
            "checklist",
            "knowledge",
            "video",
        )
    ]
    kind = models.CharField(max_length=16, choices=KINDS)
    slug = models.SlugField(max_length=80)
    position = models.PositiveIntegerField(default=100)
    archived = models.BooleanField(default=False)

    class Meta:
        ordering = ["position", "pk"]
        constraints = [
            models.UniqueConstraint(fields=["kind", "slug"], name="editorial_identity")
        ]

    @property
    def key(self):
        if self.kind in {"home", "company", "page"}:
            return self.slug
        return f"{self.kind}_{self.slug}"


class Revision(models.Model):
    entry = models.ForeignKey(Entry, related_name="revisions", on_delete=models.PROTECT)
    language = models.CharField(max_length=7, choices=settings.LANGUAGES)
    source = models.ForeignKey("self", null=True, on_delete=models.PROTECT)
    payload = models.JSONField()
    state = models.CharField(
        max_length=12,
        default="draft",
        choices=[
            (x, x)
            for x in ("draft", "review", "approved", "published", "retired", "stale")
        ],
    )
    seed = models.BooleanField(default=False)
    author = models.ForeignKey(
        User, null=True, on_delete=models.SET_NULL, related_name="+"
    )
    reviewer = models.ForeignKey(
        User, null=True, on_delete=models.SET_NULL, related_name="+"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True)
    published_at = models.DateTimeField(null=True)

    class Meta:
        ordering = ["-pk"]
        indexes = [models.Index(fields=["entry", "language", "-id"])]
        constraints = [
            models.UniqueConstraint(
                fields=["entry", "language"],
                condition=Q(state="published"),
                name="single_public_revision",
            ),
            models.CheckConstraint(
                condition=Q(language="en", source__isnull=True)
                | (~Q(language="en") & Q(source__isnull=False)),
                name="editorial_source_required",
            ),
            models.CheckConstraint(
                condition=Q(seed=True)
                | ~Q(state__in=["approved", "published"])
                | Q(approved_at__isnull=False),
                name="editorial_human_review",
            ),
        ]


class Media(models.Model):
    key = models.UUIDField(default=uuid4, unique=True)
    image = models.BinaryField()
    metadata = models.JSONField()
    consent_acknowledged = models.BooleanField(default=False)
    author = models.ForeignKey(
        User, null=True, on_delete=models.SET_NULL, related_name="+"
    )
    approved_by = models.ForeignKey(
        User, null=True, on_delete=models.SET_NULL, related_name="+"
    )
    approved_at = models.DateTimeField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)


class Job(models.Model):
    identity = models.UUIDField(default=uuid4, unique=True)
    author = models.ForeignKey(User, on_delete=models.PROTECT)
    operation = models.CharField(max_length=16)
    provider = models.CharField(max_length=16, default="mock")
    state = models.CharField(max_length=16, default="queued")
    inputs = models.JSONField()
    source = models.ForeignKey(
        Revision, null=True, on_delete=models.PROTECT, related_name="+"
    )
    result = models.ForeignKey(
        Revision, null=True, on_delete=models.PROTECT, related_name="+"
    )
    failure = models.CharField(max_length=32, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-pk"]
