from django.contrib.auth import get_user_model
from django.db import connection
from django.db.models import Prefetch, Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.tickets.models import Attachment, Ticket, TicketHistory, TicketMessage
from apps.tickets.services import create_history_entry

from .permissions import IsTicketParticipantOrStaff
from .serializers import (
    AttachmentSerializer,
    RegisterSerializer,
    TicketCreateSerializer,
    TicketHistorySerializer,
    TicketMessageSerializer,
    TicketReplySerializer,
    TicketSerializer,
    TicketUpdateSerializer,
    UserShortSerializer,
)

# PostgreSQL full-text search (optional)
try:
    from django.contrib.postgres.search import SearchQuery, SearchRank, SearchVector
    HAS_POSTGRES_FTS = connection.vendor == 'postgresql'
except ImportError:
    HAS_POSTGRES_FTS = False

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class LoginView(TokenObtainPairView):
    permission_classes = [permissions.AllowAny]


class TicketListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["status", "priority", "assigned_to", "created_at", "category"]
    search_fields = ["title", "description"]
    ordering_fields = ["created_at", "updated_at", "priority"]

    def get_queryset(self):
        qs = Ticket.objects.select_related("created_by", "assigned_to", "category")
        if self.request.user.role == User.Role.CLIENT:
            qs = qs.filter(created_by=self.request.user)
        return qs

    def get_serializer_class(self):
        if self.request.method == "POST":
            return TicketCreateSerializer
        return TicketSerializer

    def perform_create(self, serializer):
        ticket = serializer.save(created_by=self.request.user, status=Ticket.Status.OPEN)
        create_history_entry(ticket, self.request.user, "status", "", ticket.status, "Ticket created")


class TicketDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [permissions.IsAuthenticated, IsTicketParticipantOrStaff]

    def get_queryset(self):
        base = Ticket.objects.select_related("created_by", "assigned_to", "category").prefetch_related(
            "attachments",
            Prefetch("messages", queryset=TicketMessage.objects.select_related("user")),
            "history",
        )
        if self.request.user.role == User.Role.CLIENT:
            base = base.filter(created_by=self.request.user)
        return base

    def get_serializer_class(self):
        if self.request.method in ["PUT", "PATCH"]:
            return TicketUpdateSerializer
        return TicketSerializer

    def update(self, request, *args, **kwargs):
        ticket = self.get_object()
        old_status = ticket.status
        old_assigned = ticket.assigned_to_id

        response = super().update(request, *args, **kwargs)

        ticket.refresh_from_db()
        create_history_entry(ticket, request.user, "status", old_status, ticket.status)
        create_history_entry(ticket, request.user, "assigned_to", old_assigned, ticket.assigned_to_id)
        return response


class TicketReplyView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsTicketParticipantOrStaff]

    def post(self, request, pk):
        ticket = get_object_or_404(Ticket, pk=pk)
        self.check_object_permissions(request, ticket)

        serializer = TicketReplySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        message = TicketMessage.objects.create(
            ticket=ticket,
            user=request.user,
            message=serializer.validated_data["message"],
        )
        create_history_entry(ticket, request.user, "message", "", "added", "New reply")
        return Response(TicketMessageSerializer(message).data, status=status.HTTP_201_CREATED)


class TicketAttachmentUploadView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsTicketParticipantOrStaff]

    def post(self, request, pk):
        ticket = get_object_or_404(Ticket, pk=pk)
        self.check_object_permissions(request, ticket)

        serializer = AttachmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        attachment = serializer.save(ticket=ticket, uploaded_by=request.user)
        create_history_entry(ticket, request.user, "attachment", "", "uploaded", "Attachment uploaded")
        return Response(AttachmentSerializer(attachment).data, status=status.HTTP_201_CREATED)


class TicketHistoryListView(generics.ListAPIView):
    serializer_class = TicketHistorySerializer
    permission_classes = [permissions.IsAuthenticated, IsTicketParticipantOrStaff]

    def get_queryset(self):
        ticket = get_object_or_404(Ticket, pk=self.kwargs["pk"])
        self.check_object_permissions(self.request, ticket)
        return TicketHistory.objects.filter(ticket=ticket).select_related("changed_by")


class TechnicianListView(generics.ListAPIView):
    serializer_class = UserShortSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return User.objects.filter(role__in=[User.Role.TECHNICIAN, User.Role.ADMIN], is_active=True)


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def search_view(request):
    query = request.query_params.get("q", "").strip()
    if not query:
        return Response({"results": []})

    tickets = Ticket.objects.select_related("created_by", "assigned_to")
    if request.user.role == User.Role.CLIENT:
        tickets = tickets.filter(created_by=request.user)

    # Use PostgreSQL full-text search if available, otherwise fallback to icontains
    if HAS_POSTGRES_FTS:
        vector = (
            SearchVector("title", weight="A")
            + SearchVector("description", weight="B")
            + SearchVector("messages__message", weight="C")
        )
        search_query = SearchQuery(query)
        results = (
            tickets.annotate(rank=SearchRank(vector, search_query))
            .filter(Q(rank__gte=0.1) | Q(title__icontains=query) | Q(description__icontains=query))
            .distinct()
            .order_by("-rank", "-created_at")[:30]
        )
    else:
        # Fallback for SQLite and other databases
        results = (
            tickets.filter(
                Q(title__icontains=query) | 
                Q(description__icontains=query) | 
                Q(messages__message__icontains=query)
            )
            .distinct()
            .order_by("-created_at")[:30]
        )
    
    return Response({"results": TicketSerializer(results, many=True).data})


@api_view(["GET"])
def api_root(request):
    return Response({
        "auth": {
            "login": "/api/auth/login",
            "register": "/api/auth/register",
            "refresh": "/api/auth/refresh",
        },
        "tickets": {
            "list_create": "/api/tickets",
            "detail": "/api/tickets/{id}",
            "reply": "/api/tickets/{id}/reply",
            "attachments": "/api/tickets/{id}/attachments",
            "history": "/api/tickets/{id}/history",
        },
        "technicians": "/api/technicians",
        "search": "/api/search?q=",
    })
