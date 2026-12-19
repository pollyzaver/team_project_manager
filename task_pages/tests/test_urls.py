"""Тесты маршрутов задач."""
from django.urls import resolve, reverse

from task_pages import views


def test_reverse_urls():
    assert reverse("tasks:list") == "/tasks/"
    assert reverse("tasks:create") == "/tasks/create/"
    assert reverse("tasks:detail", args=[7]) == "/tasks/7/"
    assert reverse("tasks:update", args=[7]) == "/tasks/7/edit/"
    assert reverse("tasks:complete", args=[7]) == "/tasks/7/complete/"


def test_resolve_to_views():
    assert resolve("/tasks/").func.view_class is views.TaskListView
    assert resolve("/tasks/create/").func.view_class is views.TaskCreateView
    assert resolve("/tasks/7/").func.view_class is views.TaskDetailView
    assert resolve("/tasks/7/edit/").func.view_class is views.TaskUpdateView
