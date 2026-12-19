"""Тесты главной страницы и страницы 404."""
from django.urls import reverse


def test_index_ok(client, db):
    response = client.get(reverse("homepage:index"))
    assert response.status_code == 200
    assert response.context["title"] == "Главная"
    assert "TeamProject Manager" in response.content.decode()


def test_index_title_in_tab(client, db):
    html = client.get("/").content.decode()
    assert "Главная – TeamProject Manager" in html


def test_custom_404_page(client, db):
    response = client.get("/no-such-page/")
    assert response.status_code == 404
