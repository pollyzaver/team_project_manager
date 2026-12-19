"""Модель команды (участники — пользователи, см. приложение users)."""
from django.db import models

from project_pages.models import Project


class Team(models.Model):
    """Команда, назначенная на проект (у проекта одна команда)."""

    name = models.CharField(
        max_length=200,
        verbose_name="Название команды",
    )
    # Связь «один к одному»: project.team — команда проекта.
    # Команда не существует без проекта, поэтому CASCADE.
    project = models.OneToOneField(
        Project,
        on_delete=models.CASCADE,
        related_name="team",
        verbose_name="Проект",
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "Команда"
        verbose_name_plural = "Команды"

    def __str__(self):
        return self.name
