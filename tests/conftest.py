from uuid import uuid4

import pytest
from django.core.cache import cache

from apps.accounts.mfa import authenticator
from apps.accounts.models import StaffFactor


@pytest.fixture(autouse=True)
def isolate_quote_limits(settings):
    # Each test has a different counter namespace, even when the peer is loopback.
    settings.QUOTE_LIMIT_NAMESPACE = uuid4().hex


@pytest.fixture
def staff_login(client, django_user_model):
    cache.clear()

    def login(user=None):
        password = "test-only-staff-password"
        if user is None:
            user = django_user_model.objects.create_user(
                "staff", password=password, is_staff=True
            )
        assert (
            client.post(
                "/staff/login/", {"username": user.username, "password": password}
            ).url
            == "/staff/verify/"
        )
        assert client.get("/staff/verify/").status_code == 200
        factor = StaffFactor.objects.get(user=user)
        response = client.post("/staff/verify/", {"code": authenticator(factor).now()})
        assert response.status_code == 200
        return response

    return login
