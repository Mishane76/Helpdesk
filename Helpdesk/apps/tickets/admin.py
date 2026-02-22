from datetime import timedelta

from django.contrib import admin
from django.db.models import Avg, Count, DurationField, ExpressionWrapper, F, Q
from django.utils import timezone

from .models import Attachment, Category, Ticket, TicketHistory, TicketMessage


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name",)


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "priority",
        "status",
        "created_by",
        "assigned_to",
        "created_at",
        "resolved_at",
    )
    list_filter = ("status", "priority", "assigned_to", "category", "created_at")
    list_editable = ("priority", "status", "assigned_to")
    search_fields = ("title", "description", "created_by__username", "assigned_to__username")
    readonly_fields = ("created_at", "updated_at", "resolved_at")

    def changelist_view(self, request, extra_context=None):
        last_30_days = timezone.now() - timedelta(days=30)
        queryset = Ticket.objects.filter(created_at__gte=last_30_days)

        resolved_queryset = queryset.filter(
            resolved_at__isnull=False,
            status__in=[Ticket.Status.RESOLVED, Ticket.Status.CLOSED],
        ).annotate(
            resolution_time=ExpressionWrapper(
                F("resolved_at") - F("created_at"), output_field=DurationField()
            )
        )

        avg_resolution = resolved_queryset.aggregate(avg=Avg("resolution_time"))["avg"]
        technician_performance = (
            queryset.filter(assigned_to__isnull=False)
            .values("assigned_to__username")
            .annotate(total=Count("id"), resolved=Count("id", filter=Q(resolved_at__isnull=False)))
            .order_by("-resolved")
        )

        stats = {
            "tickets_last_30_days": queryset.count(),
            "avg_resolution": avg_resolution,
            "technician_performance": list(technician_performance),
        }

        extra_context = extra_context or {}
        extra_context["stats"] = stats
        return super().changelist_view(request, extra_context=extra_context)


@admin.register(TicketMessage)
class TicketMessageAdmin(admin.ModelAdmin):
    list_display = ("id", "ticket", "user", "created_at")
    list_filter = ("created_at",)
    search_fields = ("message", "user__username", "ticket__title")


@admin.register(Attachment)
class AttachmentAdmin(admin.ModelAdmin):
    list_display = ("id", "ticket", "message", "uploaded_by", "created_at")
    list_filter = ("created_at",)


@admin.register(TicketHistory)
class TicketHistoryAdmin(admin.ModelAdmin):
    list_display = ("id", "ticket", "field_name", "old_value", "new_value", "created_at")
    list_filter = ("field_name", "created_at")
    search_fields = ("ticket__title", "field_name", "old_value", "new_value")
