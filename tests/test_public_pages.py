import pytest
from django.test import Client
from django.urls import reverse
from django.utils.translation import override

from apps.core.localization import page_url
from apps.core.pages import CITY_LIST, SERVICES_LIST

LANGUAGES = ("en", "fa", "pa", "zh-hans")


@pytest.mark.parametrize("code", LANGUAGES)
def test_directories_and_details(client, code):
    home = client.get(f"/{code}/")
    assert home.status_code == 200
    for route, detail, entries in (
        ("services", "service", SERVICES_LIST),
        ("areas", "city", CITY_LIST),
    ):
        assert len(entries) == 7
        with override(code):
            overview = reverse(route)
            directory = client.get(overview)
            assert directory.status_code == 200
            assert directory.content.count(b"<h1>") == 1
            assert b"three.module" not in directory.content
            assert f'href="{overview}"'.encode() in home.content
            for entry in entries:
                url = reverse(detail, args=[entry.slug])
                assert f'href="{url}"'.encode() in home.content
                assert f'href="{url}"'.encode() in directory.content
                page = client.get(url)
                assert page.status_code == 200
                assert page.context["page"] == entry
                assert str(entry.body[0]).encode() in page.content
                if detail == "service":
                    assert page.content.count(b"<details>") == 1
                    for message in page.context["guide"]:
                        assert str(message).encode() in page.content
                assert f'href="{overview}"'.encode() in page.content
                assert f'href="/{code}/quote/"'.encode() in page.content
                assert b"three.module" not in page.content
                assert page.content.count(b"<h1>") == 1
                assert page["Content-Language"] == code
                assert (
                    "noindex" in page["X-Robots-Tag"]
                    if code != "en"
                    else b'rel="canonical"' in page.content
                )
            assert client.get(overview + "unknown/").status_code == 404


def test_language_switch_and_fallback(client, settings):
    for page in (
        "service_residential-moving",
        "city_north-vancouver",
        "areas",
        "services",
    ):
        with override("pa"):
            url = page_url(page)
        response = client.post("/language/", {"language": "pa", "page": page})
        assert response.url == url
        assert client.get(url).status_code == 200
        settings.ALLOW_TRANSLATION_DRAFTS = False
        fallback = client.get(url)
        assert b"Continue in English" in fallback.content
        assert url.replace("/pa/", "/en/").encode() in fallback.content
        assert b"hreflang" not in fallback.content
        settings.ALLOW_TRANSLATION_DRAFTS = True
    assert (
        client.post(
            "/language/", {"language": "fa", "page": "city_//example.org"}
        ).status_code
        == 400
    )
    assert (
        Client(enforce_csrf_checks=True)
        .post("/language/", {"language": "fa", "page": "areas"})
        .status_code
        == 403
    )


@pytest.mark.parametrize("code", LANGUAGES)
def test_business_pages(client, code):
    for name in ("about", "contact", "pricing", "reviews"):
        url = f"/{code}/{name}/"
        page = client.get(url)
        assert page.status_code == 200 and page["Content-Language"] == code
        assert f'href="/{code}/quote/"'.encode() in page.content
        assert b"tel:" not in page.content and b"mailto:" not in page.content
        assert b"CAD " not in page.content and b"<blockquote>" not in page.content
        assert b"three.module" not in page.content
        assert url.encode() in client.get(f"/{code}/").content
        if name == "contact":
            assert b"America/Vancouver" in page.content
        if name == "about":
            assert ("۲۰" if code == "fa" else "20").encode() in page.content


def test_contact_configuration(client, monkeypatch):
    from apps.core import company

    monkeypatch.setitem(company.CONTACT, "phone", "+16045550142")
    monkeypatch.setitem(company.CONTACT, "email", "demo@example.test")
    monkeypatch.setitem(company.CONTACT, "instagram", "javascript:alert(1)")
    monkeypatch.setitem(company.CONTACT, "facebook", "https://facebook.com/example")
    page = client.get("/en/contact/")
    assert b"tel:+16045550142" in page.content
    assert b"mailto:demo@example.test" in page.content
    assert b"facebook.com/example" in page.content
    assert b"javascript:" not in page.content


