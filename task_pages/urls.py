"""Маршруты приложения task_pages (префикс tasks/)."""
from django.urls import path

from . import views

app_name = "tasks"

urlpatterns = [
    path("", views.tasks, name="list"),
    # Статический маршрут create/ стоит раньше динамических.
    path("create/", views.task_create, name="create"),
    path("<int:task_id>/", views.task_detail, name="detail"),
    path("<int:task_id>/edit/", views.task_update, name="update"),
    path("<int:task_id>/complete/", views.task_complete, name="complete"),
]
