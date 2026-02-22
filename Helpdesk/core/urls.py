from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from .views import (
    home,
    login_view,
    register_view,
    logout_view,
    dashboard,
    ticket_list,
    ticket_detail,
    ticket_create,
    ticket_update,
    categories_list,
)

urlpatterns = [
    path("", home, name="home"),
    path("login/", login_view, name="login"),
    path("register/", register_view, name="register"),
    path("logout/", logout_view, name="logout"),
    path("dashboard/", dashboard, name="dashboard"),
    path("tickets/", ticket_list, name="ticket_list"),
    path("tickets/create/", ticket_create, name="ticket_create"),
    path("tickets/<int:pk>/", ticket_detail, name="ticket_detail"),
    path("tickets/<int:pk>/edit/", ticket_update, name="ticket_update"),
    path("categories/", categories_list, name="categories"),
    path("admin/", admin.site.urls),
    path("api/", include("apps.api.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
