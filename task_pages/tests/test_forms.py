"""Тесты форм задач и бизнес-правил."""
import pytest

from conftest import future_day
from task_pages.forms import TaskFilterForm, TaskForm
from task_pages.models import Task


def form_data(project, **extra):
    data = {
        "name": "Новая задача",
        "project": project.pk,
        "due_date": future_day(10).isoformat(),
    }
    data.update(extra)
    return data


def test_valid_form(project, user):
    form = TaskForm(form_data(project), user=user)
    assert form.is_valid(), form.errors


def test_form_has_no_assignee_or_status_field():
    assert "assignee" not in TaskForm.base_fields
    assert "status" not in TaskForm.base_fields


def test_past_due_date_rejected(project, user):
    form = TaskForm(form_data(project, due_date="2020-01-01"), user=user)
    assert not form.is_valid()
    assert "due_date" in form.errors


@pytest.mark.parametrize("name", ["ab", "12345", "   "])
def test_bad_names_rejected(project, user, name):
    form = TaskForm(form_data(project, name=name), user=user)
    assert not form.is_valid()
    assert "name" in form.errors


def test_busy_assignee_rejected(task, project, user):
    data = form_data(project, due_date=task.due_date.isoformat())
    form = TaskForm(data, user=user)
    assert not form.is_valid()
    assert form.non_field_errors()


def test_other_user_is_not_blocked(task, project, another_user):
    data = form_data(project, due_date=task.due_date.isoformat())
    assert TaskForm(data, user=another_user).is_valid()


def test_completed_task_does_not_block(done_task, project, user):
    data = form_data(project, due_date=done_task.due_date.isoformat())
    assert TaskForm(data, user=user).is_valid()


def test_edit_does_not_conflict_with_itself(task, project):
    data = form_data(
        project, name="Новое имя", due_date=task.due_date.isoformat()
    )
    form = TaskForm(data, instance=task)
    assert form.is_valid(), form.errors


def test_edit_keeps_past_due_date_unchanged(project, user):
    old = Task.objects.create(
        name="Старая задача", project=project, assignee=user,
        due_date="2020-01-01",
    )
    # Перечитываем объект: due_date должен быть датой, а не строкой.
    old.refresh_from_db()
    data = form_data(project, due_date="2020-01-01")
    assert TaskForm(data, instance=old).is_valid()


def test_filter_form_empty_is_valid_but_unbound_check():
    form = TaskFilterForm({})
    assert form.is_valid()


def test_filter_form_bad_date():
    form = TaskFilterForm({"date": "abc"})
    assert not form.is_valid()
    assert form.errors["date"] == ["Укажите корректную дату."]


def test_filter_form_bad_sort_and_status():
    assert not TaskFilterForm({"sort": "hack"}).is_valid()
    assert not TaskFilterForm({"status": "hack"}).is_valid()
