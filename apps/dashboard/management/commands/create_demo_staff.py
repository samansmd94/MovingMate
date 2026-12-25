from getpass import getpass

from django.conf import settings
from django.contrib.auth import get_user_model, password_validation
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError


class Command(BaseCommand):
    help = "Create a local demo staff account with an interactive password."

    def add_arguments(self, parser):
        parser.add_argument("username")

    def handle(self, *args, **options):
        if settings.SETTINGS_MODULE != "config.settings.development":
            raise CommandError("Use local development settings.")
        model = get_user_model()
        user = model(
            username=model.normalize_username(options["username"]), is_staff=True
        )
        password = getpass("Password: ")
        if password != getpass("Confirm password: "):
            raise CommandError("Passwords differ.")
        try:
            user.full_clean(exclude=["password"])
            password_validation.validate_password(password, user)
            user.set_password(password)
            user.save(force_insert=True)
        except ValidationError as error:
            raise CommandError("; ".join(error.messages)) from error
        except IntegrityError as error:
            raise CommandError("Username already exists.") from error
        self.stdout.write("Demo staff account created.")
