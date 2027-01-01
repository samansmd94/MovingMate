import pytest

from apps.content.importer import import_content
from apps.content.models import Entry, Revision

pytestmark = pytest.mark.django_db


@pytest.fixture
def site(settings):
    settings.CMS_ENABLED = True
    settings.DEBUG = True
    assert import_content() == 45


def test_import_and_pages(site, client):
    assert import_content() == 0
    assert Revision.objects.count() == 180
    assert Revision.objects.filter(entry__kind="article", state="draft").count() == 20
    assert not Revision.objects.filter(reviewer__isnull=False).exists()
    for locale in ("en", "fa", "pa", "zh-hans"):
        for path in (
            "",
            "about/",
            "faq/",
            "moving-checklist/",
            "services/residential-moving/",
            "service-areas/vancouver/",
            "blog/vancouver-moving-costs/",
        ):
            assert client.get(f"/{locale}/{path}").status_code == 200
    assert (
        client.get(
            "/en/blog/vancouver-moving-costs/", REMOTE_ADDR="192.0.2.1"
        ).status_code
        == 404
    )
    assert Entry.objects.count() == 45


def test_publication_and_staleness(site, client, staff_login):
    entry = Entry.objects.get(slug="about")
    edit = f"/staff/content/{entry.pk}/en/"
    assert client.get(edit).status_code == 302
    staff_login()
    original = entry.revisions.get(language="en")
    assert client.get(edit).status_code == 200
    data = {
        **original.payload,
        "previous": original.pk,
        "summary": "Revised company introduction",
    }
    assert client.post(edit, data).status_code == 302
    rev = entry.revisions.first()
    assert b"Revised company" not in client.get("/en/about/").content
    assert b"Revised company" in client.get(f"/staff/revisions/{rev.pk}/").content
    assert client.post(edit, data).status_code == 200
    url = f"/staff/revisions/{rev.pk}/change/"
    assert client.post(url, {"action": "publish", "confirm": "yes"}).status_code == 409
    for action in ("review", "approve", "publish"):
        assert client.post(url, {"action": action, "confirm": "yes"}).status_code == 302
    assert b"Revised company" in client.get("/en/about/").content
    assert entry.revisions.filter(state="stale").count() == 3
    assert b"/en/about/" in client.get("/fa/about/").content
    assert client.post(url, {"action": "unpublish"}).status_code == 302
    assert client.get("/en/about/").status_code == 404


def test_reject_unsafe_and_invalid():
    from apps.content.forms import Editor

    for body in (
        "<script>alert(1)</script>",
        "[bad](https://example.test/)",
        "[bad](../../file)",
    ):
        form = Editor(
            "article",
            dict(
                title="Example",
                summary="Guide",
                category="Moves",
                body=body,
                service="packing-services",
                city="vancouver",
            ),
        )
        assert "body" in form.errors
    assert "high" in Editor("pricing", {"low": "100", "high": "50"}).errors


@pytest.mark.parametrize("scenario", ["success", "timeout", "failure", "malformed"])
def test_ai_jobs(site, client, staff_login, settings, scenario):
    from uuid import uuid4

    from apps.content.ai import process
    from apps.content.models import Job

    settings.EDITORIAL_MOCK_ENABLED = True
    staff_login()
    data = dict(
        identity=uuid4(),
        topic="Packing first",
        audience="Renters",
        service="packing-services",
        city="vancouver",
        language="en",
        tone="friendly",
        length=200,
        scenario=scenario,
    )
    assert client.post("/staff/ai/", data).status_code == 302
    assert client.post("/staff/ai/", data).status_code == 302
    job = Job.objects.get()
    process(job.pk)
    job.refresh_from_db()
    if scenario == "malformed":
        assert job.failure == "invalid_or_stale" and job.result is None
        assert client.post(f"/staff/ai/{job.pk}/retry/").status_code == 409
        assert not Entry.objects.filter(
            kind="article", slug__startswith="packing-first-"
        ).exists()
        return
    if scenario != "success":
        assert job.state == "failed"
        assert client.post(f"/staff/ai/{job.pk}/retry/").status_code == 302
        process(job.pk)
        job.refresh_from_db()
    assert job.state == "complete" and job.result.state == "draft"
    assert client.get(f"/en/blog/{job.result.entry.slug}/").status_code == 404


def test_ai_translation_stale(site, client, staff_login, settings):
    from uuid import uuid4

    from apps.content.ai import process
    from apps.content.models import Job

    settings.EDITORIAL_MOCK_ENABLED = True
    staff_login()
    entry = Entry.objects.get(slug="about")
    source = entry.revisions.get(language="en")
    url = f"/staff/revisions/{source.pk}/translate/"
    assert (
        client.post(url, {"identity": uuid4(), "target": ["pa", "fa"]}).status_code
        == 302
    )
    for job in Job.objects.all():
        if job.inputs["language"] == "fa":
            old = entry.revisions.get(language="fa")
            data = dict(old.payload, previous=old.pk, source=source.pk, title="Edited")
            assert (
                client.post(f"/staff/content/{entry.pk}/fa/", data).status_code == 302
            )
        process(job.pk)
        job.refresh_from_db()
        if job.inputs["language"] == "fa":
            assert job.state == "failed"
        else:
            assert job.result.state == "draft" and job.result.source == source


