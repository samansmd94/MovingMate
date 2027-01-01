import logging

from celery import shared_task
from django.conf import settings

from .retention import sweep


@shared_task(name="quotes.retention", ignore_result=True)
def retention_task():
    try:
        result = sweep(apply=settings.RETENTION_ENABLED)
        logging.getLogger(__name__).info(
            "Retention sweep applied=%s counts=%s", settings.RETENTION_ENABLED, result
        )
        return result
    except Exception:
        raise RuntimeError("Retention sweep failed") from None
