import re
from decimal import Decimal

from django import forms
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils.text import slugify

from apps.core.company import contact_links
from apps.core.editorial import ARTICLE_ROUTES
from apps.core.pages import CITY_LIST, SERVICES_LIST

from .models import Entry, Media

SERVICES = [(p.slug, p.title) for p in SERVICES_LIST]
CITIES = [(p.slug, p.title) for p in CITY_LIST]
TOPICS = [
    (x, x.title())
    for x in (
        "services",
        "areas",
        "preparation",
        "pricing",
        "hours",
        "contact",
        "faq",
        "estimate",
    )
]
FIELDS = {
    "home": "headline eyebrow summary cta introduction trust trust_heading process reviews videos closing",
    "company": "slogan hours coverage phone email instagram facebook whatsapp",
    "page": "summary body cta",
    "service": "heading summary body planning examples before moving_day pricing guide_heading guide question answer cta",
    "city": "heading summary body planning examples before moving_day pricing question answer cta",
    "article": "summary body category tags service city",
    "faq": "category body related order",
    "checklist": "body order",
    "pricing": "service low high body disclaimer order",
    "knowledge": "topic body reference",
    "video": "summary video_source transcript order",
}
OPTIONAL = {
    "phone",
    "email",
    "instagram",
    "facebook",
    "whatsapp",
    "examples",
    "tags",
    "related",
    "order",
    "body",
    "media",
    "seo_title",
    "seo_description",
}
FIXED = {
    "service",
    "city",
    "order",
    "low",
    "high",
    "related",
    "topic",
    "reference",
    "media",
    "phone",
    "email",
    "instagram",
    "facebook",
    "whatsapp",
}
LONG = {
    "body",
    "planning",
    "examples",
    "before",
    "moving_day",
    "guide",
    "answer",
    "pricing",
    "introduction",
    "disclaimer",
    "transcript",
}


class NewEntry(forms.Form):
    kind = forms.ChoiceField(
        choices=[
            pair
            for pair in Entry.KINDS
            if pair[0]
            in {"article", "faq", "checklist", "pricing", "knowledge", "video"}
        ]
    )
    slug = forms.SlugField(max_length=80)

    def clean_slug(self):
        value = self.cleaned_data["slug"]
        if slugify(value) != value or not re.fullmatch(
            r"[a-z0-9]+(?:-[a-z0-9]+)*", value
        ):
            raise ValidationError("Use lowercase words separated by hyphens.")
        return value


