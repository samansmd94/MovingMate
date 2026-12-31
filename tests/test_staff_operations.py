from datetime import timedelta
from os import getenv
from time import sleep
from unittest.mock import patch
from uuid import uuid4

import pytest
from django.core.cache import cache
from django.core.cache.backends.redis import RedisCache
from django.test import Client
from django.utils import timezone
from django.utils.crypto import salted_hmac
from redis import Redis
from redis.exceptions import ConnectionError

from apps.accounts import views
from apps.accounts.mfa import authenticator
from apps.accounts.models import AuditEvent, StaffFactor
from apps.dashboard.models import QuoteNote
from apps.quotes.models import QuoteRequest

pytestmark = pytest.mark.django_db
PASSWORD = "test-only-staff-password"


@pytest.fixture(autouse=True)
def clear_limits():
    cache.clear()


def login(client):
    return client.post("/staff/login/", {"username": "staff", "password": PASSWORD})


def test_authentication_and_recovery(client, django_user_model, staff_login):
    user = django_user_model.objects.create_user(
        "staff", is_staff=True, password=PASSWORD
    )
    assert (
        client.post(
            "/staff/login/", {"username": "staff", "password": "bad"}
        ).status_code
        == 200
    )
    assert not client.session.get("pending_staff")
    assert login(client).url == "/staff/verify/"
    assert client.get("/staff/").url.startswith("/staff/login/")
    page = client.get("/staff/verify/")
    key = page.context["setup_key"]
    assert "no-store" in page["Cache-Control"]
    factor = StaffFactor.objects.get(user=user)
    assert key.encode() not in bytes(factor.encrypted_secret)
    assert client.post("/staff/verify/", {"code": "wrong"}).context["error"]
    code = authenticator(factor).now()
    enrolled = client.post("/staff/verify/", {"code": code})
    recovery = enrolled.context["codes"][0]
    assert len(enrolled.context["codes"]) == 8
    assert not factor.codes.filter(digest=recovery).exists()
    assert client.get("/staff/").status_code == 200
    client.post("/staff/logout/")
    login(client)
    assert client.post("/staff/verify/", {"code": code}).context["error"]
    assert client.post("/staff/verify/", {"code": recovery}).url == "/staff/"
    client.post("/staff/logout/")
    login(client)
    assert client.post("/staff/verify/", {"code": recovery}).context["error"]
    assert AuditEvent.objects.filter(action="recovery_used").count() == 1


def test_unauthorized_and_timeout(client, django_user_model, staff_login):
    user = django_user_model.objects.create_user(
        "staff", is_staff=True, password=PASSWORD
    )
    for url in (
        "/staff/",
        "/staff/export/",
        "/staff/audit/",
        f"/staff/{uuid4()}/photos/{uuid4()}/",
    ):
        client.force_login(user)
        assert client.get(url).url == "/staff/login/"
    staff_login(user)
    session = client.session
    session["last_active"] -= 3600
    session.save()
    assert client.get("/staff/").url == "/staff/login/"
    assert client.get("/staff/not-a-uuid/").status_code == 404
    assert Client(enforce_csrf_checks=True).post("/staff/login/").status_code == 403
    assert Client(enforce_csrf_checks=True).post("/staff/export/").status_code == 403


def test_rate_limiter_and_unavailable_cache(client):
    for _ in range(8):
        assert login(client).status_code == 200
    assert login(client).status_code == 429
    with patch("apps.accounts.views.cache.add", side_effect=ConnectionError):
        assert login(client).status_code == 503


def test_operations(client, staff_login, settings, django_assert_max_num_queries):
    staff_login()
    settings.STAFF_PAGE_SIZE = 2
    base = {
        "phone": "+16045550142",
        "email": "sample@example.test",
        "moving_date": timezone.localdate(),
    }
    for name in ("=1+2", "Sample", "Demo", "مثال", "Example"):
        QuoteRequest.objects.create(full_name=name, **base)
    quote = QuoteRequest.objects.get(full_name="=1+2")
    with django_assert_max_num_queries(10):
        page = client.get("/staff/")
    assert page.context["page"].paginator.num_pages == 3
    assert len(page.context["leads"]) == 2
    assert client.post("/staff/", {"page": 3}).context["leads"][0] == quote
    assert (
        client.post("/staff/", {"q": quote.customer_reference}).context["leads"][0]
        == quote
    )
    assert client.post("/staff/", {"q": "مثال"}).context["leads"][0].full_name == "مثال"
    assert not client.post(
        "/staff/", {"end": timezone.localdate() - timedelta(days=1)}
    ).context["leads"]
    assert client.post("/staff/export/").status_code == 400
    response = client.post("/staff/export/", {"status": "NEW"})
    assert "no-store" in response["Cache-Control"]
    assert (
        "مثال" in response.content.decode()
        and b"'=1+2" in response.content
        and b"'+16045550142" in response.content
    )
    detail = f"/staff/{quote.reference}/"
    assert (
        client.post(detail + "notes/", {"body": "<script>demo</script>"}).status_code
        == 302
    )
    assert QuoteNote.objects.count() == 1
    assert b"&lt;script&gt;" in client.get(detail).content
    assert client.post(detail, {"status": "CONTACTED"}).status_code == 302
    assert (
        AuditEvent.objects.filter(
            action__in=["status_contacted", "note_added", "quote_export"]
        ).count()
        == 3
    )
    assert b"note_added" in client.get("/staff/audit/").content


