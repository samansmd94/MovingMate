from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from datetime import timedelta
from io import BytesIO, StringIO
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

import pytest
from django.core import signing
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.db import DatabaseError, connections
from django.test import Client
from django.utils import timezone
from PIL import Image

from apps.notifications.models import NotificationIntent
from apps.quotes import storage, submission
from apps.quotes.forms import QuoteForm
from apps.quotes.models import QuoteAttachment, QuoteRequest, Submission
from apps.quotes.photos import check_sizes, decode


def data():
    return dict(
        full_name="  نور  ",
        phone="604-555-0142",
        email="Case@EXAMPLE.TEST",
        moving_date=timezone.localdate().isoformat(),
        acknowledge="on",
    )


def image(fmt="PNG", name="sample.png", **kwargs):
    out = BytesIO()
    Image.new("RGB", (20, 10), "green").save(out, fmt, **kwargs)
    return SimpleUploadedFile(name, out.getvalue(), "application/octet-stream")


def payload(client):
    return {
        **data(),
        "submission_key": client.get("/en/quote/").context["submission_key"],
    }


@pytest.mark.django_db
def test_staff_quote_priority_and_contacted_chronology(client, django_user_model):
    client.force_login(django_user_model.objects.create_user("staff", is_staff=True))
    now = timezone.now()
    fields = data()
    del fields["acknowledge"]

    def earlier_quote(days, status):
        submitted = now - timedelta(days=days)
        with patch("django.utils.timezone.now", return_value=submitted):
            return QuoteRequest.objects.create(
                **fields,
                status=status,
                contacted_at=submitted
                if status == QuoteRequest.Status.CONTACTED
                else None,
            )

    oldest = earlier_quote(4, QuoteRequest.Status.NEW)
    tied = earlier_quote(3, QuoteRequest.Status.NEW)
    newer = earlier_quote(3, QuoteRequest.Status.NEW)
    contacted = earlier_quote(2, QuoteRequest.Status.CONTACTED)
    latest_contacted = earlier_quote(1, QuoteRequest.Status.CONTACTED)
    assert (
        client.post("/en/quote/", {**payload(client), "photos": image()}).status_code
        == 302
    )
    latest = QuoteRequest.objects.get(attachments__isnull=False)

    def check_list(expected, query=""):
        response = client.get("/staff/" + query)
        assert response.status_code == 200
        assert list(response.context["leads"]) == expected
        html = response.content.decode()
        positions = [html.index(lead.customer_reference) for lead in expected]
        assert positions == sorted(positions)
        return response.context["leads"]

    new_group = [newer, tied, oldest]
    contacted_group = [latest_contacted, contacted]
    leads = check_list([latest, *new_group, *contacted_group])
    assert [lead.photo_count for lead in leads] == [1, 0, 0, 0, 0, 0]
    detail = f"/staff/{latest.reference}/"
    assert b"Download photo 1" in client.get(detail).content
    assert (
        client.post(detail, {"status": QuoteRequest.Status.CONTACTED}).status_code
        == 302
    )
    latest.refresh_from_db()
    assert latest.status == QuoteRequest.Status.CONTACTED and latest.contacted_at
    check_list([*new_group, latest, *contacted_group])
    check_list(new_group, "?status=NEW")
    check_list([latest, *contacted_group], "?status=CONTACTED")

    # Contacting an older submission today must not move it ahead of newer ones.
    submitted = tied.created_at
    assert (
        client.post(
            f"/staff/{tied.reference}/", {"status": QuoteRequest.Status.CONTACTED}
        ).status_code
        == 302
    )
    tied.refresh_from_db()
    assert tied.created_at == submitted
    check_list([newer, oldest, latest, *contacted_group, tied])


