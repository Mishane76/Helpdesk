from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Ticket, TicketHistory


@receiver(post_save, sender=Ticket)
def create_ticket_initial_history(sender, instance, created, **kwargs):
    if created:
        TicketHistory.objects.get_or_create(
            ticket=instance,
            field_name="status",
            old_value="",
            new_value=instance.status,
            defaults={"note": "Initial status"},
        )
