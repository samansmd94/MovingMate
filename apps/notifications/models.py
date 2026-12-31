from uuid import uuid4

from django.conf import settings
from django.db import models


class NotificationIntent(models.Model):
    class State(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        RETRY = "retry", "Retry scheduled"
        SUBMITTED = "submitted", "Submitted to transport"
        FAILED = "failed", "Failed"
        AMBIGUOUS = "ambiguous", "Delivery uncertain"

    class Kind(models.TextChoices):
        CUSTOMER = "customer", "Customer acknowledgement"
        STAFF = "staff", "New request"

    quote = models.ForeignKey(
        "quotes.QuoteRequest", on_delete=models.CASCADE, related_name="intents"
    )
    kind = models.CharField(max_length=8, choices=Kind.choices)
    state = models.CharField(
        max_length=12, choices=State.choices, default=State.PENDING
    )
    channel = models.CharField(max_length=10, default="disabled", editable=False)
    attempt_count = models.PositiveIntegerField(default=0)
    cycle_attempts = models.PositiveSmallIntegerField(default=0)
    last_attempt_at = models.DateTimeField(null=True)
    next_attempt_at = models.DateTimeField(null=True)
    submitted_at = models.DateTimeField(null=True)
    failure = models.CharField(max_length=32, blank=True)
    lease_until = models.DateTimeField(null=True)
    delivery_id = models.UUIDField(editable=False, null=True)
    locale = models.CharField(max_length=7)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(channel__in=["disabled", "capture", "test"]),
                name="intent_channel",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    state__in=[
                        "pending",
                        "processing",
                        "retry",
                        "submitted",
                        "failed",
                        "ambiguous",
                    ]
                ),
                name="intent_state",
            ),
            models.CheckConstraint(
                condition=models.Q(state="processing", lease_until__isnull=False)
                | (~models.Q(state="processing") & models.Q(lease_until__isnull=True)),
                name="intent_lease",
            ),
            models.CheckConstraint(
                condition=models.Q(state="submitted", submitted_at__isnull=False)
                | (~models.Q(state="submitted") & models.Q(submitted_at__isnull=True)),
                name="intent_submission_time",
            ),
            models.CheckConstraint(
                condition=models.Q(state="retry", next_attempt_at__isnull=False)
                | (~models.Q(state="retry") & models.Q(next_attempt_at__isnull=True)),
                name="intent_retry_time",
            ),
            models.UniqueConstraint(
                fields=["quote", "kind"], name="one_intent_per_quote_kind"
            ),
            models.CheckConstraint(
                condition=models.Q(kind__in=["customer", "staff"]),
                name="valid_quote_intent_kind",
            ),
        ]
        indexes = [
            models.Index(fields=["state", "created_at"]),
            models.Index(fields=["channel", "state", "next_attempt_at"]),
            models.Index(fields=["state", "lease_until"]),
        ]

    @classmethod
    def enqueue(cls, quote):
        channel = settings.NOTIFICATION_CHANNEL
        cls.objects.bulk_create(
            [
                cls(
                    quote=quote,
                    delivery_id=uuid4(),
                    channel=channel,
                    kind=cls.Kind.CUSTOMER,
                    locale=quote.submission_language,
                ),
                cls(
                    quote=quote,
                    channel=channel,
                    delivery_id=uuid4(),
                    kind=cls.Kind.STAFF,
                    locale="en",
                ),
            ]
        )


class NotificationAttempt(models.Model):
    intent = models.ForeignKey(
        NotificationIntent, on_delete=models.CASCADE, related_name="attempts"
    )
    number = models.PositiveIntegerField()
    started_at = models.DateTimeField()
    finished_at = models.DateTimeField(null=True)
    outcome = models.CharField(max_length=12, choices=NotificationIntent.State.choices)
    failure = models.CharField(max_length=32, blank=True)

    class Meta:
        ordering = ["-number"]
        constraints = [
            models.UniqueConstraint(
                fields=["intent", "number"], name="notification_attempt_number"
            )
        ]
