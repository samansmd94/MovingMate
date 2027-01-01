from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Migrate the local database and import missing editorial seeds."

    def handle(self, *args, **options):
        if (
            settings.SETTINGS_MODULE != "config.settings.development"
            or not settings.CMS_ENABLED
        ):
            raise CommandError("Local development settings are required.")
        call_command("migrate", interactive=False, verbosity=options["verbosity"])
        call_command(
            "import_content", stdout=self.stdout, verbosity=options["verbosity"]
        )
