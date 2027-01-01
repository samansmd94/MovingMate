from django.db import models


class DailyEvent(models.Model):
    """Aggregate counters only. Never store a visitor, session or quote identifier."""

    day = models.DateField()
    event = models.CharField(max_length=32)
    source = models.CharField(max_length=32, blank=True)
    count = models.PositiveBigIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["day", "event", "source"], name="unique_daily_event"
            )
        ]
