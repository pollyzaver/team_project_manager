"""Тесты модели задачи."""
from task_pages.models import Task


def test_task_fixture(task, user, project):
    assert task.pk is not None
    assert task.status == Task.Status.NEW
    assert task.assignee == user
    assert task.project == project


def test_task_str_and_url(task):
    assert task.get_absolute_url() == f"/tasks/{task.pk}/"


def test_relations_reverse_names(task, user, project):
    assert list(user.tasks.all()) == [task]
    assert list(project.tasks.all()) == [task]


def test_complete_changes_status_and_keeps_record(task):
    task.complete()
    task.refresh_from_db()
    assert task.status == Task.Status.DONE
    assert task.is_completed()
    assert Task.objects.filter(pk=task.pk).exists()


def test_status_text(task):
    assert task.get_status_text() == "Ожидает начала"
