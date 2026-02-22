from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import api_root

from .views import (
    LoginView,
    RegisterView,
    TechnicianListView,
    TicketAttachmentUploadView,
    TicketDetailView,
    TicketHistoryListView,
    TicketListCreateView,
    TicketReplyView,
    search_view,
)

urlpatterns = [
    path("", api_root, name="api-root"),
    path("auth/login", LoginView.as_view(), name="auth-login"),
    path("auth/register", RegisterView.as_view(), name="auth-register"),
    path("auth/refresh", TokenRefreshView.as_view(), name="token-refresh"),
    path("tickets", TicketListCreateView.as_view(), name="ticket-list-create"),
    path("tickets/<int:pk>", TicketDetailView.as_view(), name="ticket-detail"),
    path("tickets/<int:pk>/reply", TicketReplyView.as_view(), name="ticket-reply"),
    path(
        "tickets/<int:pk>/attachments",
        TicketAttachmentUploadView.as_view(),
        name="ticket-attachments",
    ),
    path("tickets/<int:pk>/history", TicketHistoryListView.as_view(), name="ticket-history"),
    path("technicians", TechnicianListView.as_view(), name="technicians"),
    path("search", search_view, name="search"),
]
