"""Тесты маршрутов приложения project_pages."""
from django.urls import reverse


def test_list_url():
    assert reverse("projects:list") == "/projects/"


def test_detail_url():
    assert reverse("projects:detail", args=[3]) == "/projects/3/"


def test_image_url():
    assert reverse("projects:image", args=[3]) == "/projects/3/image/"
