import os
import re
import stat
from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.utils import timezone

from apps.quotes import storage
from apps.quotes.models import QuoteAttachment, Submission
from apps.quotes.submission import STORAGE_LOCK


class Command(BaseCommand):
    help = "Report missing photos, old orphans and expired submission keys. Dry run by default."

    def add_arguments(self, parser):
        parser.add_argument("--apply", action="store_true")

    def handle(self, *args, **options):
        if (
            not settings.QUOTE_PHOTOS_ENABLED
            or settings.ROOT_URLCONF != "config.demo_urls"
        ):
            raise CommandError("Local development only")
        now = timezone.now()
        cutoff = (now - timedelta(hours=24)).timestamp()
        with transaction.atomic(), storage.directory() as root:
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_try_advisory_xact_lock(%s)", [STORAGE_LOCK])
                if not cursor.fetchone()[0]:
                    raise CommandError("Photo submission in progress")
            expected = {
                storage.filename(key)
                for key in QuoteAttachment.objects.values_list("storage_key", flat=True)
            }
            existing = set()
            orphaned = []
            for name in os.listdir(root):
                if not re.fullmatch(r"[a-f0-9]{32}\.jpg", name):
                    continue
                info = os.stat(name, dir_fd=root, follow_symlinks=False)
                if not stat.S_ISREG(info.st_mode):
                    continue
                existing.add(name)
                if name not in expected and info.st_mtime < cutoff:
                    orphaned.append(name)
            expired = (
                Submission.objects.filter(expires_at__lte=now, quote__legal_hold=False)
                .exclude(quote__attachments__legal_hold=True)
                .exclude(quote__conversation__legal_hold=True)
            )
            self.stdout.write(
                f"Missing: {len(expected - existing)}. Orphans: {len(orphaned)}. Expired keys: {expired.count()}."
            )
            if options["apply"]:
                for name in orphaned:
                    os.unlink(name, dir_fd=root)
                expired.delete()
            else:
                self.stdout.write("Dry run")
