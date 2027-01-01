import smtplib
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import pytest
from django.core import mail
from django.db import connections
from django.utils import timezone
from django.utils.translation import override

from apps.notifications import delivery
from apps.notifications.models import NotificationIntent
from apps.notifications.tasks import dispatch_task
from apps.quotes.models import QuoteRequest

State = NotificationIntent.State
pytestmark = pytest.mark.django_db


def submit(client, locale="en"):
    url = f"/{locale}/quote/"
    response = client.post(
        url,
        {
            "submission_key": client.get(url).context["submission_key"],
            "full_name": "Demo <Example>",
            "phone": "604-555-0142",
            "email": "customer@example.test",
            "moving_date": timezone.localdate(),
            "pickup_address": "Private address",
            "acknowledge": "on",
        },
    )
    assert response.status_code == 302
    return QuoteRequest.objects.get()


@pytest.mark.parametrize(
    "locale,phrase",
    [
        ("en", "We received your estimate request."),
        ("fa", "درخواست استیمیت شما را دریافت کردیم."),
        ("pa", "ਸਾਨੂੰ ਤੁਹਾਡੀ ਅੰਦਾਜ਼ੇ ਦੀ ਬੇਨਤੀ ਮਿਲ ਗਈ ਹੈ।"),
        ("zh-hans", "我们已收到您的报价申请。"),
    ],
)
def test_localized_independent_mail(client, locale, phrase):
    with patch("celery.app.task.Task.apply_async", side_effect=ConnectionError):
        quote = submit(client, locale)
    assert quote.intents.count() == 2 and not mail.outbox
    with override("fa"):
        dispatch_task()
        dispatch_task()
    customer, company = mail.outbox
    assert phrase in customer.body and phrase in customer.alternatives[0].content
    assert customer.to == ["customer@example.test"]
    assert company.to == ["sales@example.test"]
    assert "New estimate request" in company.subject and quote.phone in company.body
    assert "https://staff.example.test/staff/" in company.body
    for item in (customer, company):
        assert quote.customer_reference in item.body
        assert "Private address" not in item.body and not item.attachments
        assert item.alternatives[0].mimetype == "text/html"
        assert "Demo &lt;Example&gt;" in item.alternatives[0].content
    assert ('dir="rtl"' in customer.alternatives[0].content) == (locale == "fa")
    assert quote.intents.filter(state=State.SUBMITTED, attempt_count=1).count() == 2


def test_failure_and_retry_exhaustion(client, settings, monkeypatch):
    settings.NOTIFICATION_MAX_ATTEMPTS = 2
    quote = submit(client)
    customer = quote.intents.get(kind="customer")
    company = quote.intents.get(kind="staff")

    def refuse(intent):
        raise smtplib.SMTPDataError(
            451 if intent.kind == "customer" else 550, b"private detail"
        )

    monkeypatch.setattr(delivery, "deliver", refuse)
    delivery.dispatch()
    customer.refresh_from_db()
    company.refresh_from_db()
    assert company.state == State.FAILED and company.failure == "transport_refused"
    assert customer.state == State.RETRY and customer.next_attempt_at > timezone.now()
    delivery.dispatch()
    assert customer.attempts.count() == 1
    quote.intents.filter(pk=customer.pk).update(next_attempt_at=timezone.now())
    delivery.dispatch()
    customer.refresh_from_db()
    assert customer.state == State.FAILED and customer.failure == "retry_exhausted"
    assert customer.attempts.count() == 2 and company.attempts.count() == 1


def test_interruption_and_ambiguous_outcome(client, monkeypatch):
    quote = submit(client)
    claimed = delivery.claim()
    quote.intents.filter(pk=claimed.pk).update(lease_until=timezone.now())

    def disconnect(intent):
        raise smtplib.SMTPServerDisconnected("private")

    monkeypatch.setattr(delivery, "deliver", disconnect)
    delivery.dispatch()
    delivery.dispatch()
    assert quote.intents.filter(state=State.AMBIGUOUS, attempt_count=1).count() == 2
    delivery.finish(claimed.pk, 1, State.SUBMITTED, "")
    claimed.refresh_from_db()
    assert claimed.failure == "lease_expired"


def test_historical_and_disabled_channels(client, settings):
    settings.NOTIFICATION_CHANNEL = "disabled"
    quote = submit(client)
    settings.NOTIFICATION_CHANNEL = "test"
    delivery.dispatch()
    assert not mail.outbox
    assert quote.intents.filter(state="pending", attempt_count=0).count() == 2


