from secrets import choice
from uuid import uuid4

from django.db import IntegrityError, models, router, transaction
from django.utils import timezone


def generate_customer_reference():
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "MM-" + "".join(choice(alphabet) for _ in range(8))


class QuoteRequest(models.Model):
    class Status(models.TextChoices):
        NEW = "NEW", "New"
        CONTACTED = "CONTACTED", "Contacted"

    reference = models.UUIDField(default=uuid4, unique=True, editable=False)
    customer_reference = models.CharField(
        max_length=11, editable=False, default=generate_customer_reference
    )
    submission_language = models.CharField(max_length=7, default="en", editable=False)
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=32)
    email = models.EmailField()
    moving_date = models.DateField()
    pickup_address = models.CharField(max_length=300, blank=True)
    dropoff_address = models.CharField(max_length=300, blank=True)
    moving_details = models.TextField(max_length=2000, blank=True)
    acknowledged_at = models.DateTimeField(default=timezone.now)
    notice_version = models.CharField(max_length=20, default="demo-v1")
    status = models.CharField(max_length=9, choices=Status.choices, default=Status.NEW)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    contacted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["customer_reference"], name="quote_customer_reference_unique"
            ),
            models.CheckConstraint(
                condition=models.Q(status="NEW", contacted_at__isnull=True)
                | models.Q(status="CONTACTED", contacted_at__isnull=False),
                name="quote_valid_status_timestamp",
            ),
        ]

    def save(self, *args, **kwargs):
        if not self._state.adding:
            return super().save(*args, **kwargs)
        using = kwargs.get("using") or router.db_for_write(type(self), instance=self)
        for attempt in range(5):
            try:
                with transaction.atomic(using=using):
                    return super().save(*args, **kwargs)
            except IntegrityError as error:
                diagnostic = getattr(error.__cause__, "diag", None)
                if (
                    getattr(diagnostic, "constraint_name", None)
                    != "quote_customer_reference_unique"
                    or attempt == 4
                ):
                    raise
                self.customer_reference = generate_customer_reference()

    def change_status(self, status):
        if self.status != status:
            self.status = status
            self.contacted_at = (
                timezone.now() if status == self.Status.CONTACTED else None
            )
            self.save(update_fields=["status", "contacted_at", "updated_at"])
