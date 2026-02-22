from datetime import timedelta
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Avg, Count, DurationField, ExpressionWrapper, F, Q
from django.utils import timezone
from .models import Ticket, TicketHistory, TicketMessage, Attachment

User = get_user_model()


def create_history_entry(ticket, changed_by, field_name, old_value, new_value, note=""):
    if str(old_value) == str(new_value):
        return None
    return TicketHistory.objects.create(
        ticket=ticket,
        changed_by=changed_by,
        field_name=field_name,
        old_value=str(old_value or ""),
        new_value=str(new_value or ""),
        note=note,
    )


@transaction.atomic
def assign_ticket(ticket: Ticket, technician: User, assigned_by: User) -> TicketHistory:
    """Assign a ticket to a technician and create history entry."""
    old_assigned = ticket.assigned_to_id
    ticket.assigned_to = technician
    ticket.status = Ticket.Status.ASSIGNED
    ticket.save()

    return create_history_entry(
        ticket,
        assigned_by,
        "assigned_to",
        old_assigned or "",
        technician.id,
        f"Assigned to {technician.get_full_name() or technician.username}",
    )


@transaction.atomic
def resolve_ticket(ticket: Ticket, resolved_by: User) -> TicketHistory:
    """Mark ticket as resolved and create history entry."""
    old_status = ticket.status
    ticket.status = Ticket.Status.RESOLVED
    ticket.resolved_at = timezone.now()
    ticket.save()

    return create_history_entry(
        ticket, resolved_by, "status", old_status, ticket.status, "Ticket resolved"
    )


@transaction.atomic
def close_ticket(ticket: Ticket, closed_by: User) -> TicketHistory:
    """Close ticket and create history entry."""
    old_status = ticket.status
    ticket.status = Ticket.Status.CLOSED
    ticket.save()

    return create_history_entry(
        ticket, closed_by, "status", old_status, ticket.status, "Ticket closed"
    )


def get_technician_performance_metrics(days: int = 30) -> dict:
    """Get performance metrics for all technicians."""
    last_n_days = timezone.now() - timedelta(days=days)

    technicians = User.objects.filter(role=User.Role.TECHNICIAN, is_active=True)
    metrics = {}

    for tech in technicians:
        assigned = Ticket.objects.filter(assigned_to=tech, created_at__gte=last_n_days)
        resolved = assigned.filter(resolved_at__isnull=False)

        avg_time = resolved.annotate(
            time_to_resolve=ExpressionWrapper(
                F("resolved_at") - F("created_at"), output_field=DurationField()
            )
        ).aggregate(avg=Avg("time_to_resolve"))["avg"]

        metrics[tech.username] = {
            "total_assigned": assigned.count(),
            "resolved": resolved.count(),
            "pending": assigned.filter(status__in=[Ticket.Status.OPEN, Ticket.Status.ASSIGNED]).count(),
            "avg_resolution_time": avg_time,
        }

    return metrics
