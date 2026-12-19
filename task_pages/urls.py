"""Маршруты приложения task_pages (префикс tasks/)."""
from django.urls import path

from . import views

app_name = "tasks"

urlpatterns = [
    path("", views.TaskListView.as_view(), name="list"),
    # Статический маршрут create/ стоит раньше динамических.
    path("create/", views.TaskCreateView.as_view(), name="create"),
    path("<int:task_id>/", views.TaskDetailView.as_view(), name="detail"),
    path(
        "<int:task_id>/edit/",
        views.TaskUpdateView.as_view(),
        name="update",
    ),
    path("<int:task_id>/complete/", views.task_complete, name="complete"),
]
