from django.contrib.auth import get_user_model
from rest_framework import serializers

from apps.tickets.models import Attachment, Category, Ticket, TicketHistory, TicketMessage

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ("id", "username", "email", "password", "first_name", "last_name")

    def create(self, validated_data):
        return User.objects.create_user(role=User.Role.CLIENT, **validated_data)


class UserShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email", "role")


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "description")


class AttachmentSerializer(serializers.ModelSerializer):
    uploaded_by = UserShortSerializer(read_only=True)

    class Meta:
        model = Attachment
        fields = ("id", "file", "ticket", "message", "uploaded_by", "created_at")
        read_only_fields = ("uploaded_by", "created_at")


class TicketMessageSerializer(serializers.ModelSerializer):
    user = UserShortSerializer(read_only=True)
    attachments = AttachmentSerializer(many=True, read_only=True)

    class Meta:
        model = TicketMessage
        fields = ("id", "ticket", "user", "message", "created_at", "attachments")
        read_only_fields = ("user", "created_at", "attachments")


class TicketHistorySerializer(serializers.ModelSerializer):
    changed_by = UserShortSerializer(read_only=True)

    class Meta:
        model = TicketHistory
        fields = (
            "id",
            "ticket",
            "changed_by",
            "field_name",
            "old_value",
            "new_value",
            "note",
            "created_at",
        )


class TicketSerializer(serializers.ModelSerializer):
    created_by = UserShortSerializer(read_only=True)
    assigned_to = UserShortSerializer(read_only=True)
    messages = TicketMessageSerializer(many=True, read_only=True)
    attachments = AttachmentSerializer(many=True, read_only=True)
    history = TicketHistorySerializer(many=True, read_only=True)

    class Meta:
        model = Ticket
        fields = (
            "id",
            "title",
            "description",
            "priority",
            "status",
            "category",
            "created_by",
            "assigned_to",
            "created_at",
            "updated_at",
            "resolved_at",
            "messages",
            "attachments",
            "history",
        )
        read_only_fields = (
            "created_by",
            "created_at",
            "updated_at",
            "resolved_at",
            "messages",
            "attachments",
            "history",
        )


class TicketCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = ("id", "title", "description", "priority", "category")


class TicketUpdateSerializer(serializers.ModelSerializer):
    assigned_to = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(role__in=[User.Role.TECHNICIAN, User.Role.ADMIN]),
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Ticket
        fields = ("title", "description", "priority", "status", "assigned_to", "category")


class TicketReplySerializer(serializers.ModelSerializer):
    class Meta:
        model = TicketMessage
        fields = ("message",)
