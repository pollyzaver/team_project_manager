"""Формы приложения users: вход, регистрация и профиль."""
from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from users.models import User


class LoginForm(AuthenticationForm):
    """Форма входа: стандартная проверка плюс русские подписи."""

    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "Неверное имя пользователя или пароль.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Имя пользователя"
        self.fields["password"].label = "Пароль"


class CustomUserCreationForm(UserCreationForm):
    """Регистрация: логин, имя, email (обязателен) и пароль дважды."""

    username = forms.CharField(label="Логин")
    name = forms.CharField(label="Имя для отображения")
    # Email нужен для восстановления пароля, поэтому обязателен.
    email = forms.EmailField(required=True, label="Электронная почта")

    class Meta:
        model = User
        fields = ("username", "name", "email")

    # Порядок полей; поля паролей приходят из UserCreationForm.
    field_order = ["username", "name", "email", "password1", "password2"]

    def clean_email(self):
        """Адрес электронной почты должен быть уникальным."""
        email = self.cleaned_data["email"]
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Пользователь с таким адресом уже зарегистрирован."
            )
        return email


class UserProfileForm(forms.ModelForm):
    """Редактирование профиля: только имя и почта, логин менять нельзя."""

    class Meta:
        model = User
        fields = ("name", "email")
        labels = {
            "name": "Имя для отображения",
            "email": "Электронная почта",
        }
