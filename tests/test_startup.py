from io import StringIO
from stat import S_IMODE

import pytest
from cryptography.fernet import Fernet
from django.conf import settings as django_settings
from django.core.management import call_command
from django.core.management.base import CommandError

from apps.content.models import Entry, Revision
from scripts.setup_local import setup


def test_setup_creates_private_credentials_once(tmp_path):
    path = tmp_path / ".env"
    assert setup(path)
    assert S_IMODE(path.stat().st_mode) == 0o600
    values = dict(line.split("=", 1) for line in path.read_text().splitlines())
    Fernet(values["MOVEMATE_MFA_KEY"])
    assert values["MOVEMATE_CAPTURE"] == "1"
    assert len({values[key] for key in values if key.endswith("_PASSWORD")}) == 3
    original = path.read_bytes()
    assert not setup(path)
    assert path.read_bytes() == original


def test_bootstrap_requires_development(settings):
    settings.CMS_ENABLED = True
    with pytest.raises(CommandError, match="Local development"):
        call_command("bootstrap_local")


@pytest.mark.django_db(transaction=True)
def test_bootstrap_preserves_edits_and_drafts(settings, monkeypatch):
    settings.CMS_ENABLED = True
    monkeypatch.setattr(
        django_settings, "SETTINGS_MODULE", "config.settings.development"
    )
    output = StringIO()
    call_command("bootstrap_local", stdout=output, verbosity=0)
    entry = Entry.objects.get(slug="about")
    revision = entry.revisions.get(language="en")
    revision.payload["title"] = "Existing editorial change"
    revision.save(update_fields=["payload"])
    before = list(Revision.objects.values().order_by("pk"))
    call_command("bootstrap_local", stdout=output, verbosity=0)
    assert output.getvalue().splitlines() == [
        "Imported 45 entries.",
        "Imported 0 entries.",
    ]
    assert list(Revision.objects.values().order_by("pk")) == before
    assert Revision.objects.filter(entry__kind="article", state="draft").count() == 20
    assert (
        not Revision.objects.exclude(language="en").filter(state="published").exists()
    )


@pytest.mark.django_db
def test_homepage_uses_one_asset_version(settings, client):
    settings.CMS_ENABLED = True
    settings.ASSET_VERSION = "0123456789abcdef"
    html = client.get("/en/").content.decode()
    for path in (
        "css/foundation.css",
        "motion/start.js",
        "motion/navigation.js",
        "motion/chat.js",
    ):
        assert f'/static/{path}?v={settings.ASSET_VERSION}"' in html
    assert html.count('class="chapter"') == 6
