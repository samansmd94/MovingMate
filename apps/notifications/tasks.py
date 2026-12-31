import logging

from celery import shared_task

from .delivery import dispatch


@shared_task(name="notifications.dispatch", ignore_result=True, acks_late=True)
def dispatch_task():
    try:
        dispatch()
    except Exception:
        # Worker errors can contain transport or database details. Never forward them to logs.
        logging.getLogger(__name__).error(
            "Notification sweep failed. Check worker and database health."
        )
        raise RuntimeError("Notification sweep failed") from None
