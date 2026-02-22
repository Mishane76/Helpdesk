from rest_framework.permissions import BasePermission
from apps.users.models import User


class IsTechnicianOrAdmin(BasePermission):
    """Permission for technician or admin only"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in [User.Role.TECHNICIAN, User.Role.ADMIN]


class IsTicketParticipantOrStaff(BasePermission):
    """Permission for ticket creator or staff"""
    def has_object_permission(self, request, view, obj):
        if request.user.role in [User.Role.TECHNICIAN, User.Role.ADMIN]:
            return True
        return obj.created_by_id == request.user.id
