from django.db import models


class NotificationIntent(models.Model):
    class Kind(models.TextChoices):
        CUSTOMER = "customer", "Customer acknowledgement"
        STAFF = "staff", "New request"

    quote = models.ForeignKey(
        "quotes.QuoteRequest", on_delete=models.CASCADE, related_name="intents"
    )
    kind = models.CharField(max_length=8, choices=Kind.choices)
    state = models.CharField(max_length=12, default="pending")
    locale = models.CharField(max_length=7)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["quote", "kind"], name="one_intent_per_quote_kind"
            ),
            models.CheckConstraint(
                condition=models.Q(kind__in=["customer", "staff"]),
                name="valid_quote_intent_kind",
            ),
        ]
        indexes = [models.Index(fields=["state", "created_at"])]

    @classmethod
    def enqueue(cls, quote):
        cls.objects.bulk_create(
            [
                cls(
                    quote=quote,
                    kind=cls.Kind.CUSTOMER,
                    locale=quote.submission_language,
                ),
                cls(quote=quote, kind=cls.Kind.STAFF, locale="en"),
            ]
        )
