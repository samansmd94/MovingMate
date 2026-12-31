"""PostgreSQL is authoritative. A transport call never holds an outbox row lock."""

import logging
import smtplib
from datetime import timedelta
from random import randint
from uuid import uuid4

from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from .mail import deliver
from .models import NotificationAttempt, NotificationIntent

log = logging.getLogger(__name__)
State = NotificationIntent.State


def eligible():
    channel = settings.NOTIFICATION_CHANNEL
    if channel not in {"test", "capture"}:
        return NotificationIntent.objects.none()
    return NotificationIntent.objects.filter(channel=channel)


@transaction.atomic
def claim():
    now = timezone.now()
    intent = (
        eligible()
        .select_for_update(skip_locked=True)
        .filter(Q(state=State.PENDING) | Q(state=State.RETRY, next_attempt_at__lte=now))
        .order_by("created_at", "pk")
        .first()
    )
    if not intent:
        return None
    intent.state = State.PROCESSING
    intent.last_attempt_at = now
    intent.next_attempt_at = None
    intent.lease_until = now + timedelta(seconds=settings.NOTIFICATION_LEASE_SECONDS)
    intent.failure = ""
    intent.attempt_count += 1
    intent.cycle_attempts += 1
    intent.save()
    NotificationAttempt.objects.create(
        intent=intent,
        number=intent.attempt_count,
        started_at=now,
        outcome=State.PROCESSING,
    )
    return intent


@transaction.atomic
def finish(intent_id, number, state, failure):
    intent = NotificationIntent.objects.select_for_update().get(pk=intent_id)
    if intent.state != State.PROCESSING or intent.attempt_count != number:
        return
    now = timezone.now()
    if state == State.RETRY:
        if intent.cycle_attempts >= settings.NOTIFICATION_MAX_ATTEMPTS:
            state, failure = State.FAILED, "retry_exhausted"
        else:
            delay = min(1800, 30 * 2 ** min(intent.cycle_attempts - 1, 6))
            intent.next_attempt_at = now + timedelta(seconds=delay + randint(0, 10))
    if state == State.SUBMITTED:
        intent.submitted_at = now
    intent.lease_until = None
    intent.state = state
    intent.failure = failure
    intent.save()
    NotificationAttempt.objects.filter(intent=intent, number=number).update(
        outcome=state, failure=failure, finished_at=now
    )
    if failure:
        log.warning(
            "notification=%s attempt=%s outcome=%s reason=%s",
            intent.pk,
            number,
            state,
            failure,
        )


def send(intent):
    try:
        if deliver(intent) != 1:
            return State.AMBIGUOUS, "unknown_outcome"
    except smtplib.SMTPRecipientsRefused as exc:
        codes = [item[0] for item in exc.recipients.values()]
        if codes and all(400 <= code < 500 for code in codes):
            return State.RETRY, "temporary_refusal"
        return State.FAILED, "recipient_refused"
    except smtplib.SMTPResponseException as exc:
        if 400 <= exc.smtp_code < 500:
            return State.RETRY, "temporary_refusal"
        return State.FAILED, "transport_refused"
    except ConnectionRefusedError:
        return State.RETRY, "unavailable"
    except ValueError:
        return State.FAILED, "invalid_configuration"
    except (OSError, smtplib.SMTPException):
        return State.AMBIGUOUS, "connection_lost"
    except Exception:
        # A transport extension may fail after submission. Do not replay or expose its error.
        return State.AMBIGUOUS, "unexpected_error"
    return State.SUBMITTED, ""


def dispatch():
    expired = eligible().filter(state=State.PROCESSING, lease_until__lte=timezone.now())
    for pk, number in expired.values_list("pk", "attempt_count")[
        : settings.NOTIFICATION_BATCH_SIZE
    ]:
        finish(pk, number, State.AMBIGUOUS, "lease_expired")
    for _ in range(settings.NOTIFICATION_BATCH_SIZE):
        intent = claim()
        if intent is None:
            break
        state, failure = send(intent)
        finish(intent.pk, intent.attempt_count, state, failure)


@transaction.atomic
def requeue(intent_id, quote_id, action):
    intent = eligible().select_for_update().get(pk=intent_id, quote_id=quote_id)
    if action == "resend" and intent.state == State.SUBMITTED:
        intent.delivery_id = uuid4()
    elif action != "retry" or intent.state not in {
        State.FAILED,
        State.RETRY,
        State.AMBIGUOUS,
    }:
        raise ValueError("Invalid notification operation")
    intent.state = State.PENDING
    intent.cycle_attempts = 0
    intent.next_attempt_at = None
    intent.submitted_at = None
    intent.failure = ""
    intent.save()
