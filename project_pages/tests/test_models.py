"""Тесты модели проекта."""
from project_pages.models import Project


def test_project_str_and_defaults(project):
    assert str(project) == "Тестовый проект"
    assert project.status == Project.Status.ACTIVE


def test_project_absolute_url(project):
    assert project.get_absolute_url() == f"/projects/{project.pk}/"


def test_project_image_is_optional(project):
    assert not project.image