@pytest.mark.parametrize("code", LANGUAGES)
def test_faq_and_checklist(client, code):
    faq = client.get(f"/{code}/faq/")
    checklist = client.get(f"/{code}/moving-checklist/")
    assert faq.status_code == checklist.status_code == 200
    assert faq.content.count(b"<details>") == 8
    assert f'href="/{code}/moving-checklist/"'.encode() in faq.content
    assert checklist.content.count(b'type="checkbox"') == 12
    assert b"data-print" in checklist.content
    assert b"three.module" not in checklist.content
    assert client.post(f"/{code}/moving-checklist/").status_code == 405


@pytest.mark.parametrize("code", LANGUAGES)
def test_legal_and_blog(client, code):
    for name in ("privacy", "terms", "blog"):
        page = client.get(f"/{code}/{name}/")
        assert page.status_code == 200 and "noindex" in page["X-Robots-Tag"]
        assert b"hreflang" not in page.content
        assert b"three.module" not in page.content
    assert client.get(f"/{code}/blog/unpublished/").status_code == 404


def test_errors_are_safe_and_database_independent(client):
    from django.test import RequestFactory

    from apps.core.errors import error_page

    request = RequestFactory().get("/fa/example/?private=hidden-value")
    request.LANGUAGE_CODE = "fa"
    for status in (400, 403, 404, 500):
        response = error_page(request, status)
        assert response.status_code == status
        assert b'lang="fa" dir="rtl"' in response.content
        assert b"hidden-value" not in response.content
        assert b"noindex" in response.content
        assert b"three.module" not in response.content
    assert client.get("/en/blog/unknown/").status_code == 404
    assert Client(enforce_csrf_checks=True).post("/en/quote/").status_code == 403


@pytest.mark.parametrize("code", LANGUAGES)
def test_all_website_links_and_localized_destinations(client, code):
    from html.parser import HTMLParser

    from apps.core.pages import PAGES

    class Links(HTMLParser):
        def __init__(self):
            super().__init__()
            self.urls = set()

        def handle_starttag(self, tag, attrs):
            if tag == "a":
                url = dict(attrs)["href"]
                if url.startswith("/"):
                    self.urls.add(url.split("#")[0])

    urls = set()
    links = Links()
    for name in ("home", "quote", *PAGES):
        with override(code):
            url = page_url(name)
            urls.add(url)
            page = client.get(url)
            assert page.status_code == 200
            assert page.content.count(b"<h1>") == 1
            assert b'<meta name="description" content="' in page.content
            if name != "home":
                assert b"three.module" not in page.content
            links.feed(page.content.decode())
            if name in PAGES:
                assert (
                    client.post("/language/", {"language": code, "page": name}).url
                    == url
                )
    assert len(urls) == 27
    assert links.urls == urls


@pytest.mark.parametrize("code", LANGUAGES)
def test_editorial_metadata_and_homepage(client, code):
    import re

    from apps.core.localization import INDEXABLE
    from apps.core.pages import PAGES

    seen = set()
    for name in ("home", "quote", *PAGES):
        with override(code):
            url = page_url(name)
        response = client.get(url + "?ref=sample")
        body = response.content
        title = re.search(rb"<title>(.*?)</title>", body).group(1)
        assert title and title not in seen
        seen.add(title)
        assert re.search(rb'<meta name="description" content="[^"]+"', body)
        assert b"application/ld+json" not in body
        if name in INDEXABLE and code == "en":
            assert f'rel="canonical" href="http://testserver{url}"'.encode() in body
            assert b'hreflang="x-default"' in body
        else:
            assert b'rel="canonical"' not in body and b"hreflang=" not in body
        if name == "home":
            assert (
                b'class="move-plan"' in body
                and b"Moving Days with MoveMate" not in body
            )
            assert b"<video" not in body and b"Sample reviewer" not in body
        if name == "blog":
            assert b"vancouver-moving-checklist" not in body
    for slug in (
        "vancouver-moving-checklist",
        "vancouver-moving-costs",
        "packing-fragile-items",
        "apartment-condo-moving",
        "long-distance-preparation",
    ):
        assert client.get(f"/{code}/blog/{slug}/").status_code == 404
        assert (
            client.post(
                "/language/", {"language": code, "page": f"article_{slug}"}
            ).status_code
            == 400
        )


