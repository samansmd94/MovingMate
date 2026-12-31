"""Offline recovery after an operator has verified staff identity."""

from getpass import getpass

from django.contrib.auth import password_validation
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.accounts.models import AuditEvent, StaffFactor, User


class Command(BaseCommand):
    help = "Reset a verified staff member's password and revoke their MFA enrollment."

    def add_arguments(self, parser):
        parser.add_argument("username")

    def handle(self, *args, **options):
        username = User.normalize_username(options["username"])
        user = User.objects.filter(
            username=username, is_staff=True, is_active=True
        ).first()
        if not user:
            raise CommandError("Active staff account required.")
        if (
            input(
                "Confirm verified identity and revoke existing factors by typing RESET: "
            )
            != "RESET"
        ):
            raise CommandError("Recovery cancelled.")
        password = getpass("New password: ")
        if password != getpass("Confirm password: "):
            raise CommandError("Passwords differ.")
        try:
            password_validation.validate_password(password, user)
        except ValidationError as error:
            raise CommandError("; ".join(error.messages)) from error
        user.set_password(password)
        with transaction.atomic():
            user.save(update_fields=["password"])
            StaffFactor.objects.filter(user=user).delete()
            AuditEvent.record(user, "staff_access_reset")
        self.stdout.write("Access reset. Enroll again at the next sign-in.")
