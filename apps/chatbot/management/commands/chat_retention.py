from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.chatbot.models import Conversation


class Command(BaseCommand):
    help = "Count expired conversations without deleting data."

    def handle(self, *args, **kwargs):
        self.stdout.write(
            f"Expired conversations: {Conversation.objects.filter(expires_at__lte=timezone.now(), legal_hold=False).exclude(quote__legal_hold=True).count()}"
        )
