"""Маршруты приложения project_pages (префикс projects/)."""
from django.urls import path

from . import views

app_name = "projects"

urlpatterns = [
    path("", views.projects, name="list"),
    path("<int:project_id>/", views.project_detail, name="detail"),
    path("<int:project_id>/image/", views.project_image, name="image"),
]
