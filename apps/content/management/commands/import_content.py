from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.content.importer import import_content


class Command(BaseCommand):
    help = (
        "Import missing local editorial records without replacing existing revisions."
    )

    def handle(self, *args, **options):
        if not settings.CMS_ENABLED or settings.ROOT_URLCONF != "config.demo_urls":
            raise CommandError("Use the local development database.")
        self.stdout.write(f"Imported {import_content()} entries.")
