"""Тесты представлений проектов."""
import io

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from PIL import Image


def test_list_is_public(client, project):
    response = client.get(reverse("projects:list"))
    assert response.status_code == 200
    assert project in response.context["projects"]


def test_list_search_filters(client, project):
    response = client.get(reverse("projects:list"), {"q": "нет такого"})
    assert list(response.context["projects"]) == []


def test_detail_is_public_and_has_progress(client, project, task, done_task):
    response = client.get(project.get_absolute_url())
    assert response.status_code == 200
    assert response.context["tasks_total"] == 2
    assert response.context["progress"] == 50


def test_detail_hides_link_to_foreign_task(client, project, task):
    """Аноним видит название задачи, но не ссылку на карточку."""
    html = client.get(project.get_absolute_url()).content.decode()
    assert "Тестовая задача" in html
    assert f"/tasks/{task.pk}/" not in html


def test_detail_404(client, db):
    response = client.get(reverse("projects:detail", args=[999]))
    assert response.status_code == 404


def test_image_page_requires_login(client, project):
    response = client.get(reverse("projects:image", args=[project.pk]))
    assert response.status_code == 302
    assert response["Location"].startswith(reverse("users:login"))


@pytest.fixture
def png_file():
    buffer = io.BytesIO()
    Image.new("RGB", (4, 4)).save(buffer, "PNG")
    return SimpleUploadedFile("a.png", buffer.getvalue(), "image/png")


def test_image_upload(authenticated_client, project, png_file, settings,
                      tmp_path):
    # Загруженный файл попадает во временный каталог, а не в media/.
    settings.MEDIA_ROOT = tmp_path
    response = authenticated_client.post(
        reverse("projects:image", args=[project.pk]), {"image": png_file}
    )
    assert response.status_code == 302
    project.refresh_from_db()
    assert project.image.name.startswith("projects/")


def test_image_rejects_text_file(authenticated_client, project):
    bad = SimpleUploadedFile("a.txt", b"text", "text/plain")
    response = authenticated_client.post(
        reverse("projects:image", args=[project.pk]), {"image": bad}
    )
    assert response.status_code == 200
    assert response.context["form"].errors