def test_confirmed_retry_and_resend(client, staff_login):
    quote = submit(client)
    staff_login()
    delivery.dispatch()
    intent = quote.intents.get(kind="customer")
    original = intent.delivery_id
    url = f"/staff/{quote.reference}/notifications/{intent.pk}/"
    assert client.post(url, {"action": "resend"}).status_code == 400
    assert client.post(url, {"action": "retry", "confirm": "yes"}).status_code == 409
    assert client.post(url, {"action": "resend", "confirm": "yes"}).status_code == 302
    assert client.post(url, {"action": "resend", "confirm": "yes"}).status_code == 409
    delivery.dispatch()
    intent.refresh_from_db()
    assert intent.delivery_id != original and intent.attempt_count == 2
    assert len(mail.outbox) == 3
    quote.intents.filter(pk=intent.pk).update(state=State.FAILED, submitted_at=None)
    assert client.post(url, {"action": "retry", "confirm": "yes"}).status_code == 302
    delivery.dispatch()
    assert len(mail.outbox) == 4
    assert mail.outbox[-1].extra_headers == mail.outbox[-2].extra_headers


@pytest.mark.django_db(transaction=True)
def test_concurrent_workers(client, monkeypatch):
    quote = submit(client)
    sent = []

    def capture(intent):
        sent.append(intent.pk)
        return 1

    monkeypatch.setattr(delivery, "deliver", capture)

    def worker(_):
        try:
            delivery.dispatch()
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(worker, range(2)))
    assert sorted(sent) == sorted(quote.intents.values_list("pk", flat=True))
    assert quote.intents.filter(state=State.SUBMITTED, attempt_count=1).count() == 2


def test_capture_is_explicit_and_local(client, settings, monkeypatch):
    from apps.notifications import mail as transport

    settings.NOTIFICATION_CHANNEL = "capture"
    monkeypatch.setattr(
        transport,
        "settings",
        type(
            "Local",
            (),
            {
                "SETTINGS_MODULE": "config.settings.development",
                "CMS_ENABLED": False,
                "STAFF_RECIPIENT": "sales@example.test",
                "EMAIL_HOST": "mailpit",
                "EMAIL_PORT": 1025,
                "COMPANY_CONTACT": "",
                "STAFF_ORIGIN": "",
            },
        ),
    )
    quote = submit(client)
    sent = []

    class Capture:
        def send_messages(self, messages):
            sent.extend(messages)
            return len(messages)

    monkeypatch.setattr(transport, "get_connection", lambda *args, **kwargs: Capture())
    transport.settings.EMAIL_HOST = "smtp.example.test"
    delivery.dispatch()
    assert not sent and quote.intents.filter(state=State.FAILED).count() == 2
    transport.settings.EMAIL_HOST = "mailpit"
    for intent in quote.intents.all():
        delivery.requeue(intent.pk, quote.pk, "retry")
    delivery.dispatch()
    assert len(sent) == 2
    assert all(item.to[0].endswith("@example.test") for item in sent)


def test_pending_and_retry_are_bounded(client, settings):
    settings.NOTIFICATION_BATCH_SIZE = 1
    quote = submit(client)
    delivery.dispatch()
    assert quote.intents.filter(state=State.PENDING).count() == 1
    delivery.dispatch()
    assert quote.intents.filter(state=State.SUBMITTED).count() == 2
    assert len(mail.outbox) == 2


def test_customer_failure_does_not_stop_company_delivery(client, monkeypatch):
    quote = submit(client)
    original = delivery.deliver

    def transport(intent):
        if intent.kind == "customer":
            raise smtplib.SMTPRecipientsRefused(
                {"customer@example.test": (550, b"private")}
            )
        return original(intent)

    monkeypatch.setattr(delivery, "deliver", transport)
    delivery.dispatch()
    assert quote.intents.get(kind="customer").state == State.FAILED
    assert quote.intents.get(kind="staff").state == State.SUBMITTED
    assert [item.to for item in mail.outbox] == [["sales@example.test"]]


def test_notification_actions_are_scoped_to_the_quote(client, staff_login):
    quote = submit(client)
    staff_login()
    delivery.dispatch()
    intent = quote.intents.get(kind="customer")
    other = QuoteRequest.objects.create(
        full_name="Another demo",
        phone="+16045550142",
        email="another@example.test",
        moving_date=timezone.localdate(),
    )
    for reference, pk in [(other.reference, intent.pk), (quote.reference, 2**63)]:
        url = f"/staff/{reference}/notifications/{pk}/"
        assert (
            client.post(url, {"action": "resend", "confirm": "yes"}).status_code == 404
        )
    intent.refresh_from_db()
    assert intent.state == State.SUBMITTED and intent.attempt_count == 1