def test_mfa_and_approval_boundaries(client, django_user_model, staff_login, settings):
    user = django_user_model.objects.create_user(
        "staff", password=PASSWORD, is_staff=True
    )
    assert (
        client.post(
            "/staff/login/",
            {
                "username": "staff",
                "password": PASSWORD,
                "next": "https://example.test/",
            },
        ).url
        == "/staff/verify/"
    )
    key = settings.STAFF_MFA_KEY
    settings.STAFF_MFA_KEY = ""
    assert client.get("/staff/verify/").status_code == 503
    settings.STAFF_MFA_KEY = key
    staff_login(user)
    for url in (
        "/staff/export/",
        "/staff/audit/",
        f"/staff/{uuid4()}/notes/",
        f"/staff/{uuid4()}/notifications/1/",
    ):
        assert Client().post(url).status_code == 302
    csrf = Client(enforce_csrf_checks=True)
    csrf.cookies.update(client.cookies)
    assert csrf.post("/staff/export/", {"status": "NEW"}).status_code == 403
    assert csrf.post(f"/staff/{uuid4()}/notes/").status_code == 403
    assert csrf.post(f"/staff/{uuid4()}/notifications/1/").status_code == 403
    assert client.get("/staff/?q=example").status_code == 400
    session = client.session
    session["verified_at"] -= settings.STAFF_SESSION_SECONDS
    session.save()
    assert client.get("/staff/").url == "/staff/login/"


def test_mfa_rate_limit(client, django_user_model):
    django_user_model.objects.create_user("staff", password=PASSWORD, is_staff=True)
    login(client)
    for _ in range(8):
        assert client.post("/staff/verify/", {"code": "bad"}).status_code == 200
    assert client.post("/staff/verify/", {"code": "bad"}).status_code == 429


def test_shared_redis_limits(monkeypatch, django_user_model):
    url = getenv("MOVEMATE_TEST_REDIS_URL")
    if not url:
        pytest.skip("Set MOVEMATE_TEST_REDIS_URL for the live Redis check.")
    assert url in {"redis://127.0.0.1:56379/0", "redis://redis:6379/0"}
    prefix = f"movemate-test-{uuid4().hex}"
    config = {
        "KEY_PREFIX": prefix,
        "OPTIONS": {"socket_timeout": 2, "socket_connect_timeout": 2},
    }
    backends = [RedisCache(url, config) for _ in range(2)]
    clients = [Client(), Client()]
    username = f"synthetic-{uuid4().hex}"
    peer = "192.0.2.10"

    def post(index, address=peer, name=username, mfa=False):
        monkeypatch.setattr(views, "cache", backends[index])
        path = "/staff/verify/" if mfa else "/staff/login/"
        data = {"code": "invalid"} if mfa else {"username": name, "password": "invalid"}
        return clients[index].post(path, data, REMOTE_ADDR=address).status_code

    def key(value):
        return backends[0].make_key(
            "staff:" + salted_hmac("staff.rate", value).hexdigest()
        )

    with Redis.from_url(url, socket_timeout=2, socket_connect_timeout=2) as redis:
        for i in range(8):
            assert post(i % 2) == 200
        account_key = key("password:" + username)
        peer_key = key("password:peer:" + peer)
        for counter in (account_key, peer_key):
            assert redis.get(counter) == b"8"
            assert 290 <= redis.ttl(counter) <= 300
            assert username not in counter and peer not in counter
        assert post(0) == 429
        assert post(1, "192.0.2.11") == 429
        assert post(0, name="different") == 429
        assert post(1, "192.0.2.12", "different") == 200
        # Accelerate expiry only for this run's two synthetic counters.
        for counter in (account_key, peer_key):
            assert redis.expire(counter, 1)
        sleep(1.05)
        assert post(1) == 200
        assert redis.get(account_key) == b"1"

        django_user_model.objects.create_user(
            username, password=PASSWORD, is_staff=True
        )
        for client in clients:
            response = client.post(
                "/staff/login/",
                {"username": username, "password": PASSWORD},
                REMOTE_ADDR=peer,
            )
            assert response.url == "/staff/verify/"
        for i in range(8):
            assert post(i % 2, mfa=True) == 200
        assert post(0, mfa=True) == 429
        assert post(1, "192.0.2.13", mfa=True) == 429
        assert post(0) == 200
        assert redis.get(account_key) == b"4"
        with patch.object(backends[1], "add", side_effect=ConnectionError):
            assert post(1) == 503
            assert post(1, mfa=True) == 503