def test_article_publication_and_media(site, client, staff_login):
    from io import BytesIO

    from django.core.files.uploadedfile import SimpleUploadedFile
    from PIL import Image

    from apps.content.models import Media

    staff_login()
    image = BytesIO()
    Image.new("RGB", (20, 20)).save(image, "PNG")
    upload = {
        "image": SimpleUploadedFile("example.png", image.getvalue()),
        "alt": "A box",
        "consent": "on",
    }
    assert client.post("/staff/media/", upload).status_code == 302
    asset = Media.objects.get()
    path = f"/editorial/image/{asset.key}/"
    assert client.get(path).status_code == 404
    assert (
        client.post(f"/staff/media/{asset.pk}/approve/", {"confirm": "yes"}).status_code
        == 302
    )
    assert client.get(path).status_code == 404
    assert (
        client.post(
            "/staff/content/", {"kind": "article", "slug": "moving-tips"}
        ).status_code
        == 302
    )
    entry = Entry.objects.get(slug="moving-tips")
    url = f"/staff/content/{entry.pk}/en/"
    fields = dict(
        title="A moving guide",
        summary="Fictional tips",
        body="## Boxes\n\n[Pricing](/pricing/)",
        category="Moving",
        service="packing-services",
        city="vancouver",
        media=str(asset.key),
    )
    assert client.post(url, fields).status_code == 302
    revision = entry.revisions.first()
    for action in ("review", "approve", "publish"):
        assert (
            client.post(
                f"/staff/revisions/{revision.pk}/change/",
                {"action": action, "confirm": "yes"},
            ).status_code
            == 302
        )
    assert client.get(path)["Content-Type"] == "image/jpeg"
    response = client.get("/en/blog/moving-tips/")
    assert response.status_code == 200 and b"/en/pricing/" in response.content
    assert b"Continue in English" in client.get("/fa/blog/moving-tips/").content
    assert (
        client.post(
            f"/staff/revisions/{revision.pk}/change/", {"action": "archive"}
        ).status_code
        == 302
    )
    assert client.get(path).status_code == 404
    assert client.get("/en/blog/moving-tips/").status_code == 404


def test_ai_disabled(site, client, staff_login):
    from uuid import uuid4

    from apps.content.models import Job

    staff_login()
    response = client.post(
        "/staff/ai/",
        dict(
            identity=uuid4(),
            topic="Moving",
            audience="Renters",
            service="packing-services",
            city="vancouver",
            language="en",
            tone="friendly",
            length=200,
            scenario="success",
        ),
    )
    assert (
        response.status_code == 200
        and response.context["form"].errors
        and not Job.objects.exists()
    )


@pytest.mark.django_db(transaction=True)
def test_live_editorial_worker(settings, client, staff_login, monkeypatch):
    from os import getenv
    from time import monotonic, sleep
    from uuid import uuid4

    from celery.contrib.testing.worker import start_worker

    from apps.content.ai import process
    from apps.content.models import Job
    from config.celery import app

    url = getenv("MOVEMATE_TEST_REDIS_URL")
    if not url:
        pytest.skip("Set MOVEMATE_TEST_REDIS_URL for a live worker.")
    assert url in {"redis://127.0.0.1:56379/0", "redis://redis:6379/0"}
    settings.CMS_ENABLED = True
    settings.EDITORIAL_MOCK_ENABLED = True
    settings.EDITORIAL_QUEUE = "editorial-test-" + uuid4().hex
    monkeypatch.setitem(app.conf, "broker_url", url)
    monkeypatch.setitem(app.conf, "worker_enable_remote_control", False)
    app.loader.import_default_modules()
    assert process.app is app and process.name == "content.generate"
    assert app.tasks[process.name].app is app
    assert app.conf.broker_url == url and not app.conf.task_always_eager
    assert app.conf.task_serializer == "json"
    assert app.connection_for_write().transport.driver_type == "redis"
    staff_login()
    import_content()
    data = dict(
        identity=uuid4(),
        topic="Packing guide",
        audience="Renters",
        service="packing-services",
        city="vancouver",
        language="en",
        tone="friendly",
        length=200,
        scenario="failure",
    )

    def wait_for_jobs():
        deadline = monotonic() + 10
        while monotonic() < deadline:
            if not Job.objects.filter(state__in=["queued", "running"]).exists():
                return
            sleep(0.1)
        pytest.fail("Worker did not complete the jobs.")

    with start_worker(app, perform_ping_check=False, queues=[settings.EDITORIAL_QUEUE]):
        assert client.post("/staff/ai/", data).status_code == 302
        assert client.post("/staff/ai/", data).status_code == 302
        wait_for_jobs()
        job = Job.objects.get()
        assert job.failure == "provider_failure" and job.result_id is None
        assert client.post(f"/staff/ai/{job.pk}/retry/").status_code == 302
        wait_for_jobs()
        job.refresh_from_db()
        assert job.state == "complete" and job.result.state == "draft"
        assert b"Edit draft" in client.get("/staff/ai/").content
        assert (
            client.get(f"/staff/content/{job.result.entry_id}/en/").status_code == 200
        )
        source = Entry.objects.get(slug="about").revisions.get(language="en")
        url = f"/staff/revisions/{source.pk}/translate/"
        assert (
            client.post(url, {"identity": uuid4(), "target": ["fa", "pa"]}).status_code
            == 302
        )
        wait_for_jobs()
        assert (
            Job.objects.filter(
                source=source, state="complete", result__state="draft"
            ).count()
            == 2
        )
        assert not Job.objects.filter(result__reviewer__isnull=False).exists()
        assert job.result.entry.revisions.count() == 1
        assert (
            client.post(
                f"/staff/revisions/{job.result.pk}/change/",
                {"action": "publish", "confirm": "yes"},
            ).status_code
            == 409
        )
        assert client.get(f"/en/blog/{job.result.entry.slug}/").status_code == 404
        assert {j.result.language for j in Job.objects.filter(source=source)} == {
            "fa",
            "pa",
        }


