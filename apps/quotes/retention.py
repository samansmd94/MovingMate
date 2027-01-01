"""Bounded retention. All destructive runs require explicit operational approval."""

from datetime import timedelta
from logging import getLogger

from django.conf import settings
from django.db import connection, transaction
from django.db.models import Exists, OuterRef, Q
from django.utils import timezone

from apps.accounts.models import AuditEvent
from apps.chatbot.models import Conversation

from . import storage
from .models import QuoteAttachment, QuoteRequest, Submission
from .submission import STORAGE_LOCK

logger = getLogger(__name__)


def remove_file(key):
    try:
        storage.remove(key)
    except FileNotFoundError:
        return
    except OSError:
        logger.error("Private photo removal failed. Run reconciliation.")
        AuditEvent.record(None, "retention_storage_error")


def sweep(*, apply=False, batch=100):
    if apply and not settings.RETENTION_ENABLED:
        raise PermissionError("Retention enforcement needs explicit approval.")
    if not 1 <= batch <= 500:
        raise ValueError("Batch size must be between 1 and 500.")
    now = timezone.now()
    with transaction.atomic():
        if apply:
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_try_advisory_xact_lock(%s)", [STORAGE_LOCK])
                if not cursor.fetchone()[0]:
                    raise RuntimeError("Private storage in use.")
        chats = (
            Conversation.objects.filter(legal_hold=False, expires_at__lte=now)
            .exclude(quote__legal_hold=True)
            .exclude(quote__attachments__legal_hold=True)
            .order_by("expires_at")
        )
        photos = (
            QuoteAttachment.objects.filter(
                legal_hold=False, expires_at__lte=now, quote__legal_hold=False
            )
            .exclude(quote__conversation__legal_hold=True)
            .order_by("expires_at")
        )
        leads = (
            QuoteRequest.objects.filter(
                legal_hold=False,
                created_at__lte=now
                - timedelta(days=28 * settings.QUOTE_RETENTION_MONTHS),
            )
            .exclude(
                Q(attachments__legal_hold=True)
                | Q(conversation__legal_hold=True)
                | Q(intents__state__in=["processing", "retry"])
                | Q(intents__state="pending", intents__channel__in=["capture", "test"])
            )
            .order_by("created_at")
        )
        if apply:
            chats = chats.select_for_update(of=("self",), skip_locked=True)
            photos = photos.select_for_update(of=("self",), skip_locked=True)
            leads = leads.select_for_update(of=("self",), skip_locked=True)
        chat_ids = list(chats.values_list("pk", flat=True)[:batch])
        files = list(photos.values_list("pk", "storage_key")[:batch])
        quote_ids = [
            lead.pk for lead in leads[:batch] if lead.retention_deadline <= now
        ]
        if apply:
            Conversation.objects.filter(pk__in=chat_ids).delete()
            QuoteAttachment.objects.filter(pk__in=[pk for pk, _ in files]).delete()
            for _, key in files:
                transaction.on_commit(lambda key=key: remove_file(key))
        expired = QuoteRequest.objects.filter(pk__in=quote_ids)
        expired = expired.exclude(attachments__isnull=False)
        if not apply and files:
            remaining = QuoteAttachment.objects.filter(quote_id=OuterRef("pk")).exclude(
                pk__in=[pk for pk, _ in files]
            )
            expired = QuoteRequest.objects.filter(pk__in=quote_ids).filter(
                ~Exists(remaining)
            )
        result = {
            "chats": len(chat_ids),
            "photos": len(files),
            "quotes": expired.count(),
        }
        if apply:
            expired.delete()
            keys = (
                Submission.objects.filter(expires_at__lte=now, quote__legal_hold=False)
                .exclude(
                    Q(quote__attachments__legal_hold=True)
                    | Q(quote__conversation__legal_hold=True)
                )
                .values_list("pk", flat=True)[:batch]
            )
            Submission.objects.filter(pk__in=list(keys)).delete()
            AuditEvent.record(None, "retention_applied")
        else:
            AuditEvent.record(None, "retention_report")
        return result
