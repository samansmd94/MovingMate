"""Offline operator command. The case record stays in the restricted legal register."""

import re

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction

from apps.accounts.models import AuditEvent
from apps.chatbot.models import Conversation
from apps.quotes.models import QuoteAttachment, QuoteRequest
from apps.quotes.submission import STORAGE_LOCK

MODELS = {"quote": QuoteRequest, "photo": QuoteAttachment, "chat": Conversation}


class Command(BaseCommand):
    help = "Apply or release an approved record hold using a restricted case reference."

    def add_arguments(self, parser):
        parser.add_argument("kind", choices=MODELS)
        parser.add_argument("record")
        parser.add_argument("action", choices=["hold", "release"])
        parser.add_argument("--case", required=True)
        parser.add_argument("--confirm", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        kind = options["kind"]
        record = options["record"]
        case = options["case"]
        if not options["confirm"] or not re.fullmatch(r"[0-9]{1,12}", case):
            raise CommandError(
                "An approved numeric case and explicit confirmation are required."
            )
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(%s)", [STORAGE_LOCK])
        model = MODELS[kind]
        try:
            item = model.objects.select_for_update().get(pk=record)
        except (
            model.DoesNotExist,
            ValueError,
            OverflowError,
            TypeError,
            ValidationError,
        ):
            raise CommandError("Record unavailable.") from None
        hold = options["action"] == "hold"
        if item.legal_hold != hold:
            item.legal_hold = hold
            item.save(update_fields=["legal_hold"])
            # The case register links this audit event to the affected record.
            event = AuditEvent.objects.create(
                action=f"legal_{kind}_{options['action']}", target=int(case)
            )
            self.stdout.write(f"Recorded audit event {event.pk}.")
        else:
            self.stdout.write("Already in the requested state.")
