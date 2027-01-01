from django.core.management.base import BaseCommand, CommandError
from django.db import DatabaseError

from apps.quotes.retention import sweep


class Command(BaseCommand):
    help = "Report eligible records. Applying changes requires a separately approved configuration."

    def add_arguments(self, parser):
        parser.add_argument("--apply", action="store_true")
        parser.add_argument("--batch", type=int, default=100)

    def handle(self, *args, **options):
        try:
            counts = sweep(apply=options["apply"], batch=options["batch"])
        except (DatabaseError, RuntimeError, ValueError, PermissionError):
            raise CommandError(
                "Retention unavailable. Check approval, batch and storage state."
            ) from None
        mode = "Applied" if options["apply"] else "Dry run"
        self.stdout.write(f"{mode}: {counts}")