def test_dispatch_failure_is_recoverable(
    site, client, staff_login, settings, monkeypatch
):
    from uuid import uuid4

    from kombu.exceptions import OperationalError

    from apps.content.ai import process
    from apps.content.models import Job

    settings.EDITORIAL_MOCK_ENABLED = True
    staff_login()
    calls = []

    def unavailable(**kwargs):
        calls.append(kwargs["args"])
        raise OperationalError("private details")

    monkeypatch.setattr(process, "apply_async", unavailable)
    data = dict(
        identity=uuid4(),
        topic="Moving",
        audience="Renters",
        service="packing-services",
        city="vancouver",
        language="en",
        tone="friendly",
        length=200,
        scenario="success",
    )
    from django.test import TestCase

    with TestCase.captureOnCommitCallbacks(execute=True):
        client.post("/staff/ai/", data)
        client.post("/staff/ai/", data)
    job = Job.objects.get()
    assert calls == [[job.pk]]
    assert job.failure == "broker_unavailable" and job.state == "failed"
    assert b"private details" not in client.get("/staff/ai/").content
    for _ in range(3):
        with TestCase.captureOnCommitCallbacks(execute=True):
            assert client.post(f"/staff/ai/{job.pk}/retry/").status_code == 302
    assert client.post(f"/staff/ai/{job.pk}/retry/").status_code == 409
    assert len(calls) == 4


def test_editorial_management_and_namespaces(site, client, staff_login):
    from apps.content.workflow import save, transition

    staff_login()
    from apps.accounts.models import User

    user = User.objects.get(is_staff=True)
    for path in (
        "/staff/content/",
        "/staff/ai/",
        "/staff/media/",
        "/staff/conversations/",
    ):
        assert client.get(path).status_code == 200
    for kind, slug, url, field in (
        ("home", "home", "/en/", "headline"),
        ("company", "company", "/en/contact/", "hours"),
        ("service", "packing-services", "/en/services/packing-services/", "heading"),
        ("city", "vancouver", "/en/service-areas/vancouver/", "heading"),
        ("faq", "faq-0-0", "/en/faq/", "title"),
        ("checklist", "stage-0", "/en/moving-checklist/", "title"),
    ):
        entry = Entry.objects.get(kind=kind, slug=slug)
        original = entry.revisions.get(language="en")
        revision = save(
            entry,
            "en",
            dict(original.payload, **{field: f"Example revision {kind}"}),
            user,
            original.pk,
        )
        assert f"Example revision {kind}".encode() not in client.get(url).content
        for action in ("review", "approve", "publish"):
            transition(revision, action, user)
        assert f"Example revision {kind}".encode() in client.get(url).content
    knowledge = Entry.objects.create(kind="knowledge", slug="home")
    assert knowledge.key != "home"
    assert client.get("/en/").status_code == 200


def test_translation_review(site, client, staff_login):
    staff_login()
    entry = Entry.objects.get(slug="about")
    original = entry.revisions.get(language="en")
    translated = entry.revisions.get(language="fa")
    path = f"/staff/content/{entry.pk}/fa/"
    assert b"English source" in client.get(path).content
    data = {
        **translated.payload,
        "title": "Test translation",
        "source": original.pk,
        "previous": translated.pk,
    }
    assert client.post(path, data).status_code == 302
    revision = entry.revisions.first()
    for action in ("review", "approve", "publish"):
        assert (
            client.post(
                f"/staff/revisions/{revision.pk}/change/",
                {"action": action, "confirm": "yes"},
            ).status_code
            == 302
        )
    assert b"Test translation" in client.get("/fa/about/").content
    revision.refresh_from_db()
    assert (
        revision.reviewer_id
        and revision.approved_at
        and revision.source_id == original.pk
    )
