"""Пользовательская модель проекта (замена прежней модели Member)."""
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Участник системы: учётная запись, имя, роль и команда.

    Наследование от AbstractUser даёт логин, пароль (в виде хеша), email,
    флаги is_staff / is_superuser и работу с группами и разрешениями.
    Поля name, role и team сохранены от прежней модели Member.
    """

    # Имя для отображения в интерфейсе.
    name = models.CharField(max_length=150, verbose_name="Имя")
    role = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Роль",
    )
    # Команда необязательна: только что зарегистрированный пользователь
    # ещё ни в одной команде не состоит. team.members — участники команды.
    team = models.ForeignKey(
        "team_pages.Team",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="members",
        verbose_name="Команда",
    )

    # Поля, которые запрашивает createsuperuser (username и пароль
    # запрашиваются всегда и в список не входят).
    REQUIRED_FIELDS = ["email", "name"]

    class Meta:
        ordering = ["name"]
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return self.name or self.username