class Editor(forms.Form):
    def __init__(self, kind, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.kind = kind
        keys = ["title", *FIELDS[kind].split()]
        if kind in {"home", "service", "city", "page", "article"}:
            keys.extend(["seo_title", "seo_description"])
        if kind in {"service", "city", "article"}:
            keys.append("media")
        for key in keys:
            limit = (
                16000
                if key == "body"
                else 4000
                if key in LONG
                else 400
                if key == "summary"
                else 180
            )
            field = forms.CharField(max_length=limit, required=key not in OPTIONAL)
            if key in LONG:
                field.widget = forms.Textarea(attrs={"rows": 8 if key == "body" else 3})
            if key == "body":
                field.required = kind != "page"
            self.fields[key] = field
        for key, options in (
            ("service", SERVICES),
            ("city", CITIES),
            ("topic", TOPICS),
            ("related", [("", "All pages"), *SERVICES, *CITIES]),
        ):
            if key in self.fields:
                self.fields[key] = forms.ChoiceField(
                    choices=options, required=key != "related"
                )
        if "media" in self.fields:
            self.fields["media"] = forms.ChoiceField(
                required=False,
                choices=[("", "Default illustration")]
                + [
                    (str(m.key), m.metadata["en"]["alt"])
                    for m in Media.objects.filter(approved_at__isnull=False).defer(
                        "image"
                    )
                ],
            )
        if "order" in self.fields:
            self.fields["order"] = forms.IntegerField(
                min_value=0, max_value=999, required=False
            )
        if kind == "pricing":
            for key in ("low", "high"):
                self.fields[key] = forms.DecimalField(
                    min_value=0,
                    max_digits=8,
                    decimal_places=2,
                    label=f"{key.title()} (CAD)",
                )
        if kind == "video":
            from .video import approved_video, files_ready

            self.fields["video_source"] = forms.ChoiceField(
                choices=[
                    (v.identifier, v.title)
                    for v in settings.EDITORIAL_VIDEOS
                    if approved_video(v) and files_ready(v)
                ]
            )
            self.fields[
                "video_source"
            ].help_text = "Only pre-cleared local video references with consent, poster and captions are available."
        if kind == "knowledge":
            self.fields["reference"] = forms.ChoiceField(
                choices=[(v, v) for v in ARTICLE_ROUTES]
            )
        if kind == "article":
            self.fields[
                "body"
            ].help_text = "Separate blocks with blank lines. Use ## for headings, - for lists and [label](/pricing/) for supported local links."
        if kind == "checklist":
            self.fields["body"].help_text = "One task per line, in display order."
        if kind == "company":
            self.fields["title"].label = "Business name"
            self.fields["email"] = forms.EmailField(required=False)
            self.fields[
                "coverage"
            ].help_text = "Keep within the approved service region."

    def clean(self):
        data = super().clean()
        for key, value in list(data.items()):
            if isinstance(value, str) and re.search(
                r"[<>]|(?:javascript|vbscript|data)\s*:|!\[", value, re.I
            ):
                self.add_error(
                    key, "Use plain text without markup or executable links."
                )
        if self.kind == "video" and data.get("video_source"):
            video = next(
                v
                for v in settings.EDITORIAL_VIDEOS
                if v.identifier == data["video_source"]
            )
            if video.transcript != data.get("transcript"):
                self.add_error(
                    "transcript", "Use the approved transcript for this recording."
                )
        if self.kind == "company" and all(
            k in data for k in ("phone", "email", "instagram", "facebook", "whatsapp")
        ):
            links = {url for _, url in contact_links(data)}
            for key in ("phone", "instagram", "facebook", "whatsapp"):
                value = data[key]
                if value and (
                    (f"tel:{value}" if key == "phone" else value) not in links
                    or re.search(r"[\s\\]", value)
                ):
                    self.add_error(
                        key,
                        "Enter a supported social profile or a North American E.164 number.",
                    )
        if (
            self.kind in {"service", "city"}
            and data.get("planning", "").count("\n\n") != 1
        ):
            self.add_error("planning", "Separate two paragraphs with a blank line.")
        if (
            self.kind == "pricing"
            and "low" in data
            and "high" in data
            and data["low"] > data["high"]
        ):
            self.add_error(
                "high", "The upper estimate must be at least the lower estimate."
            )
        if self.kind == "article":
            for link in re.findall(r"\]\(([^)]*)\)", data.get("body", "")):
                if re.sub(r"^/(?:en|fa|pa|zh-hans)/", "/", link) not in ARTICLE_ROUTES:
                    self.add_error("body", "Use only supported internal links.")
        return data

    def payload(self):
        return {
            key: str(value) if isinstance(value, Decimal) else value
            for key, value in self.cleaned_data.items()
        }


class Upload(forms.Form):
    image = forms.FileField()
    consent = forms.BooleanField(
        label="I acknowledge permission to publish this media."
    )
    alt = forms.CharField(max_length=180)
    caption = forms.CharField(max_length=400, required=False)
    for code, label in settings.LANGUAGES[1:]:
        locals()["alt_" + code] = forms.CharField(
            max_length=180, required=False, label=f"Alt text · {label}"
        )
        locals()["caption_" + code] = forms.CharField(
            max_length=400, required=False, label=f"Caption · {label}"
        )

    def clean_image(self):
        upload = self.cleaned_data["image"]
        if upload.size > settings.EDITORIAL_IMAGE_MAX_BYTES:
            raise ValidationError("Image too large.")
        return upload
