"""Shared quote submission boundary. Only validated form data enters this service."""

import json
from contextlib import ExitStack
from datetime import timedelta
from secrets import token_hex

from django.conf import settings
from django.core import signing
from django.db import connection, transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac

from apps.core.analytics import count
from apps.notifications.models import NotificationIntent

from . import storage
from .models import QuoteAttachment, QuoteRequest, Submission
from .photos import check_sizes, decode

LIFETIME = 86400
SALT = "movemate.quote.form"
STORAGE_LOCK = 59352401538221


class Conflict(Exception):
    pass


def issue_key(scope):
    return signing.dumps([digest("scope", scope), token_hex(32)], salt=SALT)


def verify_key(token, scope):
    if not scope or not token or len(token) > 400:
        raise signing.BadSignature
    owner, nonce = signing.loads(token, salt=SALT, max_age=LIFETIME)
    if not constant_time_compare(owner, digest("scope", scope)):
        raise signing.BadSignature
    return digest("key", [scope, nonce])


def digest(purpose, data):
    return salted_hmac(
        f"movemate.quote.{purpose}",
        json.dumps(data, sort_keys=True, default=str),
        algorithm="sha256",
    ).hexdigest()


def submit(data, uploads, language, key, *, origin="website", analytics_source=None):
    if uploads and not settings.QUOTE_PHOTOS_ENABLED:
        raise ValueError("Photo uploads disabled")
    check_sizes(uploads)
    with ExitStack() as stack:
        photos = [decode(upload, stack) for upload in uploads]
        fingerprint = digest(
            "payload", [data, language, [photo.digest for photo in photos]]
        )
        return persist(
            data, photos, language, key, fingerprint, origin, analytics_source
        )


def persist(data, photos, language, key, fingerprint, origin, analytics_source=None):
    written = []
    committing = False
    try:
        with transaction.atomic(durable=True):
            with connection.cursor() as cursor:
                # A concurrent replay must see the first committed result before checking the key.
                cursor.execute(
                    "SELECT pg_advisory_xact_lock(%s)", [int(key[:16], 16) - 2**63]
                )
                if photos:
                    cursor.execute(
                        "SELECT pg_advisory_xact_lock_shared(%s)", [STORAGE_LOCK]
                    )
            now = timezone.now()
            previous = Submission.objects.select_related("quote").filter(pk=key).first()
            if previous:
                if previous.expires_at <= now or not constant_time_compare(
                    previous.fingerprint, fingerprint
                ):
                    raise Conflict
                return previous.quote
            quote = QuoteRequest.objects.create(
                **data,
                origin=origin,
                campaign_source=analytics_source or "",
                submission_language=language,
                acknowledged_at=now,
                notice_version="demo-v2",
            )
            Submission.objects.create(
                key=key,
                fingerprint=fingerprint,
                quote=quote,
                expires_at=now + timedelta(seconds=LIFETIME),
            )
            for photo in photos:
                attachment = QuoteAttachment(
                    quote=quote,
                    size=photo.size,
                    expires_at=now + timedelta(days=settings.PHOTO_RETENTION_DAYS),
                )
                storage.store(attachment.storage_key, photo)
                written.append(attachment.storage_key)
                attachment.save(force_insert=True)
            NotificationIntent.enqueue(quote)
            if analytics_source is not None:
                event = "chat_quote_success" if origin == "chatbot" else "quote_success"
                transaction.on_commit(lambda: count(event, analytics_source))
            # A connection loss at COMMIT is ambiguous. Reconciliation checks the database first.
            committing = True
        return quote
    finally:
        if not committing:
            for key in written:
                try:
                    storage.remove(key)
                except OSError:
                    # An interrupted cleanup is handled by the private reconciliation command.
                    continue
