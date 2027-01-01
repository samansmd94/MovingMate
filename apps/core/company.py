"""Owner-managed business information. Empty values stay out of public pages."""

import re
from urllib.parse import urlsplit

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.utils.translation import gettext_lazy as _

HOURS = _("Daily, 7 AM – 7 PM Pacific")
COVERAGE = _("Metro Vancouver · BC · Alberta")
CONTACT = {"phone": "", "email": "", "instagram": "", "facebook": "", "whatsapp": ""}
ESTIMATES_CAD = ()


def contact_links(details=None):
    details = details or CONTACT
    phone = details["phone"]
    if re.fullmatch(r"\+1[2-9][0-9]{9}", phone):
        yield phone, f"tel:{phone}"
    email = details["email"]
    if email and not re.search(r"[?&#%\s]", email):
        try:
            validate_email(email)
        except ValidationError:
            pass
        else:
            yield email, f"mailto:{email}"
    for label, domain in (
        ("Instagram", "instagram.com"),
        ("Facebook", "facebook.com"),
        ("WhatsApp", "wa.me"),
    ):
        url = details[label.lower()]
        if re.search(r"[\s\\]", url):
            continue
        try:
            parts = urlsplit(url)
        except ValueError:
            continue
        if (
            parts.scheme == "https"
            and parts.netloc in {domain, f"www.{domain}"}
            and re.fullmatch(r"/[A-Za-z0-9_.-]+/?", parts.path)
            and not parts.query
            and not parts.fragment
            and parts.path.strip("/") not in {".", ".."}
            and (label != "WhatsApp" or re.fullmatch(r"/1[2-9][0-9]{9}/?", parts.path))
        ):
            yield label, url
