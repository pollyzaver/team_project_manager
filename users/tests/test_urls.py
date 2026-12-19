"""Тесты маршрутов приложения users."""
from django.urls import reverse


def test_reverse_urls():
    assert reverse("users:login") == "/users/login/"
    assert reverse("users:logout") == "/users/logout/"
    assert reverse("users:register") == "/users/register/"
    assert reverse("users:profile") == "/users/profile/"
    assert reverse("users:password_change") == "/users/password-change/"
    assert reverse("users:password_reset") == "/users/password-reset/"
