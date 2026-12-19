"""Тесты представлений задач и разграничения доступа."""
import pytest
from django.urls import reverse

from conftest import future_day
from task_pages.models import Task

LOGIN = "/users/login/"


# --- доступ без авторизации -------------------------------------------

@pytest.mark.parametrize(
    "url",
    ["/tasks/", "/tasks/1/", "/tasks/create/", "/tasks/1/edit/"],
)
def test_anonymous_redirected_to_login(client, db, url):
    response = client.get(url)
    assert response.status_code == 302
    assert response["Location"].startswith(LOGIN)


def test_anonymous_cannot_complete(client, task):
    response = client.post(reverse("tasks:complete", args=[task.pk]))
    assert response.status_code == 302
    assert response["Location"].startswith(LOGIN)
    task.refresh_from_db()
    assert task.status == Task.Status.NEW


# --- список ------------------------------------------------------------

def test_list_shows_only_own_tasks(authenticated_client, task, other_task):
    response = authenticated_client.get(reverse("tasks:list"))
    assert response.status_code == 200
    tasks = list(response.context["tasks"])
    assert tasks == [task]
    assert other_task not in tasks
    assert response.context["total_tasks"] == 1


def test_list_second_user_sees_own(another_client, task, other_task):
    response = another_client.get(reverse("tasks:list"))
    assert list(response.context["tasks"]) == [other_task]


def test_list_filter_by_status(authenticated_client, task, done_task):
    response = authenticated_client.get(
        reverse("tasks:list"), {"status": "Выполнена"}
    )
    assert list(response.context["tasks"]) == [done_task]


def test_list_filters_cannot_expose_foreign_tasks(
    authenticated_client, task, other_task, another_user
):
    response = authenticated_client.get(
        reverse("tasks:list"), {"assignee": another_user.pk}
    )
    assert other_task not in list(response.context["tasks"])


def test_list_bad_date_shows_error(authenticated_client, task):
    response = authenticated_client.get(reverse("tasks:list"), {"date": "x"})
    assert response.status_code == 200
    assert response.context["error"]


def test_list_pagination(authenticated_client, user, project):
    for index in range(7):
        Task.objects.create(
            name=f"Задача {index}", project=project, assignee=user
        )
    first = authenticated_client.get(reverse("tasks:list"))
    assert len(first.context["tasks"]) == 5
    second = authenticated_client.get(reverse("tasks:list"), {"page": 2})
    assert len(second.context["tasks"]) == 2
    assert authenticated_client.get(
        reverse("tasks:list"), {"page": 99}
    ).status_code == 404


def test_list_title(authenticated_client, db):
    response = authenticated_client.get(reverse("tasks:list"))
    assert response.context["title"] == "Задачи"


# --- карточка ----------------------------------------------------------

def test_detail_own_task(authenticated_client, task):
    response = authenticated_client.get(task.get_absolute_url())
    assert response.status_code == 200
    assert response.context["task"] == task
    assert response.context["project"] == task.project
    assert response.context["title"] == task.name


def test_detail_foreign_task_404(authenticated_client, other_task):
    assert authenticated_client.get(
        other_task.get_absolute_url()
    ).status_code == 404


def test_detail_missing_404(authenticated_client, db):
    assert authenticated_client.get("/tasks/9999/").status_code == 404


# --- создание ----------------------------------------------------------

def test_create_assigns_current_user(authenticated_client, user, project):
    response = authenticated_client.post(reverse("tasks:create"), {
        "name": "Моя новая задача",
        "project": project.pk,
        "due_date": future_day(20).isoformat(),
    })
    assert response.status_code == 302
    created = Task.objects.get(name="Моя новая задача")
    assert created.assignee == user
    assert created.status == Task.Status.NEW


def test_create_ignores_assignee_from_post(
    authenticated_client, user, another_user, project
):
    authenticated_client.post(reverse("tasks:create"), {
        "name": "Подмена владельца",
        "project": project.pk,
        "assignee": another_user.pk,
    })
    assert Task.objects.get(name="Подмена владельца").assignee == user


def test_create_invalid_shows_errors(authenticated_client, project):
    response = authenticated_client.post(reverse("tasks:create"), {
        "name": "ab", "project": project.pk, "due_date": "2020-01-01",
    })
    assert response.status_code == 200
    assert response.context["form"].errors
    assert not Task.objects.filter(name="ab").exists()


def test_create_busy_day_rejected(authenticated_client, task, project):
    response = authenticated_client.post(reverse("tasks:create"), {
        "name": "Вторая на ту же дату",
        "project": project.pk,
        "due_date": task.due_date.isoformat(),
    })
    assert response.status_code == 200
    assert response.context["form"].non_field_errors()


def test_create_again_after_completion(authenticated_client, task, project):
    task.complete()
    response = authenticated_client.post(reverse("tasks:create"), {
        "name": "После завершения",
        "project": project.pk,
        "due_date": task.due_date.isoformat(),
    })
    assert response.status_code == 302


# --- редактирование ----------------------------------------------------

def test_update_own_task(authenticated_client, task, project):
    response = authenticated_client.post(
        reverse("tasks:update", args=[task.pk]),
        {"name": "Переименована", "project": project.pk,
         "due_date": task.due_date.isoformat()},
    )
    assert response.status_code == 302
    task.refresh_from_db()
    assert task.name == "Переименована"


def test_update_foreign_task_404_and_unchanged(
    authenticated_client, other_task, project
):
    url = reverse("tasks:update", args=[other_task.pk])
    assert authenticated_client.get(url).status_code == 404
    response = authenticated_client.post(
        url, {"name": "Взлом задачи", "project": project.pk}
    )
    assert response.status_code == 404
    other_task.refresh_from_db()
    assert other_task.name == "Чужая задача"


def test_update_done_task_404(authenticated_client, done_task):
    url = reverse("tasks:update", args=[done_task.pk])
    assert authenticated_client.get(url).status_code == 404


# --- завершение --------------------------------------------------------

def test_complete_by_post(authenticated_client, task):
    response = authenticated_client.post(
        reverse("tasks:complete", args=[task.pk])
    )
    assert response.status_code == 302
    task.refresh_from_db()
    assert task.status == Task.Status.DONE


def test_complete_get_not_allowed(authenticated_client, task):
    response = authenticated_client.get(
        reverse("tasks:complete", args=[task.pk])
    )
    assert response.status_code == 405
    task.refresh_from_db()
    assert task.status == Task.Status.NEW


def test_complete_foreign_task_404(authenticated_client, other_task):
    response = authenticated_client.post(
        reverse("tasks:complete", args=[other_task.pk])
    )
    assert response.status_code == 404
    other_task.refresh_from_db()
    assert other_task.status == Task.Status.NEW


def test_complete_already_done_404(authenticated_client, done_task):
    response = authenticated_client.post(
        reverse("tasks:complete", args=[done_task.pk])
    )
    assert response.status_code == 404
    done_task.refresh_from_db()
    assert done_task.status == Task.Status.DONE
