"""Конфигурация приложения team_pages."""
from django.apps import AppConfig


class TeamPagesConfig(AppConfig):
    """Настройки приложения team_pages."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "team_pages"
    verbose_name = "Команды и участники"