@pytest.mark.parametrize("code", LANGUAGES)
def test_local_features_and_publication_boundaries(client, settings, code):
    from apps.core.editorial import DRAFTS

    settings.DEBUG = True
    response = client.get(f"/{code}/")
    assert "noindex" in response["X-Robots-Tag"]
    home = response.content
    assert b'rel="canonical"' not in home and b"hreflang=" not in home
    assert home.count(b'class="stars"') == home.count(b'class="video-slot"') == 3
    assert b"<video " not in home and b"disabled" in home
    assert home.count(b"<nav aria-label=") >= 4
    listing = client.get(f"/{code}/blog/")
    assert "noindex" in listing["X-Robots-Tag"]
    assert len(DRAFTS) == 5
    for i, item in enumerate(DRAFTS):
        path = f"/{code}/blog/{item.slug}/"
        assert path.encode() in listing.content
        assert (path.encode() in home) == (i < 3)
        page = client.get(path)
        assert page.status_code == 200 and "noindex" in page["X-Robots-Tag"]
        assert (
            b"hreflang=" not in page.content and b'rel="canonical"' not in page.content
        )
        direction = "rtl" if code == "fa" else "ltr"
        assert (
            f'class="reading" lang="{code}" dir="{direction}"'.encode() in page.content
        )
        assert b"English only" not in page.content
        assert f'href="/{code}/quote/"'.encode() in page.content
        for target in LANGUAGES:
            switched = client.post(
                "/language/", {"language": target, "page": f"article_{item.slug}"}
            )
            assert switched.url == f"/{target}/blog/{item.slug}/"
        assert page.content.count(b"<h2>") >= 4
        assert client.get(path, REMOTE_ADDR="192.0.2.1").status_code == 404
    assert client.get(f"/{code}/blog/unknown/").status_code == 404
    for item in CITY_LIST:
        city = client.get(f"/{code}/service-areas/{item.slug}/")
        assert city.content.count(b"<details>") >= 3
    for urlconf, ip in (
        ("config.demo_urls", "192.0.2.1"),
        ("config.external_demo_urls", "127.0.0.1"),
    ):
        settings.ROOT_URLCONF = urlconf
        public = client.get(f"/{code}/", REMOTE_ADDR=ip).content
        assert b'class="stars"' not in public and b'class="video-slot"' not in public
        assert b"vancouver-moving-checklist" not in public
        for item in DRAFTS:
            assert (
                client.get(f"/{code}/blog/{item.slug}/", REMOTE_ADDR=ip).status_code
                == 404
            )


def test_compose_bridge_requires_explicit_development_opt_in(client, settings):
    settings.DEBUG = True
    settings.ALLOWED_HOSTS = ["localhost"]
    path = "/en/blog/vancouver-moving-checklist/"
    bridge = {"HTTP_HOST": "localhost:8000", "REMOTE_ADDR": "172.20.0.1"}
    assert client.get(path, **bridge).status_code == 404
    settings.COMPOSE_PREVIEWS = True
    assert client.get(path, **bridge).status_code == 200
    assert (
        client.get(path, HTTP_HOST="localhost", REMOTE_ADDR="8.8.8.8").status_code
        == 404
    )
    assert (
        client.get(path, HTTP_HOST="localhost", REMOTE_ADDR="192.0.2.1").status_code
        == 404
    )
    settings.DEBUG = False
    assert client.get(path, **bridge).status_code == 404
    settings.DEBUG = True
    settings.ROOT_URLCONF = "config.external_demo_urls"
    assert client.get(path, **bridge).status_code == 404


