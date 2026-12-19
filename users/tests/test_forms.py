"""Тесты форм регистрации и профиля."""
from users.forms import CustomUserCreationForm, UserProfileForm

VALID = {
    "username": "newbie",
    "name": "Новичок",
    "email": "newbie@example.com",
    "password1": "Sup3rPass!word",
    "password2": "Sup3rPass!word",
}


def test_registration_form_valid(db):
    form = CustomUserCreationForm(VALID)
    assert form.is_valid(), form.errors


def test_registration_saves_hashed_password(db):
    user = CustomUserCreationForm(VALID).save()
    assert user.password != VALID["password1"]
    assert user.check_password(VALID["password1"])


def test_duplicate_username_rejected(user):
    data = {**VALID, "username": user.username}
    form = CustomUserCreationForm(data)
    assert not form.is_valid()
    assert "username" in form.errors


def test_duplicate_email_rejected(user):
    data = {**VALID, "email": user.email.upper()}
    form = CustomUserCreationForm(data)
    assert not form.is_valid()
    assert "email" in form.errors


def test_password_mismatch_rejected(db):
    form = CustomUserCreationForm({**VALID, "password2": "other"})
    assert not form.is_valid()
    assert "password2" in form.errors


def test_weak_password_rejected(db):
    data = {**VALID, "password1": "12345678", "password2": "12345678"}
    assert not CustomUserCreationForm(data).is_valid()


def test_email_required(db):
    assert not CustomUserCreationForm({**VALID, "email": ""}).is_valid()


def test_profile_form_has_no_username():
    assert list(UserProfileForm.base_fields) == ["name", "email"]
