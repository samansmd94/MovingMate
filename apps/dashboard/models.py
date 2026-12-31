from django.conf import settings
from django.db import models


class QuoteNote(models.Model):
    quote = models.ForeignKey(
        "quotes.QuoteRequest", related_name="notes", on_delete=models.CASCADE
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL
    )
    body = models.TextField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        indexes = [models.Index(fields=["quote", "created_at"])]
