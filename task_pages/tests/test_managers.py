"""Тесты методов TaskQuerySet."""
import pytest

from conftest import future_day
from task_pages.models import Task


def test_active_excludes_done(task, done_task):
    assert list(Task.objects.active()) == [task]


def test_completed_returns_only_done(task, done_task):
    assert list(Task.objects.completed()) == [done_task]


def test_for_date(task, project, user):
    other = Task.objects.create(
        name="Другая дата", project=project, assignee=user,
        due_date=future_day(30),
    )
    assert list(Task.objects.for_date(task.due_date)) == [task]
    assert list(Task.objects.for_date(other.due_date)) == [other]


def test_with_related_loads_in_one_query(task, django_assert_num_queries):
    with django_assert_num_queries(1):
        loaded = list(Task.objects.with_related())
        assert loaded[0].project.name and loaded[0].assignee.name


def test_chain_active_for_date(task, done_task):
    day = task.due_date
    assert list(Task.objects.active().for_date(day)) == [task]


@pytest.mark.parametrize(
    "status, expected",
    [
        (Task.Status.NEW, 1),
        (Task.Status.IN_PROGRESS, 1),
        (Task.Status.DONE, 1),
    ],
)
def test_filter_by_status(project, user, status, expected):
    for value in Task.Status.values:
        Task.objects.create(
            name=f"Задача {value}", status=value, project=project,
            assignee=user,
        )
    assert Task.objects.filter(status=status).count() == expected


@pytest.mark.parametrize(
    "status, in_active",
    [("Новая", True), ("В работе", True), ("Выполнена", False)],
)
def test_active_by_status(project, user, status, in_active):
    t = Task.objects.create(
        name="X", status=status, project=project, assignee=user
    )
    assert (t in Task.objects.active()) is in_active
