import re
from datetime import timedelta

import pytest
from django.db import IntegrityError, transaction
from django.test import Client
from django.urls import Resolver404, resolve
from django.utils import timezone

from apps.quotes.forms import QuoteForm
from apps.quotes.models import QuoteRequest


def test_public_routes(client):
    page = client.get("/en/")
    assert page.status_code == 200
    for anchor in ("services", "areas", "process", "faq"):
        assert f'id="{anchor}"'.encode() in page.content
        if anchor == "process":
            assert f'href="/en/#{anchor}"'.encode() in page.content
    for path in ("services", "service-areas", "faq"):
        assert f'href="/en/{path}/"'.encode() in page.content
    assert b'href="/en/quote/"' in page.content
    assert client.get("/en/quote/").status_code == 200
    assert client.post("/quote/", {}).context["form"].errors
    assert client.get("/en/quote/received/").url == "/en/quote/"
    assert Client(enforce_csrf_checks=True).post("/quote/").status_code == 403


@pytest.mark.django_db
def test_quote_confirmation(client):
    response = client.post(
        "/quote/",
        {
            "submission_key": client.get("/en/quote/").context["submission_key"],
            "full_name": "Demo Customer",
            "email": "demo@example.test",
            "phone": "604-555-0100",
            "moving_date": (timezone.localdate() + timedelta(days=14)).isoformat(),
            "acknowledge": "on",
        },
        follow=True,
    )
    lead = QuoteRequest.objects.get()
    assert response.status_code == 200
    assert lead.customer_reference.encode() in response.content
    assert lead.status == "NEW"
    assert Client().get("/en/quote/received/").url == "/en/quote/"


@pytest.mark.django_db
def test_staff_workflow(client, django_user_model):
    client.post(
        "/quote/",
        {
            "submission_key": client.get("/en/quote/").context["submission_key"],
            "full_name": "Demo Customer",
            "email": "demo@example.test",
            "phone": "604-555-0100",
            "moving_date": (timezone.localdate() + timedelta(days=14)).isoformat(),
            "acknowledge": "on",
        },
    )
    lead = QuoteRequest.objects.get()
    path = f"/staff/{lead.reference}/"
    for url in ("/staff/", path):
        assert client.get(url).url.startswith("/staff/login/")
    assert client.post(path, {"status": "CONTACTED"}).status_code == 302
    client.force_login(django_user_model.objects.create_user("viewer"))
    assert client.get("/staff/").status_code == 403
    assert client.post(path, {"status": "CONTACTED"}).status_code == 403
    client.logout()
    password = "test-only-staff-password"
    django_user_model.objects.create_user("staff", password=password, is_staff=True)
    response = client.post(
        "/staff/login/", {"username": "staff", "password": password}, follow=True
    )
    assert response.status_code == 200
    assert b"Demo Customer" in response.content
    assert lead.customer_reference.encode() in response.content
    assert lead.customer_reference.encode() in client.get(path).content
    assert response.context["counts"]["new"] == 1
    assert b"demo@example.test" in client.get(path).content
    assert client.post(path, {"status": "CONTACTED"}).status_code == 302
    lead.refresh_from_db()
    assert lead.status == "CONTACTED" and lead.contacted_at
    assert client.get("/staff/?status=CONTACTED").context["counts"]["contacted"] == 1
    assert client.post("/staff/logout/").status_code == 302
    assert client.get(path).status_code == 302


def test_production_routes_exclude_demo():
    for path in ("/staff/", "/staff/login/", "/quote/"):
        with pytest.raises(Resolver404):
            resolve(path, urlconf="config.urls")


@pytest.mark.django_db
def test_short_reference_collision(monkeypatch):
    fields = {
        "full_name": "Demo Customer",
        "phone": "+16045550142",
        "email": "demo@example.test",
        "moving_date": timezone.localdate(),
    }
    first = QuoteRequest.objects.create(**fields)
    assert re.fullmatch(r"MM-[A-HJ-NP-Z2-9]{8}", first.customer_reference)
    second = QuoteRequest.objects.create(
        customer_reference=first.customer_reference, **fields
    )
    assert second.customer_reference != first.customer_reference
    monkeypatch.setattr(
        "apps.quotes.models.generate_customer_reference",
        lambda: first.customer_reference,
    )
    with pytest.raises(IntegrityError), transaction.atomic():
        QuoteRequest.objects.create(
            customer_reference=first.customer_reference, **fields
        )
    with pytest.raises(IntegrityError), transaction.atomic():
        QuoteRequest.objects.create(reference=first.reference, **fields)
    assert QuoteRequest.objects.count() == 2


@pytest.mark.parametrize(
    ("phone", "expected"),
    [
        ("604-555-0142", "+16045550142"),
        ("(604) 555-0142", "+16045550142"),
        ("+1 604 555 0142", "+16045550142"),
        ("212-555-0142", "+12125550142"),
        ("604-555-014", None),
        ("1234567890", None),
        ("0000000000", None),
        ("alphabetic", None),
    ],
)
def test_phone_validation(phone, expected):
    form = QuoteForm(
        {
            "full_name": "Demo Customer",
            "phone": phone,
            "email": "demo@example.test",
            "moving_date": timezone.localdate().isoformat(),
            "acknowledge": "on",
        }
    )
    if expected:
        assert form.is_valid()
        assert form.cleaned_data["phone"] == expected
    else:
        assert not form.is_valid()
        assert set(form.errors) == {"phone"}
        assert form["full_name"].value() == "Demo Customer"
