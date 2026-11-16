"""Конфигурация приложения project_pages."""
from django.apps import AppConfig


class ProjectPagesConfig(AppConfig):
    """Настройки приложения project_pages."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "project_pages"
    verbose_name = "Проекты"
