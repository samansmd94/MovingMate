"""Deterministic local editorial fixtures. No network client or API key."""

from django.utils.text import slugify
from django.utils.translation import gettext, override

from apps.content.forms import FIXED
from apps.core.pages import CITY_LIST, SERVICES_LIST


class MockProvider:
    def generate(self, operation, inputs, source):
        scenario = inputs.get("scenario")
        if scenario == "timeout":
            raise TimeoutError
        if scenario == "failure":
            raise RuntimeError
        if scenario == "malformed":
            return {"title": "Incomplete"}
        with override(inputs["language"]):
            if operation == "translation":
                return {
                    k: gettext(v) if isinstance(v, str) and k not in FIXED else v
                    for k, v in source.items()
                }
            topic = inputs["topic"]
            service = next(
                item for item in SERVICES_LIST if item.slug == inputs["service"]
            )
            city = next(item for item in CITY_LIST if item.slug == inputs["city"])
            summary = str(service.summary)
            heading = gettext("Planning your move")
            checklist = gettext("Moving checklist")
            guide = str(service.body[0])
            location = str(city.summary)
            body = f"## {heading}\n\n{summary}\n\n{guide}\n\n## {city.title}\n\n{location}\n\n[{checklist}](/moving-checklist/)"
            return dict(
                title=topic,
                summary=summary,
                body=body,
                category=heading,
                service=service.slug,
                city=city.slug,
                tags=inputs["keywords"],
                seo_title=topic,
                seo_description=summary,
                slug=slugify(topic)[:65].strip("-"),
            )
