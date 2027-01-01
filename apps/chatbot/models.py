from datetime import timedelta
from uuid import uuid4

from django.conf import settings
from django.db import models
from django.utils import timezone


def expiry():
    return timezone.now() + timedelta(days=settings.CHAT_RETENTION_DAYS)


class Conversation(models.Model):
    legal_hold = models.BooleanField(default=False)
    key = models.UUIDField(default=uuid4, unique=True)
    language = models.CharField(max_length=7)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(default=expiry, db_index=True)
    quote = models.ForeignKey(
        "quotes.QuoteRequest", null=True, on_delete=models.SET_NULL
    )

    class Meta:
        ordering = ["-pk"]


class Turn(models.Model):
    conversation = models.ForeignKey(
        Conversation, related_name="turns", on_delete=models.CASCADE
    )
    topic = models.CharField(max_length=32)
    source = models.ForeignKey("content.Revision", null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
