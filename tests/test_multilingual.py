import gettext
import json
import re
import subprocess
from datetime import timedelta
from pathlib import Path

import pytest
from django.test import Client
from django.utils import timezone
from django.utils.translation import gettext as translate
from django.utils.translation import override, to_locale

from apps.core import publication
from apps.quotes.models import QuoteRequest

LANGUAGES = ("en", "fa", "pa", "zh-hans")


@pytest.mark.parametrize("code", LANGUAGES)
def test_public_pages(client, code):
    client.cookies["django_language"] = "pa"
    for path in ("", "quote/"):
        page = client.get(f"/{code}/{path}")
        assert page.status_code == 200
        assert page["Content-Language"] == code
        direction = "rtl" if code == "fa" else "ltr"
        assert f'lang="{code}" dir="{direction}"'.encode() in page.content
        assert f'href="/{code}/quote/"'.encode() in page.content
        assert b"language-menu" in page.content
    with override(code):
        assert translate("Phone").encode() in page.content
    home = client.get(f"/{code}/").content
    assert home.count(b'class="chapter"') == 6
    assert (
        b'data-replay="Replay"' in home
        if code == "en"
        else b'data-replay="Replay"' not in home
    )
    assert client.get(f"/{code}/quote/received/").url == f"/{code}/quote/"
    assert client.get(f"/{code}/staff/").status_code == 404
    assert client.get("/staff/login/")["Content-Language"] == "en"
    assert client.get("/health/").status_code == 200


def test_preferences_and_redirects(client):
    assert client.get("/", HTTP_ACCEPT_LANGUAGE="fa").url == "/en/"
    assert b"language-dialog" in client.get("/en/").content
    assert b"language-dialog" in client.get("/en/").content
    response = client.post("/language/", {"language": "fa", "page": "home"})
    cookie = response.cookies["django_language"]
    assert cookie["max-age"] == 365 * 86400 and cookie["httponly"]
    assert client.get("/").url == "/fa/"
    assert b"language-dialog" not in client.get("/en/").content
    assert (
        client.get("/quote/?ref=demo&next=https://example.test").url
        == "/fa/quote/?ref=demo"
    )
    assert client.get("/quote/received/").url == "/fa/quote/received/"
    assert client.get("/fr/").status_code == 404
    assert (
        client.post(
            "/language/", {"language": "fa", "page": "//example.test"}
        ).status_code
        == 400
    )
    assert (
        client.post("/language/", {"language": "fr", "page": "home"}).status_code == 400
    )
    assert Client(enforce_csrf_checks=True).post("/language/").status_code == 403
    assert client.post("/language/", {"dismiss": "1", "page": "home"}).url == "/en/"


@pytest.mark.parametrize("code", LANGUAGES)
def test_fresh_home_and_dismissal(client, code):
    url = f"/{code}/"
    page = client.get(url)
    assert b"language-dialog" in page.content
    assert f'value="{code}" checked'.encode() in page.content
    response = client.post(
        "/language/",
        {"page": "home", "current": code, "language": "pa", "dismiss": "1"},
    )
    assert response.url == url
    assert response.cookies["django_language"]["max-age"] == 365 * 86400
    assert client.get("/").url == url
    assert b"language-dialog" not in client.get(url).content
    client.cookies.clear()
    assert b"language-dialog" in client.get(url).content


@pytest.mark.django_db
@pytest.mark.parametrize("code", LANGUAGES)
def test_quote_switch_and_submit(code):
    client = Client(enforce_csrf_checks=True)
    path = f"/{code}/quote/"
    page = client.get(path)
    token = page.cookies["csrftoken"].value
    data = {
        "full_name": "Fictional Customer",
        "email": "fictional@example.test",
        "phone": "(604) 555-0142",
        "moving_date": (timezone.localdate() + timedelta(days=14)).isoformat(),
        "pickup_address": "Sample Street",
        "dropoff_address": "Example Road",
        "moving_details": "Two boxes",
        "acknowledge": "on",
        "csrfmiddlewaretoken": token,
        "submission_key": page.context["submission_key"],
    }
    switched = client.post(path, {**data, "language": code})
    assert switched.status_code == 200 and not QuoteRequest.objects.exists()
    assert "Location" not in switched and "sessionid" not in switched.cookies
    assert "no-store" in switched["Cache-Control"]
    for field in (
        "full_name",
        "email",
        "phone",
        "moving_date",
        "pickup_address",
        "dropoff_address",
        "moving_details",
    ):
        assert data[field].encode() in switched.content
    assert b"checked" in switched.content
    invalid = client.post(path, {**data, "phone": "invalid"})
    assert invalid.context["form"].errors["phone"]
    if code != "en":
        assert b"Enter a valid phone number." not in invalid.content
    assert not QuoteRequest.objects.exists()
    response = client.post(path, data)
    assert response.url == path + "received/"
    quote = QuoteRequest.objects.get()
    assert quote.submission_language == code and quote.phone == "+16045550142"
    assert quote.customer_reference.encode() in client.get(response.url).content
    assert (
        quote.customer_reference.encode() in client.get("/en/quote/received/").content
    )
    assert Client().get(response.url).url == path
    for saved in LANGUAGES:
        if saved == code:
            continue
        client.cookies["django_language"] = saved
        for url in (f"/{code}/", path, response.url):
            page = client.get(url)
            assert page.status_code == 200 and page["Content-Language"] == code
            assert f'lang="{code}"'.encode() in page.content
            assert b"language-dialog" not in page.content
        assert quote.customer_reference.encode() in page.content
        assert client.get("/").url == f"/{saved}/"
        assert client.get("/quote/received/").url == f"/{saved}/quote/received/"
        assert Client().get(response.url).url == path


