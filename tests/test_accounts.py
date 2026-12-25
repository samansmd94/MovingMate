import pytest
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.models import Group, Permission
from django.db import IntegrityError, connection, transaction

pytestmark = pytest.mark.django_db

PASSWORD = "a-test-passphrase-for-foundation"


def test_user_creation_and_authentication():
    users = get_user_model().objects
    user = users.create_user(
        "Ｍanager.One", email="staff@example.test", password=PASSWORD
    )

    user.refresh_from_db()
    assert user.username == "manager.one"
    assert user.email == "staff@example.test"
    assert user.password != PASSWORD
    assert user.check_password(PASSWORD)
    assert authenticate(username="MANAGER.ONE", password=PASSWORD) == user
    assert authenticate(username="manager.one", password="incorrect") is None
    assert user.is_active
    assert not user.is_staff


def test_ordinary_save_normalizes_username():
    user = get_user_model().objects.create_user("initial")
    user.username = "Updated.Name"
    user.save(update_fields=["username"])
    user.refresh_from_db()
    assert user.username == "updated.name"


def test_postgresql_enforces_unique_canonical_username():
    assert connection.vendor == "postgresql"
    assert 170000 <= connection.pg_version < 180000
    user_model = get_user_model()
    user_model.objects.create_user("manager")
    with pytest.raises(IntegrityError), transaction.atomic():
        user_model.objects.create_user("MANAGER")
    with pytest.raises(IntegrityError), transaction.atomic():
        user_model.objects.bulk_create([user_model(username="MANAGER", password="!")])


def test_group_permissions_and_staff_flags_are_preserved():
    users = get_user_model().objects
    user = users.create_user("staff", is_staff=True)
    founders = Group.objects.create(name="Test staff")
    founders.permissions.add(
        Permission.objects.get(content_type__app_label="accounts", codename="view_user")
    )
    user.groups.add(founders)
    user = users.get(pk=user.pk)

    assert user.is_staff
    assert not user.is_superuser
    assert user.has_perm("accounts.view_user")
    assert not user.has_perm("accounts.delete_user")
    assert users.create_superuser("maintenance", password=PASSWORD).is_superuser

    user.is_active = False
    user.set_password(PASSWORD)
    user.save()
    assert authenticate(username=user.username, password=PASSWORD) is None