@pytest.mark.parametrize("code", LANGUAGES)
def test_review_homepage_and_editorial_bodies(client, settings, code):
    import re

    from django.utils.translation import gettext

    from apps.core.editorial import DRAFTS

    settings.DEBUG = True
    home = client.get(f"/{code}/").content.decode()
    assert "page-section editorial split" not in home
    for token in (
        "journey",
        "carousel",
        "about",
        "move-plan",
        "reviews",
        "videos",
        "areas",
        "article-grid",
        "faq",
        "closing",
        "footer-grid",
    ):
        assert token in home
    for heading in (
        "What kind of move are you planning?",
        "Choose where you need a hand",
    ):
        assert heading not in home
    with override(code):
        for entry in DRAFTS:
            path = f"/{code}/blog/{entry.slug}/"
            response = client.get(path)
            assert response.status_code == 200
            body = response.content.decode()
            assert str(entry.title) in body
            assert client.get(path, REMOTE_ADDR="192.0.2.1").status_code == 404
            assert gettext("This article is available in English only.") not in body
            article = body.split('<article class="reading"')[1].split("</article>")[0]
            assert len(re.findall(r'href="[^"]+"', article)) == 3
            for link in re.findall(r'href="([^"]+)"', article):
                assert link.startswith(f"/{code}/")
                assert client.get(link).status_code == 200
            source = (
                (settings.BASE_DIR / "docs" / "editorial" / f"{entry.slug}.md")
                .read_text()
                .strip()
                .split("\n\n")[2:]
            )
            locale, blocks = entry.reading(code)
            assert locale == code
            assert [kind for kind, _ in blocks] == [
                "heading"
                if p.startswith("## ")
                else "list"
                if p.startswith("- ")
                else "text"
                for p in source
            ]
            if code != "en":
                assert source[0] not in article
                assert re.search(
                    {
                        "fa": r"[\u0600-\u06ff]",
                        "pa": r"[\u0a00-\u0a7f]",
                        "zh-hans": r"[\u4e00-\u9fff]",
                    }[code],
                    article,
                )
            if code == "fa" and entry.slug == "vancouver-moving-costs":
                assert "استیمیت رایگان" in article


def test_editorial_safety_and_missing_language(client, settings, tmp_path):
    from dataclasses import replace

    from apps.core.editorial import DRAFTS

    settings.DEBUG = True
    item = DRAFTS[0]
    with pytest.raises(ValueError):
        replace(item, slug="../secret").reading("en")
    with pytest.raises(ValueError):
        item.reading("../../")
    for path in (
        "/en/blog/../",
        "/en/blog/%2e%2e/",
        "/en/blog/BRIEFS/",
        "/fr/blog/vancouver-moving-checklist/",
    ):
        assert client.get(path).status_code == 404
    settings.ROOT_URLCONF = "config.urls"
    assert client.get("/en/blog/vancouver-moving-checklist/").status_code == 404
    settings.ROOT_URLCONF = "config.demo_urls"
    settings.BASE_DIR = tmp_path
    folder = tmp_path / "docs" / "editorial"
    folder.mkdir(parents=True)
    (folder / f"{item.slug}.md").write_text(
        "# Title\n\nNote\n\n<script>alert(1)</script> [Unsafe](javascript:alert(1))"
    )
    response = client.get("/fa/blog/vancouver-moving-checklist/")
    assert response.status_code == 200
    assert b'class="reading" lang="en" dir="ltr"' in response.content
    assert (
        b"&lt;script&gt;" in response.content
        and b'href="javascript:' not in response.content
    )
    with override("fa"):
        from django.utils.translation import gettext

        assert (
            gettext("This article is available in English only.").encode()
            in response.content
        )