def test_production_publication_gate(client, settings, tmp_path):
    settings.ALLOW_TRANSLATION_DRAFTS = False
    root = tmp_path / "locale"
    catalog = root / "fa/LC_MESSAGES/django.mo"
    catalog.parent.mkdir(parents=True)
    catalog.write_bytes(
        (settings.LOCALE_PATHS[0] / "fa/LC_MESSAGES/django.mo").read_bytes()
    )
    settings.LOCALE_PATHS = [root]
    reviews = root / "reviews.json"
    reviews.write_text("{}")
    assert publication.review_state("fa", "home") == "draft"
    assert b'hreflang="fa"' not in client.get("/en/").content
    assert b'href="/en/quote/"' in client.get("/fa/quote/").content
    assert b'lang="en"' in client.get("/fa/").content
    sources = [
        settings.BASE_DIR / path
        for path in publication.SHARED + publication.SOURCES["home"]
    ]
    record = {
        "reviewer": "test fixture",
        "approved_at": "2026-01-01",
        "source": publication.revision(sources),
        "catalog": publication.revision([catalog]),
    }
    reviews.write_text(json.dumps({"fa": {"home": record}}))
    assert publication.review_state("fa", "home") == "approved"
    assert b'hreflang="fa"' in client.get("/en/").content
    assert b'rel="canonical"' in client.get("/fa/").content
    record["source"] = "old"
    reviews.write_text(json.dumps({"fa": {"home": record}}))
    assert publication.review_state("fa", "home") == "stale"
    assert b"Continue in English" in client.get("/fa/").content
    assert publication.review_state("pa", "home") == "missing"


def test_catalogs(settings, tmp_path):
    keys = None
    for code in LANGUAGES[1:]:
        po = settings.LOCALE_PATHS[0] / to_locale(code) / "LC_MESSAGES/django.po"
        mo = tmp_path / f"{code}.mo"
        subprocess.run(["msgfmt", "--check", "-o", mo, po], check=True)
        assert mo.read_bytes() == po.with_suffix(".mo").read_bytes()
        with mo.open("rb") as stream:
            catalog = gettext.GNUTranslations(stream)
        messages = {k[0] if isinstance(k, tuple) else k for k in catalog._catalog if k}
        assert len(messages) >= 278
        assert keys is None or keys == messages
        keys = messages
        for key, value in catalog._catalog.items():
            source = key[0] if isinstance(key, tuple) else key
            if source:
                placeholders = r"%\(\w+\)[sd]"
                assert sorted(re.findall(placeholders, source)) == sorted(
                    re.findall(placeholders, value)
                )
        for count in (1, 2):
            message = catalog.ngettext(
                "Use at most %(limit_value)d character.",
                "Use at most %(limit_value)d characters.",
                count,
            )
            assert str(count) in message % {"limit_value": count}
        if code == "fa":
            assert catalog.gettext("Get a free quote") == "دریافت استیمیت رایگان"
            assert catalog.gettext("Request a quote") == "درخواست استیمیت"
            for source in messages:
                translated = catalog.gettext(source)
                assert "قیمت رایگان" not in translated
                if "quote" in source.lower():
                    assert "استیمیت" in translated
    for folder in ("apps", "config", "templates", "frontend"):
        for path in Path(folder).rglob("*"):
            if path.suffix in {".js", ".html", ".py"}:
                assert not re.search(
                    r"[\u0600-\u06ff\u0a00-\u0a7f\u4e00-\u9fff]", path.read_text()
                ), path
