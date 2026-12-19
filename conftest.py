"""Общие фикстуры pytest для всего проекта (тестовая база создаётся
автоматически, рабочая db.sqlite3 не затрагивается)."""
from datetime import date, timedelta

import pytest
from django.contrib.auth import get_user_model

from project_pages.models import Project
from task_pages.models import Task

User = get_user_model()

PASSWORD = "test_password123"


def future_day(days=5):
    """Дата в будущем: тестовые задачи не должны оказаться просроченными."""
    return date.today() + timedelta(days=days)


@pytest.fixture
def user(db):
    """Тестовый пользователь."""
    return User.objects.create_user(
        username="test_user",
        email="test_user@example.com",
        password=PASSWORD,
        name="Тестовый пользователь",
    )


@pytest.fixture
def another_user(db):
    """Второй пользователь для проверок доступа."""
    return User.objects.create_user(
        username="another_user",
        email="another_user@example.com",
        password=PASSWORD,
        name="Другой пользователь",
    )


@pytest.fixture
def project(db):
    """Тестовый проект."""
    return Project.objects.create(
        name="Тестовый проект",
        description="Описание",
        manager="Руководитель",
    )


@pytest.fixture
def task(db, user, project):
    """Активная задача пользователя `user` со сроком в будущем."""
    return Task.objects.create(
        name="Тестовая задача",
        project=project,
        assignee=user,
        due_date=future_day(),
    )


@pytest.fixture
def done_task(db, user, project):
    """Выполненная задача пользователя `user`."""
    return Task.objects.create(
        name="Готовая задача",
        status=Task.Status.DONE,
        project=project,
        assignee=user,
        due_date=future_day(),
    )


@pytest.fixture
def other_task(db, another_user, project):
    """Задача другого пользователя."""
    return Task.objects.create(
        name="Чужая задача",
        project=project,
        assignee=another_user,
        due_date=future_day(),
    )


@pytest.fixture
def authenticated_client(client, user):
    """Клиент, вошедший как `user` (без проверки пароля)."""
    client.force_login(user)
    return client


@pytest.fixture
def another_client(another_user):
    """Отдельный клиент, вошедший как `another_user`."""
    from django.test import Client

    second = Client()
    second.force_login(another_user)
    return second
