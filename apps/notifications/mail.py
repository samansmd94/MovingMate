"""Render only the details needed for each recipient. No public provider is configured."""

from urllib.parse import urlsplit

from django.conf import settings
from django.core.mail import EmailMultiAlternatives, get_connection
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone, translation
from django.utils.translation import gettext as _

from .models import NotificationIntent


def dashboard_link():
    origin = settings.STAFF_ORIGIN
    try:
        parsed = urlsplit(origin)
        port = parsed.port
    except ValueError:
        return ""
    if port is not None and not 1 <= port <= 65535:
        return ""
    if (
        parsed.scheme == "http"
        and parsed.hostname in {"127.0.0.1", "localhost"}
        or (parsed.scheme == "https" and parsed.hostname == "staff.example.test")
    ):
        if (
            not parsed.username
            and not parsed.query
            and not parsed.fragment
            and parsed.path in {"", "/"}
        ):
            return origin.rstrip("/") + reverse("dashboard")
    return ""


def approved_contact():
    if settings.CMS_ENABLED:
        from apps.content.models import Revision
        from apps.core.company import contact_links

        company = Revision.objects.filter(
            entry__kind="company",
            state="published",
            language="en",
            reviewer__isnull=False,
        ).first()
        if company:
            return " · ".join(
                label
                for label, url in contact_links(company.payload)
                if url.startswith(("tel:", "mailto:"))
            )
    return settings.COMPANY_CONTACT


def message(intent):
    quote = intent.quote
    customer = intent.kind == NotificationIntent.Kind.CUSTOMER
    language = quote.submission_language if customer else "en"
    recipient = quote.email if customer else settings.STAFF_RECIPIENT
    with translation.override(language):
        context = {
            "name": quote.full_name,
            "reference": quote.customer_reference,
            "moving_date": quote.moving_date,
            "language": language,
            "rtl": language == "fa",
            "contact": approved_contact() if customer else "",
        }
        if customer:
            subject = _("MoveMate received your estimate request")
            template = "customer"
        else:
            subject = "MoveMate · New estimate request"
            template = "company"
            context.update(
                phone=quote.phone,
                submitted=timezone.localtime(quote.created_at),
                locale=quote.submission_language,
                dashboard=dashboard_link(),
            )
        mail = EmailMultiAlternatives(
            subject,
            render_to_string(f"notifications/{template}.txt", context),
            "movemate@example.test",
            [recipient],
            headers={
                "Message-ID": f"<{intent.pk}.{intent.delivery_id}@movemate.example.test>"
            },
        )
        mail.attach_alternative(
            render_to_string(f"notifications/{template}.html", context), "text/html"
        )
        return mail


def deliver(intent):
    if (
        intent.channel == "test"
        and settings.NOTIFICATION_CHANNEL == "test"
        and settings.EMAIL_BACKEND == "django.core.mail.backends.locmem.EmailBackend"
    ):
        return message(intent).send()
    if (
        intent.channel != "capture"
        or settings.SETTINGS_MODULE != "config.settings.development"
        or settings.EMAIL_HOST not in {"mailpit", "127.0.0.1"}
        or settings.EMAIL_PORT != 1025
        or not settings.STAFF_RECIPIENT.endswith("@example.test")
        or not intent.quote.email.lower().endswith("@example.test")
    ):
        raise ValueError("Local capture configuration required")
    connection = get_connection(
        "django.core.mail.backends.smtp.EmailBackend",
        host=settings.EMAIL_HOST,
        port=1025,
        timeout=5,
        username="",
        password="",
        use_tls=False,
        use_ssl=False,
    )
    return connection.send_messages([message(intent)])
