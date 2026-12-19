"""Маршруты приложения project_pages (префикс projects/)."""
from django.urls import path

from . import views

app_name = "projects"

urlpatterns = [
    path("", views.ProjectListView.as_view(), name="list"),
    path(
        "<int:project_id>/",
        views.ProjectDetailView.as_view(),
        name="detail",
    ),
    path(
        "<int:project_id>/image/",
        views.ProjectImageView.as_view(),
        name="image",
    ),
]
