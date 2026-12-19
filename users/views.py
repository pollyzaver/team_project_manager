"""Представления приложения users: регистрация и профиль."""
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, UpdateView

from users.forms import CustomUserCreationForm, UserProfileForm
from users.models import User


class RegisterView(CreateView):
    """Регистрация: CreateView сам проверяет форму и сохраняет объект."""

    form_class = CustomUserCreationForm
    template_name = "registration/register.html"
    success_url = reverse_lazy("users:register_done")


class RegisterDoneView(TemplateView):
    """Страница успешной регистрации."""

    template_name = "registration/register_done.html"


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    """Профиль текущего пользователя (имя и почта; логин не меняется)."""

    model = User
    form_class = UserProfileForm
    template_name = "registration/profile.html"
    success_url = reverse_lazy("users:profile")

    def get_object(self, queryset=None):
        # Всегда работаем с request.user: чужой профиль открыть нельзя.
        return self.request.user