def test_form_boundaries():
    form = QuoteForm(data())
    assert form.is_valid()
    assert form.cleaned_data["full_name"] == "نور"
    assert form.cleaned_data["email"] == "Case@example.test"
    for field in ("full_name", "phone", "email", "moving_date", "acknowledge"):
        assert field in QuoteForm({**data(), field: ""}).errors
    for field, limit in (
        ("full_name", 150),
        ("pickup_address", 300),
        ("dropoff_address", 300),
        ("moving_details", 2000),
    ):
        assert QuoteForm({**data(), field: "字" * limit}).is_valid()
        assert field in QuoteForm({**data(), field: "字" * (limit + 1)}).errors
    assert "full_name" in QuoteForm({**data(), "full_name": "a\x01b"}).errors
    assert "email" in QuoteForm({**data(), "email": "no-at"}).errors
    assert (
        "moving_date"
        in QuoteForm(
            {**data(), "moving_date": timezone.localdate() - timedelta(days=1)}
        ).errors
    )


@pytest.mark.parametrize("fmt", ["PNG", "WEBP", "JPEG"])
def test_sanitized_photo(fmt, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "private"
    exif = Image.Exif()
    exif[274] = 6
    exif[271] = "Example"
    upload = image(fmt, "../../example.pdf", exif=exif)
    with ExitStack() as stack:
        photo = decode(upload, stack)
        key = uuid4()
        storage.store(key, photo)
        path = settings.MEDIA_ROOT / storage.filename(key)
        assert path.stat().st_mode & 0o777 == 0o600
        assert settings.MEDIA_ROOT.stat().st_mode & 0o777 == 0o700
        with storage.open_photo(key) as stream, Image.open(stream) as result:
            assert result.format == "JPEG" and result.size == (10, 20)
            assert not result.getexif()
        photo.content.seek(0)
        with pytest.raises(FileExistsError):
            storage.store(key, photo)
        storage.remove(key)
        assert not path.exists()


def test_sizes_and_bad_data():
    file = SimpleNamespace(size=5_000_000)
    check_sizes([file] * 10)
    for files in (
        [file] * 11,
        [SimpleNamespace(size=5_000_001)],
        [SimpleNamespace(size=0)],
    ):
        with pytest.raises(ValidationError):
            check_sizes(files)
    animation = image(
        "WEBP", save_all=True, append_images=[Image.new("RGB", (20, 10), "red")]
    )
    for upload in [
        animation,
        image("GIF"),
        *[
            SimpleUploadedFile("x.png", body)
            for body in (b"<svg/>", b"%PDF", b"MZ", image().read()[:30])
        ],
    ]:
        with ExitStack() as stack, pytest.raises(ValidationError):
            decode(upload, stack)


def test_dimensions_and_storage_escape(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "private"
    with ExitStack() as stack, pytest.raises(ValidationError):
        decode(SimpleUploadedFile("large.png", large_png()), stack)
    with pytest.raises(ValueError):
        storage.open_photo("../secret")
    key = uuid4()
    with storage.directory():
        (settings.MEDIA_ROOT / storage.filename(key)).symlink_to(tmp_path / "secret")
    with pytest.raises(OSError):
        storage.open_photo(key)


def large_png():
    out = BytesIO()
    Image.new("1", (8200, 1)).save(out, "PNG")
    return out.getvalue()


@pytest.mark.parametrize("code", ["en", "fa", "pa", "zh-hans"])
def test_switch_and_invalid_upload(client, code):
    path = f"/{code}/quote/"
    values = payload(client)
    switched = client.post(path, {**values, "language": code, "photos": image()})
    assert switched.status_code == 200 and switched.context["reselect"]
    assert switched.context["submission_key"] == values["submission_key"]
    assert "نور".encode() in switched.content
    invalid = client.post(
        path, {**values, "photos": SimpleUploadedFile("a.jpg", b"fake")}
    )
    assert invalid.status_code == 400 and invalid.context["form"].non_field_errors()
    assert (
        invalid.context["reselect"]
        and invalid.context["submission_key"] == values["submission_key"]
    )
    assert (
        client.post(
            path, {**values, "photos": [image() for _ in range(11)]}
        ).status_code
        == 413
    )


def test_key_scope_and_limits(client, settings):
    values = payload(client)
    assert Client().post("/en/quote/", values).status_code == 409
    assert (
        client.post("/en/quote/", {**values, "submission_key": "fake"}).status_code
        == 409
    )
    with pytest.raises(signing.BadSignature):
        submission.verify_key(values["submission_key"], "different")
    assert (
        client.post(
            "/en/quote/", {"photos": image()}, CONTENT_LENGTH="51000001"
        ).status_code
        == 413
    )
    assert (
        Client(enforce_csrf_checks=True)
        .post("/en/quote/", {"photos": image()})
        .status_code
        == 403
    )
    settings.QUOTE_PHOTOS_ENABLED = False
    assert b'name="photos"' not in client.get("/en/quote/").content
    assert client.post("/en/quote/", {"photos": image()}).status_code == 415
    with pytest.raises(ValueError):
        submission.submit({}, [image()], "en", "a" * 64)


@pytest.mark.django_db(transaction=True)
def test_retry_and_conflict(client, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "private"
    values = payload(client)

    def post(**extra):
        return client.post(
            "/en/quote/", {**values, "photos": [image(), image("JPEG")], **extra}
        )

    assert post().status_code == 302
    lead = QuoteRequest.objects.get()
    assert lead.notice_version == "demo-v2" and lead.acknowledged_at
    assert set(lead.intents.values_list("kind", flat=True)) == {"customer", "staff"}
    assert lead.attachments.count() == 2
    assert post(phone="+1 604 555 0142").status_code == 302
    assert post(moving_details="A change").status_code == 409
    assert post(photos=[image("JPEG"), image()]).status_code == 409
    assert QuoteRequest.objects.count() == Submission.objects.count() == 1
    assert (
        NotificationIntent.objects.count() == 2
        and len(list(settings.MEDIA_ROOT.iterdir())) == 2
    )
    assert lead.customer_reference.encode() in client.get("/en/quote/received/").content
    assert client.post("/en/quote/", payload(client)).status_code == 302
    assert QuoteRequest.objects.count() == 2


@pytest.mark.django_db(transaction=True)
def test_concurrent_replay():
    def worker(_):
        try:
            values = data()
            values.pop("acknowledge")
            return submission.submit(values, [], "en", "f" * 64).pk
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert len(set(pool.map(worker, range(2)))) == 1
    assert QuoteRequest.objects.count() == Submission.objects.count() == 1
    assert NotificationIntent.objects.count() == 2


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("stage", ["storage", "intent", "attachment"])
def test_compensation(client, settings, tmp_path, monkeypatch, stage):
    settings.MEDIA_ROOT = tmp_path / "private"

    def fail(*args, **kwargs):
        raise OSError if stage == "storage" else DatabaseError

    if stage == "storage":
        monkeypatch.setattr(storage, "store", fail)
    elif stage == "attachment":
        monkeypatch.setattr(QuoteAttachment, "save", fail)
    else:
        monkeypatch.setattr(NotificationIntent, "enqueue", fail)
    response = client.post("/en/quote/", {**payload(client), "photos": image()})
    assert response.status_code == 503
    for model in (QuoteRequest, Submission, QuoteAttachment, NotificationIntent):
        assert not model.objects.exists()
    assert not list(settings.MEDIA_ROOT.glob("*.jpg"))


@pytest.mark.django_db(transaction=True)
def test_staff_and_lifecycle(client, settings, tmp_path, django_user_model):
    settings.MEDIA_ROOT = tmp_path / "private"
    settings.PHOTO_RETENTION_DAYS = 20
    client.post("/en/quote/", {**payload(client), "photos": image()})
    item = QuoteAttachment.objects.get()
    assert item.expires_at.date() == (timezone.now() + timedelta(days=20)).date()
    path = f"/staff/{item.quote.reference}/photos/{item.pk}/"
    assert client.get(path).status_code == 302
    client.force_login(django_user_model.objects.create_user("viewer"))
    assert client.get(path).status_code == 403
    client.force_login(django_user_model.objects.create_user("staff", is_staff=True))
    assert (
        client.get(path.replace(str(item.quote.reference), str(uuid4()))).status_code
        == 404
    )
    response = client.get(path)
    assert response.status_code == 200 and response["Content-Type"] == "image/jpeg"
    assert (
        "no-store" in response["Cache-Control"]
        and "attachment" in response["Content-Disposition"]
    )
    response.close()
    assert (
        client.get(f"/private-media/{storage.filename(item.storage_key)}").status_code
        == 404
    )
    QuoteAttachment.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
    assert client.get(path).status_code == 404
    storage.remove(item.storage_key)
    QuoteAttachment.objects.update(expires_at=timezone.now() + timedelta(days=1))
    assert client.get(path).status_code == 404
    orphan = settings.MEDIA_ROOT / storage.filename(uuid4())
    orphan.touch()
    import os

    os.utime(orphan, (1, 1))
    result = StringIO()
    call_command("reconcile_photos", stdout=result)
    assert "Missing: 1. Orphans: 1." in result.getvalue() and orphan.exists()
    call_command("reconcile_photos", "--apply")
    assert not orphan.exists() and QuoteAttachment.objects.exists()


def test_retention_and_expiry(settings, monkeypatch):
    from datetime import datetime
    from zoneinfo import ZoneInfo

    from django.core.signing import TimestampSigner

    lead = QuoteRequest(
        created_at=datetime(2024, 2, 29, 12, tzinfo=ZoneInfo("America/Vancouver"))
    )
    assert lead.retention_deadline.date().isoformat() == "2025-02-28"
    settings.QUOTE_RETENTION_MONTHS = 1
    assert lead.retention_deadline.date().isoformat() == "2024-03-29"
    token = submission.issue_key("scope")
    monkeypatch.setattr(TimestampSigner, "timestamp", lambda self: "1")
    expired = submission.issue_key("scope")
    assert submission.verify_key(token, "scope")
    with pytest.raises(signing.SignatureExpired):
        submission.verify_key(expired, "scope")


def test_partial_storage_failure(settings, tmp_path, monkeypatch):
    settings.MEDIA_ROOT = tmp_path / "private"

    def fail(source, destination):
        destination.write(b"partial")
        raise OSError

    monkeypatch.setattr(storage.shutil, "copyfileobj", fail)
    with ExitStack() as stack, pytest.raises(OSError):
        storage.store(uuid4(), decode(image(), stack))
    assert not list(settings.MEDIA_ROOT.iterdir())


@pytest.mark.django_db(transaction=True)
def test_maximum_selection_and_atomic_rejection(client, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "private"
    values = payload(client)
    files = [image() for _ in range(9)]
    bad = client.post(
        "/en/quote/",
        {**values, "photos": [*files, SimpleUploadedFile("bad.jpg", b"invalid")]},
    )
    assert bad.status_code == 400
    assert not QuoteRequest.objects.exists() and not list(
        settings.MEDIA_ROOT.glob("*.jpg")
    )
    files = [image() for _ in range(10)]
    assert client.post("/en/quote/", {**values, "photos": files}).status_code == 302
    assert QuoteAttachment.objects.count() == 10
    assert len(list(settings.MEDIA_ROOT.glob("*.jpg"))) == 10


@pytest.mark.django_db(transaction=True)
def test_reconciliation_excludes_active_writes(settings, tmp_path):
    from django.core.management.base import CommandError
    from django.db import connection, transaction

    settings.MEDIA_ROOT = tmp_path / "private"

    def attempt():
        try:
            with pytest.raises(CommandError, match="in progress"):
                call_command("reconcile_photos", "--apply")
        finally:
            connections.close_all()

    with transaction.atomic(), connection.cursor() as cursor:
        cursor.execute(
            "SELECT pg_advisory_xact_lock_shared(%s)", [submission.STORAGE_LOCK]
        )
        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(attempt).result()
