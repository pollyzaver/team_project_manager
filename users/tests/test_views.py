"""Тесты регистрации, входа, выхода, профиля и паролей."""
import re

from django.core import mail
from django.urls import reverse

REGISTER = {
    "username": "newbie",
    "name": "Новичок",
    "email": "newbie@example.com",
    "password1": "Sup3rPass!word",
    "password2": "Sup3rPass!word",
}


def test_register_page_open(client, db):
    assert client.get(reverse("users:register")).status_code == 200


def test_register_creates_user_and_redirects(client, db):
    from users.models import User

    response = client.post(reverse("users:register"), REGISTER)
    assert response.status_code == 302
    assert response["Location"] == reverse("users:register_done")
    assert User.objects.get(username="newbie").name == "Новичок"
    assert client.get(reverse("users:register_done")).status_code == 200


def test_register_duplicate_username_shows_error(client, user):
    response = client.post(
        reverse("users:register"), {**REGISTER, "username": user.username}
    )
    assert response.status_code == 200
    assert response.context["form"].errors["username"]


def test_login_success(client, user):
    response = client.post(reverse("users:login"), {
        "username": "test_user", "password": "test_password123",
    })
    assert response.status_code == 302
    assert response["Location"] == reverse("homepage:index")
    assert "_auth_user_id" in client.session


def test_login_wrong_password(client, user):
    response = client.post(reverse("users:login"), {
        "username": "test_user", "password": "bad",
    })
    assert response.status_code == 200
    assert "_auth_user_id" not in client.session
    assert "Неверное имя пользователя" in response.content.decode()


def test_login_redirects_to_next(client, user):
    response = client.post(reverse("users:login") + "?next=/tasks/", {
        "username": "test_user", "password": "test_password123",
    })
    assert response["Location"] == "/tasks/"


def test_logout_requires_post(authenticated_client):
    assert authenticated_client.get(
        reverse("users:logout")
    ).status_code == 405
    assert "_auth_user_id" in authenticated_client.session


def test_logout_post(authenticated_client):
    response = authenticated_client.post(reverse("users:logout"))
    assert response.status_code == 302
    assert "_auth_user_id" not in authenticated_client.session


def test_navigation_for_anonymous_and_user(client, user):
    html = client.get("/").content.decode()
    assert "Войти" in html and "Выйти" not in html
    client.force_login(user)
    html = client.get("/").content.decode()
    assert "Выйти" in html and "Тестовый пользователь" in html


def test_profile_requires_login(client, db):
    response = client.get(reverse("users:profile"))
    assert response.status_code == 302
    assert response["Location"].startswith(reverse("users:login"))


def test_profile_update_keeps_username(authenticated_client, user):
    response = authenticated_client.post(reverse("users:profile"), {
        "name": "Новое имя",
        "email": "new@example.com",
        "username": "hacker",
    })
    assert response.status_code == 302
    user.refresh_from_db()
    assert user.name == "Новое имя"
    assert user.email == "new@example.com"
    assert user.username == "test_user"


def test_profile_shows_only_current_user(authenticated_client, user,
                                         another_user):
    response = authenticated_client.get(reverse("users:profile"))
    assert response.context["object"] == user


def test_password_change(authenticated_client, user):
    response = authenticated_client.post(reverse("users:password_change"), {
        "old_password": "test_password123",
        "new_password1": "N3wPass!word99",
        "new_password2": "N3wPass!word99",
    })
    assert response.status_code == 302
    user.refresh_from_db()
    assert user.check_password("N3wPass!word99")


def test_password_reset_flow(client, user):
    response = client.post(
        reverse("users:password_reset"), {"email": user.email}
    )
    assert response.status_code == 302
    assert len(mail.outbox) == 1
    link = re.search(r"/users/password-reset/\S+/\S+/", mail.outbox[0].body)
    page = client.get(link.group(0), follow=True)
    assert page.status_code == 200
    final = client.post(page.request["PATH_INFO"], {
        "new_password1": "Reset!Pass7788",
        "new_password2": "Reset!Pass7788",
    })
    assert final.status_code == 302
    user.refresh_from_db()
    assert user.check_password("Reset!Pass7788")


def test_password_reset_unknown_email_sends_nothing(client, db):
    response = client.post(
        reverse("users:password_reset"), {"email": "none@example.com"}
    )
    assert response.status_code == 302
    assert mail.outbox == []
